using System;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01AreaCubeShadowBake
 {
  public static void Area(CubemapArray depth,Vector4[] positions,ZH01InstancedEnvironment environment,int id,Vector3 position,Quaternion rotation,float width,float height,bool disk,int resolution,float range,int cubeSlot=-1)
  {
   var root=new GameObject("Actual source radial cube shadow "+id);var camera=root.AddComponent<Camera>();camera.enabled=false;camera.renderingPath=RenderingPath.Forward;camera.fieldOfView=90;camera.nearClipPlane=.05f;camera.farClipPlane=range;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;camera.cullingMask=~(1<<29);
   var target=new RenderTexture(resolution,resolution,24,RenderTextureFormat.RFloat,RenderTextureReadWrite.Linear){dimension=TextureDimension.Cube};target.Create();var read=new Texture2D(resolution,resolution,TextureFormat.RGBAFloat,false,true);var values=new float[resolution*resolution];var shader=Shader.Find("Hidden/ZH01/ActualGeometryRadialDepth");if(!shader)throw new Exception("Actual radial shadow shader missing");camera.SetReplacementShader(shader,"");var prior=RenderTexture.active;bool priorAll=environment.forceAllColorDrawsForCubeBake;var oldEmitter=Shader.GetGlobalVector("_ZH01ShadowEmitterPosition");
   try
   {
    environment.forceAllColorDrawsForCubeBake=true;var right=rotation*Vector3.right;var up=rotation*Vector3.up;
    for(int sample=0;sample<4;sample++)
    {
     float x=disk?Mathf.Cos(sample*Mathf.PI*.5f)*.70710678f:((sample&1)==0?-1:1)*.577350269f;float y=disk?Mathf.Sin(sample*Mathf.PI*.5f)*.70710678f:((sample&2)==0?-1:1)*.577350269f;
     var emitter=position+right*x*width*.5f+up*y*height*.5f;int slice=id*4+sample;positions[slice]=new Vector4(emitter.x,emitter.y,emitter.z,range);root.transform.position=emitter;root.transform.rotation=Quaternion.identity;Shader.SetGlobalVector("_ZH01ShadowEmitterPosition",positions[slice]);
     for(int face=0;face<6;face++)
     {
      // Native cubemap rendering consumes instanced submissions per internal face camera.
      environment.SubmitDraws(camera);if(!camera.RenderToCubemap(target,1<<face))throw new Exception("Actual geometry cube shadow face failed: "+face);
      Graphics.SetRenderTarget(target,0,(CubemapFace)face);read.ReadPixels(new Rect(0,0,resolution,resolution),0,0);read.Apply();var rgba=read.GetPixelData<Color>(0);for(int i=0;i<values.Length;i++)values[i]=rgba[i].r;depth.SetPixelData(values,0,(CubemapFace)face,cubeSlot<0?slice:cubeSlot*4+sample);
     }
    }
   }
   finally{environment.forceAllColorDrawsForCubeBake=priorAll;Shader.SetGlobalVector("_ZH01ShadowEmitterPosition",oldEmitter);RenderTexture.active=prior;camera.ResetReplacementShader();UnityEngine.Object.DestroyImmediate(root);UnityEngine.Object.DestroyImmediate(read);target.Release();UnityEngine.Object.DestroyImmediate(target);}
  }
 }
}
