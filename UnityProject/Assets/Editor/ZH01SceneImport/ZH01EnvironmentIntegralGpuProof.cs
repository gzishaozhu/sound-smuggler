using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01EnvironmentIntegralGpuProof
 {
  [Serializable]class Test{public float degrees,roughness,expected;}
  [Serializable]class Tests{public Test[] tests;}
  public static void Run()
  {
   string settings=Path.GetFullPath("ProjectSettings/GraphicsSettings.asset");var bytes=File.ReadAllBytes(settings);var oldShader=GraphicsSettings.GetCustomShader(BuiltinShaderType.DeferredReflections);var oldMode=GraphicsSettings.GetShaderMode(BuiltinShaderType.DeferredReflections);int exit=0;GameObject root=null;ZH01RenderData data=null;Material material=null;Cubemap cube=null;RenderTexture target=null;Texture2D read=null;var prior=RenderTexture.active;
   try
   {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);RenderSettings.skybox=null;RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=1;RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;cube=new Cubemap(16,TextureFormat.RGBAFloat,true);var radiance=new Color(.18f,.07f,.31f,1);
    for(int face=0;face<6;face++)for(int mip=0;mip<cube.mipmapCount;mip++){int size=Mathf.Max(1,16>>mip);var colors=new Color[size*size];for(int i=0;i<colors.Length;i++)colors[i]=radiance;cube.SetPixels(colors,(CubemapFace)face,mip);}cube.Apply(false,false);RenderSettings.customReflection=cube;
    Shader.SetGlobalFloat("_ZH01SkyVisibilityEnabled",0);Shader.SetGlobalFloat("_ZH01NativeReflectionGammaEncoded",0);Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",0);Shader.SetGlobalFloat("_ZH01UseBlenderDielectricIntegral",1);Shader.SetGlobalTexture("_ZH01BlenderDielectricIntegral",ZH01LinkedLightAssets.PrepareDielectricIntegral());Shader.SetGlobalTexture("_ZH01GgxIntegral",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environments/ZhouChapter01/Generated/ZH01_GgxIntegral.asset"));
    GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredReflections,Shader.Find("Hidden/ZH01/LinearDeferredReflections"));GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredReflections,BuiltinShaderMode.UseCustom);
    var primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};material.SetColor("_Color",Color.black);material.SetFloat("_Metallic",0);material.SetFloat("_DielectricF0",.04f);
    root=new GameObject("Actual source dielectric environment response proof");var camera=root.AddComponent<Camera>();camera.enabled=false;camera.fieldOfView=10;camera.aspect=1;camera.nearClipPlane=.1f;camera.farClipPlane=20;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.cullingMask=1<<9;
    data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_environment_integral_proof";var center=new Vector3(0,0,3);data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(center,Quaternion.identity,Vector3.one*20)},bounds=new Bounds(center,Vector3.one*20)}};var environment=root.AddComponent<ZH01InstancedEnvironment>();environment.data=data;root.AddComponent<ZH01SourcePropertiesPass>().environment=environment;target=new RenderTexture(3,3,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();camera.targetTexture=target;read=new Texture2D(3,3,TextureFormat.RGBAFloat,false,true);
    const string folder=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\EnvironmentIntegralTests";var tests=JsonUtility.FromJson<Tests>(File.ReadAllText(folder+"/Independent_Cycles_integral_checks.json")).tests;float maxError=0;var report=new System.Text.StringBuilder("Actual native deferred source material + production reflection shader vs independent single-plane Cycles MULTI_GGX/IOR1.5 under known uniform environment.\n");
    foreach(var test in tests){float angle=test.degrees*Mathf.Deg2Rad;var view=new Vector3(Mathf.Sin(angle),0,-Mathf.Cos(angle));camera.transform.position=center+view*3;camera.transform.rotation=Quaternion.LookRotation(-view,Vector3.up);material.SetFloat("_Roughness",test.roughness);for(int frame=0;frame<2;frame++){environment.SubmitDraws(camera);camera.Render();}RenderTexture.active=target;read.ReadPixels(new Rect(0,0,3,3),0,0);read.Apply();var actual=read.GetPixel(1,1);float ratio=actual.r/(radiance.r*test.expected);maxError=Mathf.Max(maxError,Mathf.Abs(ratio-1));report.AppendLine("angle="+test.degrees+" rough="+test.roughness+" native="+actual.ToString("F8")+" Cycles reflectance="+test.expected+" native/expected="+ratio);}
    report.AppendLine("maximum relative error="+maxError);File.WriteAllText(folder+"/Actual_native_environment_integral.txt",report.ToString());if(maxError>.06f)throw new Exception(report.ToString());Debug.Log("ZH01_ENVIRONMENT_INTEGRAL_GPU_PASS "+report);
   }
   catch(Exception e){Debug.LogException(e);exit=1;}
   finally{Shader.SetGlobalFloat("_ZH01UseBlenderDielectricIntegral",0);RenderTexture.active=prior;if(root)UnityEngine.Object.DestroyImmediate(root);if(material)UnityEngine.Object.DestroyImmediate(material);if(data)UnityEngine.Object.DestroyImmediate(data);RenderSettings.customReflection=null;if(cube)UnityEngine.Object.DestroyImmediate(cube);if(target){target.Release();UnityEngine.Object.DestroyImmediate(target);}if(read)UnityEngine.Object.DestroyImmediate(read);GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredReflections,oldShader);GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredReflections,oldMode);AssetDatabase.SaveAssets();File.WriteAllBytes(settings,bytes);}
   EditorApplication.Exit(exit);
  }
 }
}
