using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01LocalReflectionSelectionProof
 {
  public static void Run()
  {
   string settings=Path.GetFullPath("ProjectSettings/GraphicsSettings.asset");var bytes=File.ReadAllBytes(settings);var oldShader=GraphicsSettings.GetCustomShader(BuiltinShaderType.DeferredReflections);var oldMode=GraphicsSettings.GetShaderMode(BuiltinShaderType.DeferredReflections);int exit=0;GameObject root=null,primitive=null;ZH01RenderData data=null;Material material=null;Cubemap cube=null,localCube=null;GameObject localRoot=null;RenderTexture rt=null;Texture2D read=null;var prior=RenderTexture.active;
   try
   {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);RenderSettings.skybox=null;RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=1;RenderSettings.defaultReflectionMode=DefaultReflectionMode.Custom;cube=new Cubemap(16,TextureFormat.RGBAFloat,true);var expected=new Color(.18f,.07f,.31f,1);
    for(int face=0;face<6;face++)for(int mip=0;mip<cube.mipmapCount;mip++){int size=Mathf.Max(1,16>>mip);var colors=new Color[size*size];for(int i=0;i<colors.Length;i++)colors[i]=expected;cube.SetPixels(colors,(CubemapFace)face,mip);}cube.Apply(false,false);RenderSettings.customReflection=cube;Shader.SetGlobalFloat("_ZH01SkyVisibilityEnabled",0);Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);
    Shader.SetGlobalFloat("_ZH01NativeReflectionGammaEncoded",0);Shader.SetGlobalFloat("_ZH01DisableNativeEnvironmentSpec",0);Shader.SetGlobalTexture("_ZH01GgxIntegral",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Environments/ZhouChapter01/Generated/ZH01_GgxIntegral.asset"));
    var localColor=new Color(.7f,.11f,.035f,1);localCube=new Cubemap(16,TextureFormat.RGBAFloat,true);for(int face=0;face<6;face++)for(int mip=0;mip<localCube.mipmapCount;mip++){int size=Mathf.Max(1,16>>mip);var colors=new Color[size*size];for(int i=0;i<colors.Length;i++)colors[i]=localColor;localCube.SetPixels(colors,(CubemapFace)face,mip);}localCube.Apply(false,false);localRoot=new GameObject("Independent actual local reflection volume");localRoot.transform.position=new Vector3(0,0,3);var probe=localRoot.AddComponent<ReflectionProbe>();probe.mode=ReflectionProbeMode.Custom;probe.customBakedTexture=localCube;probe.size=Vector3.one*30;probe.boxProjection=true;probe.blendDistance=1;probe.importance=100;probe.enabled=false;
    GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredReflections,Shader.Find("Hidden/ZH01/LinearDeferredReflections"));GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredReflections,BuiltinShaderMode.UseCustom);
    primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);primitive=null;material=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface")){enableInstancing=true};material.SetColor("_Color",Color.white);material.SetFloat("_Metallic",1);material.SetFloat("_Roughness",0);
    root=new GameObject("Controlled scene-linear deferred reflection and water exclusion proof");var camera=root.AddComponent<Camera>();camera.enabled=false;camera.fieldOfView=30;camera.aspect=1;camera.nearClipPlane=.1f;camera.farClipPlane=5;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.cullingMask=1<<9;
    data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_reflection_proof";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(new Vector3(0,0,3),Quaternion.identity,Vector3.one*5)},bounds=new Bounds(new Vector3(0,0,3),Vector3.one*5)}};var env=root.AddComponent<ZH01InstancedEnvironment>();env.data=data;root.AddComponent<ZH01SourcePropertiesPass>().environment=env;rt=new RenderTexture(3,3,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();camera.targetTexture=rt;read=new Texture2D(3,3,TextureFormat.RGBAFloat,false,true);var values=new Color[2];
    for(int state=0;state<2;state++){material.SetFloat("_WaterSurface",0);probe.enabled=state==1;for(int frame=0;frame<2;frame++){env.SubmitDraws(camera);camera.Render();}RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,3,3),0,0);read.Apply();values[state]=read.GetPixel(1,1);}
    float error=Mathf.Max(Mathf.Abs(values[0].r-expected.r),Mathf.Abs(values[0].g-expected.g),Mathf.Abs(values[0].b-expected.b),Mathf.Abs(values[1].r-localColor.r),Mathf.Abs(values[1].g-localColor.g),Mathf.Abs(values[1].b-localColor.b));string report="Actual instanced native deferred mirror: default="+values[0].ToString("F7")+" expected="+expected+" local volume="+values[1].ToString("F7")+" expected="+localColor+" maximumError="+error;Directory.CreateDirectory(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\ReflectionVolumeTests");File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\ReflectionVolumeTests\Actual_local_reflection_selection.txt",report);if(error>.004f)throw new Exception(report);Debug.Log("ZH01_NATIVE_LOCAL_REFLECTION_SELECTION_PASS "+report);
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{RenderTexture.active=prior;if(localRoot)UnityEngine.Object.DestroyImmediate(localRoot);if(localCube)UnityEngine.Object.DestroyImmediate(localCube);if(root)UnityEngine.Object.DestroyImmediate(root);if(primitive)UnityEngine.Object.DestroyImmediate(primitive);if(material)UnityEngine.Object.DestroyImmediate(material);if(data)UnityEngine.Object.DestroyImmediate(data);RenderSettings.customReflection=null;if(cube)UnityEngine.Object.DestroyImmediate(cube);if(rt){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}if(read)UnityEngine.Object.DestroyImmediate(read);GraphicsSettings.SetCustomShader(BuiltinShaderType.DeferredReflections,oldShader);GraphicsSettings.SetShaderMode(BuiltinShaderType.DeferredReflections,oldMode);AssetDatabase.SaveAssets();File.WriteAllBytes(settings,bytes);}
   EditorApplication.Exit(exit);
  }
 }
}
