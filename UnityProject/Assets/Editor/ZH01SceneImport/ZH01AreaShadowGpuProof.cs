using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01AreaShadowGpuProof
 {
  static bool cached;
  public static void VerifyCached(){cached=true;try{Verify();}finally{cached=false;Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);Shader.SetGlobalFloat("_ZH01StaticSunEnabled",0);}}
  public static void Verify()
  {
   var oldAmbient=RenderSettings.ambientMode;var oldColor=RenderSettings.ambientLight;float oldReflection=RenderSettings.reflectionIntensity,oldDistance=QualitySettings.shadowDistance;var prior=RenderTexture.active;GameObject root=null,lampObject=null,primitive=null;Material material=null;Texture2D read=null,cookie=null;RenderTexture rt=null;ZH01RenderData data=null;
   try
   {
    RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=0;QualitySettings.shadowDistance=50;
    primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);primitive=null;material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};material.SetColor("_Color",Color.white);material.SetFloat("_DielectricF0",0);material.SetFloat("_Metallic",0);material.SetFloat("_Roughness",.5f);material.SetFloat("_Cull",0);
    root=new GameObject("Actual native area shadow and offscreen caster test");var cam=root.AddComponent<Camera>();cam.enabled=false;cam.transform.position=new Vector3(0,0,0);cam.fieldOfView=10;cam.aspect=1;cam.nearClipPlane=.1f;cam.farClipPlane=20;cam.allowHDR=true;cam.renderingPath=RenderingPath.DeferredShading;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Color.black;cam.cullingMask=1<<9;
    var receiverPosition=new Vector3(0,0,5);var sourcePosition=new Vector3(2,2,1);lampObject=new GameObject("Area source for actual shadow proof");lampObject.transform.position=sourcePosition;lampObject.transform.rotation=Quaternion.LookRotation(receiverPosition-sourcePosition,Vector3.up);var lamp=lampObject.AddComponent<Light>();lamp.type=LightType.Spot;lamp.lightmapBakeType=LightmapBakeType.Realtime;lamp.spotAngle=170;lamp.range=20;lamp.intensity=100/(Mathf.PI*Mathf.PI);lamp.cullingMask=~0;lamp.shadows=LightShadows.Hard;lamp.shadowResolution=LightShadowResolution.VeryHigh;lamp.shadowBias=.001f;lamp.shadowNormalBias=0;lamp.shadowNearPlane=.1f;
    cookie=new Texture2D(1,1,TextureFormat.RGBA32,false,true);cookie.SetPixels32(new[]{new Color32(18,0,0,255)});cookie.Apply();cookie.wrapMode=TextureWrapMode.Clamp;lamp.cookie=cookie;
    var positions=new Vector4[33];positions[18]=new Vector4(sourcePosition.x,sourcePosition.y,sourcePosition.z,1);var forward=new Vector4[33];var f=lampObject.transform.forward;forward[18]=new Vector4(f.x,f.y,f.z,0);var right=new Vector4[33];var r=lampObject.transform.right;right[18]=new Vector4(r.x,r.y,r.z,.2f);var up=new Vector4[33];var u=lampObject.transform.up;up[18]=new Vector4(u.x,u.y,u.z,.2f);var masks=new float[33];masks[18]=1<<1;
    Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",1);Shader.SetGlobalFloatArray("_ZH01LightGroupMasks",masks);Shader.SetGlobalVectorArray("_ZH01AreaPositionRadius",positions);Shader.SetGlobalVectorArray("_ZH01AreaForward",forward);Shader.SetGlobalVectorArray("_ZH01AreaRightSize",right);Shader.SetGlobalVectorArray("_ZH01AreaUpSize",up);
    data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_native_shadow_proof";var receiver=new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(receiverPosition,Quaternion.identity,Vector3.one*2)},bounds=new Bounds(receiverPosition,Vector3.one*2)};var blockerPosition=(sourcePosition+receiverPosition)*.5f;var blocker=new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(blockerPosition,lampObject.transform.rotation,Vector3.one*1.2f)},bounds=new Bounds(blockerPosition,Vector3.one*1.1f)};
    var env=root.AddComponent<ZH01InstancedEnvironment>();env.data=data;root.AddComponent<ZH01SourcePropertiesPass>().environment=env;rt=new RenderTexture(9,9,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();cam.targetTexture=rt;read=new Texture2D(9,9,TextureFormat.RGBAFloat,false,true);float[] values=new float[2];
    float reference=0;if(cached){Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);data.batches=new[]{receiver};env.SubmitDraws(cam);cam.Render();RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,9,9),0,0);read.Apply();reference=read.GetPixel(4,4).r;}
    for(int state=0;state<2;state++)
    {
     data.batches=state==0?new[]{receiver}:new[]{receiver,blocker};ZH01StaticShadowData cache=null;
     try{if(cached){lamp.shadows=LightShadows.None;cache=ZH01StaticShadowBake.Proof(env,lamp,18);cache.Apply();}env.SubmitDraws(cam);cam.Render();RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,9,9),0,0);read.Apply();values[state]=read.GetPixel(4,4).r;}
     finally{if(cache){UnityEngine.Object.DestroyImmediate(cache.areaDepth);UnityEngine.Object.DestroyImmediate(cache);}}
    }
    string report="Actual DX11 area light: cachedVisibility="+cached+" quality="+QualitySettings.GetQualityLevel()+" shadows="+QualitySettings.shadows+" lightShadowStrength="+lamp.shadowStrength+"; unshadowedReference="+reference+" clear="+values[0]+" blocked="+values[1]+" ratio="+(values[1]/Mathf.Max(values[0],1e-8f))+"; blocker submitted through offscreen ShadowsOnly path; visibleBatches="+env.visibleBatches;File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\GraphTests\Unity_actual_area_shadow"+(cached?"_cached":"")+".txt",report);if(values[0]<.01f||values[1]>values[0]*.1f||(cached&&Mathf.Abs(values[0]/reference-1)>.02f))throw new Exception(report);Debug.Log((cached?"ZH01_CACHED_AREA_SHADOW_GPU_PASS ":"ZH01_NATIVE_AREA_SHADOW_GPU_PASS ")+report);
   }
   finally{Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",0);RenderSettings.ambientMode=oldAmbient;RenderSettings.ambientLight=oldColor;RenderSettings.reflectionIntensity=oldReflection;QualitySettings.shadowDistance=oldDistance;RenderTexture.active=prior;if(root)UnityEngine.Object.DestroyImmediate(root);if(lampObject)UnityEngine.Object.DestroyImmediate(lampObject);if(primitive)UnityEngine.Object.DestroyImmediate(primitive);if(material)UnityEngine.Object.DestroyImmediate(material);if(read)UnityEngine.Object.DestroyImmediate(read);if(cookie)UnityEngine.Object.DestroyImmediate(cookie);if(rt){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}if(data)UnityEngine.Object.DestroyImmediate(data);}
  }
 }
}
