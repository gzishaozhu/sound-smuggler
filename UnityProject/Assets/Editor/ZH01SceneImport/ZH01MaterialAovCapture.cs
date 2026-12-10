using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.PostProcessing;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01MaterialAovCapture
 {
  const string Output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\v159_AOV";
  static void Save(RenderTexture rt,string name,bool displayLinear)
  {
   var prior=RenderTexture.active;RenderTexture.active=rt;
   var read=new Texture2D(rt.width,rt.height,TextureFormat.RGBAFloat,false,true);
   read.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);read.Apply();
   File.WriteAllBytes(Output+"/"+name+".exr",read.EncodeToEXR(Texture2D.EXRFlags.OutputAsFloat));
   var pixels=read.GetPixels();for(int i=0;i<pixels.Length;i++){if(displayLinear)pixels[i]=pixels[i].gamma;pixels[i].a=1;}
   var png=new Texture2D(rt.width,rt.height,TextureFormat.RGBA32,false,true);png.SetPixels(pixels);png.Apply();
   File.WriteAllBytes(Output+"/"+name+".png",png.EncodeToPNG());
   RenderTexture.active=prior;UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(png);
  }
  static void Capture(Camera camera,string label)
  {
   int width=1280,height=label=="eave"?720:548;
   var target=new RenderTexture(width,height,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();
   var buffers=new RenderTexture[3];var commands=new CommandBuffer{name="Independent actual deferred material AOV readback"};
   for(int i=0;i<3;i++){buffers[i]=new RenderTexture(width,height,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);buffers[i].Create();commands.Blit((BuiltinRenderTextureType)((int)BuiltinRenderTextureType.GBuffer0+i),buffers[i]);}
   var prior=camera.targetTexture;var aspect=camera.aspect;camera.targetTexture=target;camera.aspect=(float)width/height;
   camera.AddCommandBuffer(CameraEvent.AfterGBuffer,commands);
   var reflection=camera.GetComponent<ZH01PlanarWaterReflection>();if(reflection)reflection.enabled=false;
   var post=camera.GetComponent<PostProcessLayer>();if(post)post.enabled=false;
   var environment=ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>();
   try
   {
    Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);environment.SubmitDraws(camera);camera.Render();
    Save(buffers[0],label+"_albedo",true);Save(buffers[1],label+"_specular_roughness",true);Save(buffers[2],label+"_world_normals",false);Save(target,label+"_beauty_no_AA",false);
    var display=camera.GetComponent<ZH01BlenderColorTransform>();var atmosphere=display.atmosphere;
    try{display.atmosphere=null;environment.SubmitDraws(camera);camera.Render();Save(target,label+"_without_fog",false);}finally{display.atmosphere=atmosphere;}
    float area=Shader.GetGlobalFloat("_ZH01StaticShadowEnabled"),sun=Shader.GetGlobalFloat("_ZH01StaticSunEnabled"),sky=Shader.GetGlobalFloat("_ZH01SkyVisibilityEnabled");
    try{Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);Shader.SetGlobalFloat("_ZH01StaticSunEnabled",0);environment.SubmitDraws(camera);camera.Render();Save(target,label+"_without_static_shadows",false);}finally{Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",area);Shader.SetGlobalFloat("_ZH01StaticSunEnabled",sun);Shader.SetGlobalFloat("_ZH01SkyVisibilityEnabled",sky);}
   }
   finally
   {
    camera.RemoveCommandBuffer(CameraEvent.AfterGBuffer,commands);commands.Release();camera.targetTexture=prior;camera.aspect=aspect;
    foreach(var rt in buffers){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}target.Release();UnityEngine.Object.DestroyImmediate(target);
    if(reflection)reflection.enabled=true;if(post)post.enabled=true;
   }
  }
  public static void CaptureEave(Camera camera){Directory.CreateDirectory(Output);Capture(camera,"eave");}
  public static void Run()
  {
   string graphics=Path.GetFullPath("ProjectSettings/GraphicsSettings.asset");var bytes=File.ReadAllBytes(graphics);int exit=0;
   try
   {
    Directory.CreateDirectory(Output);ZH01VisualReviewSetup.Prepare();var visuals=ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>();visuals.BeginSceneLighting();
    Capture(ZH01VisualReviewSetup.ReviewCameras[0],"overview");Capture(ZH01VisualReviewSetup.ReviewCameras[1],"hall");
    var root=new GameObject("Actual eave AOV camera");root.transform.position=new Vector3(10,11.2f,-45.5f);root.transform.rotation=Quaternion.LookRotation(new Vector3(4,15.4f,-38)-root.transform.position,Vector3.up);
    var camera=root.AddComponent<Camera>();camera.enabled=false;camera.fieldOfView=2*Mathf.Atan(36f/28/2/(1600f/900))*Mathf.Rad2Deg;camera.farClipPlane=10000;visuals.ConfigureCamera(camera);Capture(camera,"eave");
    var materials=ZH01VisualReviewSetup.Environment.GetComponent<ZH01InstancedEnvironment>().data.batches.Select(b=>b.material).Distinct().ToArray();
    File.WriteAllLines(Output+"/Actual_material_shaders.txt",materials.Select(m=>m.name+" => "+m.shader.name+" compileError="+ShaderUtil.ShaderHasError(m.shader)));
    if(materials.Any(m=>ShaderUtil.ShaderHasError(m.shader)))throw new Exception("Actual environment material shader compilation error");
    Debug.Log("ZH01_MATERIAL_AOV_CAPTURE_COMPLETE");
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{if(ZH01VisualReviewSetup.Environment)ZH01VisualReviewSetup.Environment.GetComponent<ZH01EnvironmentVisuals>().EndSceneLighting();AssetDatabase.SaveAssets();File.WriteAllBytes(graphics,bytes);}
   if(exit==0)try{ZH01NormalGpuProof.Verify();ZH01SkyGpuProof.Verify();}catch(Exception ex){Debug.LogException(ex);exit=1;}
   EditorApplication.Exit(exit);
  }
 }
}
