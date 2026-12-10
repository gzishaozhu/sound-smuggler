using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.PostProcessing;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01ProjectionGpuProof
 {
  static readonly System.Text.StringBuilder report=new System.Text.StringBuilder();
  static float World(bool inverse,bool post)
  {
   var primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);var material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};material.SetColor("_Color",Color.black);material.SetFloat("_Metallic",1);
   var root=new GameObject("Off-axis native world reconstruction proof");var lamp=new GameObject("Only directional world-position proof light").AddComponent<Light>();lamp.type=LightType.Directional;lamp.shadows=LightShadows.None;var camera=root.AddComponent<Camera>();camera.enabled=false;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.nearClipPlane=.1f;camera.farClipPlane=20;camera.fieldOfView=53.130102f;camera.aspect=1;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.cullingMask=1<<9;
   if(post){var layer=root.AddComponent<PostProcessLayer>();layer.Init(AssetDatabase.LoadAssetAtPath<PostProcessResources>("Packages/com.unity.postprocessing/PostProcessing/PostProcessResources.asset"));layer.antialiasingMode=PostProcessLayer.Antialiasing.None;layer.finalBlitToCameraTarget=false;layer.fog.enabled=false;}
   var data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_world_position_proof";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(new Vector3(0,0,5),Quaternion.identity,Vector3.one*20)},bounds=new Bounds(new Vector3(0,0,5),Vector3.one*20)}};var env=root.AddComponent<ZH01InstancedEnvironment>();env.data=data;var properties=root.AddComponent<ZH01SourcePropertiesPass>();properties.environment=env;properties.useExactInverseProjection=inverse;
   var rt=new RenderTexture(16,16,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();camera.targetTexture=rt;var raw=new RenderTexture(16,16,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);raw.Create();var copy=new CommandBuffer{name="Independent world-coordinate readback before display effects"};copy.Blit(BuiltinRenderTextureType.CameraTarget,raw);camera.AddCommandBuffer(CameraEvent.AfterLighting,copy);var read=new Texture2D(16,16,TextureFormat.RGBAFloat,false,true);var prior=RenderTexture.active;float maximum=0;
   try
   {
    Shader.SetGlobalFloat("_ZH01WorldPositionProof",1);env.SubmitDraws(camera);camera.Render();RenderTexture.active=raw;read.ReadPixels(new Rect(0,0,16,16),0,0);read.Apply();
    for(int y=1;y<15;y++)for(int x=1;x<15;x++){var ray=camera.ViewportPointToRay(new Vector3((x+.5f)/16,(y+.5f)/16));var expected=ray.origin+ray.direction*((5-ray.origin.z)/ray.direction.z);var actual=read.GetPixel(x,y);float error=Mathf.Max(Mathf.Abs(actual.r-(expected.x*.02f+.5f)),Mathf.Abs(actual.g-(expected.y*.02f+.5f)),Mathf.Abs(actual.b-(expected.z*.02f+.5f)));maximum=Mathf.Max(maximum,error);}
    report.AppendLine("World reconstruction inverse="+inverse+" post="+post+" maxEncodedError="+maximum+" lowerLeft="+read.GetPixel(2,2).ToString("F6")+" upperRight="+read.GetPixel(13,13).ToString("F6"));return maximum;
   }
   finally{Shader.SetGlobalFloat("_ZH01WorldPositionProof",0);RenderTexture.active=prior;camera.RemoveCommandBuffer(CameraEvent.AfterLighting,copy);copy.Release();raw.Release();UnityEngine.Object.DestroyImmediate(raw);rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(root);UnityEngine.Object.DestroyImmediate(lamp.gameObject);UnityEngine.Object.DestroyImmediate(material);UnityEngine.Object.DestroyImmediate(data);}
  }
  static float ArrayProjection(bool flip)
  {
   var primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);var material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};var root=new GameObject("Asymmetric actual texture-array sun projection test");var camera=root.AddComponent<Camera>();camera.enabled=false;camera.orthographic=true;camera.orthographicSize=4;camera.aspect=1;camera.transform.position=new Vector3(0,10,0);camera.transform.rotation=Quaternion.LookRotation(Vector3.down,Vector3.forward);camera.nearClipPlane=.1f;camera.farClipPlane=20;camera.renderingPath=RenderingPath.Forward;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.white;var data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="independent_array_projection";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(new Vector3(1.2f,2,1.7f),Quaternion.Euler(90,0,0),Vector3.one*1.2f)},bounds=new Bounds(new Vector3(1.2f,2,1.7f),Vector3.one*1.2f)}};var env=root.AddComponent<ZH01InstancedEnvironment>();env.data=data;var pixels=ZH01SkyVisibilityBake.Capture(camera,env,32,32);
   var shadows=ScriptableObject.CreateInstance<ZH01StaticShadowData>();shadows.complete=true;shadows.areaDepth=new Texture2DArray(1,1,132,TextureFormat.RFloat,false,true);shadows.areaVP=new Matrix4x4[132];shadows.areaRows=new Vector4[132];shadows.sunDepth=new Texture2DArray(32,32,4,TextureFormat.RFloat,false,true){filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};shadows.sunVP=new Matrix4x4[4];shadows.sunRows=new Vector4[4];for(int i=0;i<4;i++){shadows.sunDepth.SetPixelData(pixels,0,i);shadows.sunVP[i]=GL.GetGPUProjectionMatrix(camera.projectionMatrix,flip)*camera.worldToCameraMatrix;var f=camera.transform.forward;float span=camera.farClipPlane-camera.nearClipPlane;shadows.sunRows[i]=new Vector4(f.x/span,f.y/span,f.z/span,(-Vector3.Dot(f,camera.transform.position)-camera.nearClipPlane)/span);}shadows.sunDepth.Apply();shadows.Apply();
   var input=new Texture2D(4,1,TextureFormat.RGBAFloat,false,true){filterMode=FilterMode.Point};input.SetPixels(new[]{new Color(1.2f,0,1.7f,1),new Color(1.2f,0,-1.7f,1),new Color(-3,0,0,1),new Color(1.2f,2.1f,1.7f,1)});input.Apply();var effect=new Material(Shader.Find("Hidden/ZH01/StaticSunVisibilityProbe"));var rt=new RenderTexture(4,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();var read=new Texture2D(4,1,TextureFormat.RGBAFloat,false,true);var prior=RenderTexture.active;float maximum=0;
   try{Graphics.Blit(input,rt,effect);RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,4,1),0,0);read.Apply();var values=read.GetPixels();float[] expected={0,1,1,1};for(int i=0;i<4;i++)maximum=Mathf.Max(maximum,Mathf.Abs(values[i].r-expected[i]));report.AppendLine("Texture2DArray projection renderIntoTexture="+flip+" maxError="+maximum+" blocked="+values[0].r+" mirror="+values[1].r+" open="+values[2].r+" above="+values[3].r);return maximum;}
   finally{Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);Shader.SetGlobalFloat("_ZH01StaticSunEnabled",0);RenderTexture.active=prior;UnityEngine.Object.DestroyImmediate(root);UnityEngine.Object.DestroyImmediate(material);UnityEngine.Object.DestroyImmediate(data);UnityEngine.Object.DestroyImmediate(shadows.areaDepth);UnityEngine.Object.DestroyImmediate(shadows.sunDepth);UnityEngine.Object.DestroyImmediate(shadows);UnityEngine.Object.DestroyImmediate(input);UnityEngine.Object.DestroyImmediate(effect);UnityEngine.Object.DestroyImmediate(read);rt.Release();UnityEngine.Object.DestroyImmediate(rt);}
  }
  public static void Run()
  {
   string path=Path.GetFullPath("ProjectSettings/GraphicsSettings.asset");var bytes=File.ReadAllBytes(path);var prior=GraphicsSettings.GetCustomShader(BuiltinShaderType.DeferredShading);var mode=GraphicsSettings.GetShaderMode(BuiltinShaderType.DeferredShading);int exit=0;
   try
   {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=0;Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",0);Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredShading,Shader.Find("Hidden/ZH01/LinearDeferredLighting"));GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredShading,BuiltinShaderMode.UseCustom);
    float native=Mathf.Max(World(false,false),World(false,true)),inverse=Mathf.Max(World(true,false),World(true,true)),array=ArrayProjection(false);ArrayProjection(true);Directory.CreateDirectory(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\ProjectionTests");File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\ProjectionTests\Actual_GPU_projection.txt",report.ToString());Debug.Log("ZH01_ACTUAL_GPU_PROJECTION_REPORT "+report);if(native>.002f||array>.002f||inverse>.002f)throw new Exception("Projection path differs from actual world geometry. Native="+native+" inverse="+inverse+" array="+array);
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredShading,prior);GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredShading,mode);AssetDatabase.SaveAssets();File.WriteAllBytes(path,bytes);}
   EditorApplication.Exit(exit);
  }
 }
}
