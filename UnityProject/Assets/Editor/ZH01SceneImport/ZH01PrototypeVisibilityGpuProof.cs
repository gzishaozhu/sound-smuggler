using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01PrototypeVisibilityGpuProof
 {
  public static void Run()
  {
   int exit=0;Mesh proofMesh=null;GameObject go=null,primitive=null;Material material=null;ZH01RenderData data=null;RenderTexture target=null;Texture2D read=null;var prior=RenderTexture.active;
   try
   {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);RenderSettings.skybox=null;RenderSettings.ambientMode=AmbientMode.Skybox;RenderSettings.ambientIntensity=1;RenderSettings.reflectionIntensity=0;var sh=new SphericalHarmonicsL2();sh.AddAmbientLight(new Color(.18f,.07f,.31f,1));RenderSettings.ambientProbe=sh;Shader.SetGlobalFloat("_ZH01SkyVisibilityEnabled",0);Shader.SetGlobalFloat("_ZH01IndirectIrradianceProof",1);Shader.SetGlobalFloat("_ZH01StaticShadowEnabled",0);
    primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=UnityEngine.Object.Instantiate(primitive.GetComponent<MeshFilter>().sharedMesh);proofMesh=mesh;var colors=new Color[mesh.vertexCount];for(int i=0;i<colors.Length;i++)colors[i]=new Color(1,1,1,.25f);mesh.colors=colors;UnityEngine.Object.DestroyImmediate(primitive);primitive=null;material=new Material(Shader.Find("SoundSmuggler/ZH01/Materials/8b1e2b578dad")){enableInstancing=true};material.SetFloat("_SourcePrototypeAOEnabled",1);material.SetColor("_Color",Color.black);material.SetFloat("_Metallic",1);material.SetFloat("_DielectricF0",0);
    go=new GameObject("Independent scene-linear ambient irradiance test");var camera=go.AddComponent<Camera>();camera.enabled=false;camera.fieldOfView=30;camera.nearClipPlane=.1f;camera.farClipPlane=5;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.cullingMask=1<<9;data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="independent_scene_linear_ambient";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(new Vector3(0,0,3),Quaternion.identity,Vector3.one*5)},bounds=new Bounds(new Vector3(0,0,3),Vector3.one*5)}};var environment=go.AddComponent<ZH01InstancedEnvironment>();environment.data=data;
    target=new RenderTexture(3,3,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();camera.targetTexture=target;var block=new MaterialPropertyBlock();block.CopySHCoefficientArraysFrom(new[]{sh});block.CopyProbeOcclusionArrayFrom(new[]{Vector4.one});Graphics.DrawMeshInstanced(mesh,0,material,data.batches[0].matrices,1,block,ShadowCastingMode.Off,true,9,camera,LightProbeUsage.CustomProvided);camera.Render();RenderTexture.active=target;read=new Texture2D(3,3,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,3,3),0,0);read.Apply();var actual=read.GetPixel(1,1);var expected=new Color[1];sh.Evaluate(new[]{Vector3.back},expected);expected[0]*=.25f;float error=Mathf.Max(Mathf.Abs(actual.r-expected[0].r),Mathf.Abs(actual.g-expected[0].g),Mathf.Abs(actual.b-expected[0].b));string report="Actual source surface indirect irradiance before display effects="+actual.ToString("F7")+"; injected scene-linear SH="+expected[0].ToString("F7")+"; maxError="+error;Directory.CreateDirectory(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\IndirectTests");File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\IndirectTests\Actual_prototype_visibility_linear_irradiance.txt",report);Debug.Log("ZH01_PROTOTYPE_VISIBILITY_LINEAR_IRRADIANCE_REPORT "+report);if(error>.002f)throw new Exception(report);
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{Shader.SetGlobalFloat("_ZH01IndirectIrradianceProof",0);RenderTexture.active=prior;if(go)UnityEngine.Object.DestroyImmediate(go);if(primitive)UnityEngine.Object.DestroyImmediate(primitive);if(proofMesh)UnityEngine.Object.DestroyImmediate(proofMesh);if(material)UnityEngine.Object.DestroyImmediate(material);if(data)UnityEngine.Object.DestroyImmediate(data);if(target){target.Release();UnityEngine.Object.DestroyImmediate(target);}if(read)UnityEngine.Object.DestroyImmediate(read);}
   EditorApplication.Exit(exit);
  }
 }
}
