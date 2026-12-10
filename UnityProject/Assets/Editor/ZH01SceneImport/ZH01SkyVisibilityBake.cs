using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01SkyVisibilityBake
 {
  const string root="Assets/Art/Environments/ZhouChapter01/Generated/";
  static bool captureNext;
  public static void VerifyAndCapture(){captureNext=true;VerifyReplacementDepth();}
  static Vector4 DepthRow(Camera camera){float span=camera.farClipPlane-camera.nearClipPlane;var f=camera.transform.forward;return new Vector4(f.x/span,f.y/span,f.z/span,(-Vector3.Dot(f,camera.transform.position)-camera.nearClipPlane)/span);}
  public static float[] Capture(Camera camera,ZH01InstancedEnvironment environment,int width,int height)
  {
   var prior=RenderTexture.active;var rt=new RenderTexture(width,height,24,RenderTextureFormat.RFloat,RenderTextureReadWrite.Linear);rt.Create();var read=new Texture2D(width,height,TextureFormat.RGBAFloat,false,true);camera.targetTexture=rt;
   try
   {
    Shader.SetGlobalVector("_ZH01CaptureSkyDepthRow",DepthRow(camera));environment.SubmitDraws(camera);camera.RenderWithShader(Shader.Find("Hidden/ZH01/ActualGeometrySkyDepth"),"RenderType");RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,width,height),0,0);read.Apply();var pixels=read.GetPixels();var depths=new float[pixels.Length];for(int i=0;i<pixels.Length;i++)depths[i]=pixels[i].r;return depths;
   }
   finally{RenderTexture.active=prior;camera.targetTexture=null;UnityEngine.Object.DestroyImmediate(read);rt.Release();UnityEngine.Object.DestroyImmediate(rt);}
  }
  public static ZH01SkyVisibilityData Bake(GameObject environment)
  {
   string path=root+"ZH01_ActualGeometrySkyVisibility.asset";var data=AssetDatabase.LoadAssetAtPath<ZH01SkyVisibilityData>(path);
   if(data&&data.geometryRevision==environment.GetComponent<ZH01InstancedEnvironment>().data.revision&&data.depthMaps!=null&&data.depthMaps.Length==5&&data.depthMaps[0]&&data.depthMaps[1]&&data.depthMaps[2]&&data.depthMaps[3]&&data.depthMaps[4])return data;
   if(!data){data=ScriptableObject.CreateInstance<ZH01SkyVisibilityData>();AssetDatabase.CreateAsset(data,path);}
   var directions=new[]{Vector3.up,new Vector3(1,1,0).normalized,new Vector3(-1,1,0).normalized,new Vector3(0,1,1).normalized,new Vector3(0,1,-1).normalized};var roi=new Bounds(new Vector3(0,40,215),new Vector3(360,120,740));
   data.depthMaps=new Texture2D[5];data.worldToClip=new Matrix4x4[5];data.depthRows=new Vector4[5];data.directions=new Vector4[5];var report=new System.Text.StringBuilder("Actual full geometry directional sky visibility, fixed5directions; approximate multi-bounce floor=.08. Not a Cycles GI bake.\n");
   for(int index=0;index<5;index++)
   {
    var go=new GameObject("Bake actual geometry sky visibility "+index);var camera=go.AddComponent<Camera>();camera.enabled=false;camera.orthographic=true;camera.renderingPath=RenderingPath.Forward;camera.allowHDR=true;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;camera.cullingMask=~(1<<29);camera.nearClipPlane=.1f;camera.farClipPlane=3000;
    var d=directions[index];go.transform.position=roi.center+d*1500;go.transform.rotation=Quaternion.LookRotation(-d,index==0?Vector3.forward:Vector3.up);
    try
    {
     float x=0,y=0;for(int corner=0;corner<8;corner++){var p=roi.center+Vector3.Scale(roi.extents,new Vector3((corner&1)==0?-1:1,(corner&2)==0?-1:1,(corner&4)==0?-1:1));var v=go.transform.InverseTransformPoint(p);x=Mathf.Max(x,Mathf.Abs(v.x));y=Mathf.Max(y,Mathf.Abs(v.y));}
     x+=2;y+=2;camera.orthographicSize=y;camera.aspect=x/y;int width=Mathf.Clamp(Mathf.CeilToInt(x*12/128)*128,256,4096),height=Mathf.Clamp(Mathf.CeilToInt(y*12/128)*128,256,4096);
     var pixels=Capture(camera,environment.GetComponent<ZH01InstancedEnvironment>(),width,height);float min=1,max=0;int covered=0;foreach(float value in pixels){min=Mathf.Min(min,value);max=Mathf.Max(max,value);if(value<.999f)covered++;}
     if(covered<100)throw new Exception("Sky visibility replacement render lacks actual geometry: "+index+" covered="+covered);
     var texture=new Texture2D(width,height,TextureFormat.RFloat,false,true){name="Actual full geometry sky depth "+index,wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};texture.SetPixelData(pixels,0);texture.Apply(false,false);string texturePath=root+"ZH01_SkyDepth_"+index+".asset";var prior=AssetDatabase.LoadAssetAtPath<Texture2D>(texturePath);if(prior){EditorUtility.CopySerialized(texture,prior);UnityEngine.Object.DestroyImmediate(texture);texture=prior;EditorUtility.SetDirty(texture);}else AssetDatabase.CreateAsset(texture,texturePath);
     data.depthMaps[index]=texture;data.worldToClip[index]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,false)*camera.worldToCameraMatrix;data.depthRows[index]=DepthRow(camera);data.directions[index]=new Vector4(d.x,d.y,d.z,index==0?.4f:.15f);report.AppendLine("direction="+index+" size="+width+"x"+height+" covered="+covered+" depthRange="+min+".."+max);Debug.Log("ZH01_SKY_VISIBILITY_BAKED "+index+" "+width+"x"+height);
    }
    finally{UnityEngine.Object.DestroyImmediate(go);}
   }
   data.geometryRevision=environment.GetComponent<ZH01InstancedEnvironment>().data.revision;EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();File.WriteAllText(root+"../Reports/SkyVisibilityBake.txt",report.ToString());return data;
  }
  public static void VerifyReplacementDepth()
  {
   int exit=0;GameObject go=null,primitive=null;Material material=null;ZH01RenderData data=null;
   try
   {
    UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene,UnityEditor.SceneManagement.NewSceneMode.Single);
    primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);primitive=null;material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};
    go=new GameObject("Independent native sky visibility depth test");var camera=go.AddComponent<Camera>();camera.enabled=false;camera.orthographic=true;camera.orthographicSize=4;camera.aspect=1;camera.transform.position=new Vector3(0,10,0);camera.transform.rotation=Quaternion.LookRotation(Vector3.down,Vector3.forward);camera.nearClipPlane=.1f;camera.farClipPlane=20;camera.renderingPath=RenderingPath.Forward;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;
    data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="independent_sky_depth_unit";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(new Vector3(0,2,0),Quaternion.Euler(90,0,0),Vector3.one*4)},bounds=new Bounds(new Vector3(0,2,0),Vector3.one*4)}};var env=go.AddComponent<ZH01InstancedEnvironment>();env.data=data;
    var pixels=Capture(camera,env,32,32);float actual=pixels[16*32+16],expected=(8-.1f)/19.9f,background=pixels[0];if(Mathf.Abs(actual-expected)>.0001f||background<.999f)throw new Exception("Replacement geometry depth incorrect: actual="+actual+" expected="+expected+" background="+background);Debug.Log("ZH01_SKY_DEPTH_REPLACEMENT_GPU_PASS actual="+actual+" expected="+expected+" background="+background);
    data.batches[0].matrices[0]=Matrix4x4.TRS(new Vector3(1.2f,2,1.7f),Quaternion.Euler(90,0,0),Vector3.one*1.2f);data.batches[0].bounds=new Bounds(new Vector3(1.2f,2,1.7f),Vector3.one*1.2f);
    var asymmetric=Capture(camera,env,32,32);var depthTexture=new Texture2D(32,32,TextureFormat.RFloat,false,true){filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};depthTexture.SetPixelData(asymmetric,0);depthTexture.Apply();var visibility=ScriptableObject.CreateInstance<ZH01SkyVisibilityData>();visibility.depthMaps=new[]{depthTexture,depthTexture,depthTexture,depthTexture,depthTexture};visibility.worldToClip=new Matrix4x4[5];visibility.depthRows=new Vector4[5];visibility.directions=new Vector4[5];for(int k=0;k<5;k++){visibility.worldToClip[k]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,false)*camera.worldToCameraMatrix;visibility.depthRows[k]=DepthRow(camera);visibility.directions[k]=new Vector4(0,1,0,k==0?1:0);}visibility.Apply();
    var positions=new Texture2D(4,1,TextureFormat.RGBAFloat,false,true){filterMode=FilterMode.Point};positions.SetPixels(new[]{new Color(1.2f,0,1.7f,1),new Color(1.2f,0,-1.7f,1),new Color(-3,0,0,1),new Color(1.2f,2.1f,1.7f,1)});positions.Apply();var probe=new Material(Shader.Find("Hidden/ZH01/SkyVisibilityProbe"));var target=new RenderTexture(4,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();var priorTarget=RenderTexture.active;var output=new Texture2D(4,1,TextureFormat.RGBAFloat,false,true);
    try{Graphics.Blit(positions,target,probe);RenderTexture.active=target;output.ReadPixels(new Rect(0,0,4,1),0,0);output.Apply();var values=output.GetPixels();float[] wanted={.08f,1,1,1};for(int k=0;k<4;k++)if(Mathf.Abs(values[k].r-wanted[k])>.002f)throw new Exception("Sky map world projection incorrect: probe="+k+" actual="+values[k].r+" expected="+wanted[k]);Debug.Log("ZH01_SKY_WORLD_PROJECTION_GPU_PASS blocked="+values[0].r+" mirrored="+values[1].r+" open="+values[2].r+" aboveRoof="+values[3].r);}
    finally{Shader.SetGlobalFloat("_ZH01SkyVisibilityEnabled",0);RenderTexture.active=priorTarget;UnityEngine.Object.DestroyImmediate(depthTexture);UnityEngine.Object.DestroyImmediate(visibility);UnityEngine.Object.DestroyImmediate(positions);UnityEngine.Object.DestroyImmediate(probe);UnityEngine.Object.DestroyImmediate(output);target.Release();UnityEngine.Object.DestroyImmediate(target);}
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{if(go)UnityEngine.Object.DestroyImmediate(go);if(primitive)UnityEngine.Object.DestroyImmediate(primitive);if(material)UnityEngine.Object.DestroyImmediate(material);if(data)UnityEngine.Object.DestroyImmediate(data);}
   if(exit==0&&captureNext){ZH01NativeVisualCapture.Run();return;}EditorApplication.Exit(exit);
  }
 }
}
