using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01SkyGpuProof
 {
  const string Root="Assets/Art/Environments/ZhouChapter01";
  const string Output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\SkyTests";
  public static void Verify()
  {
   var priorSky=RenderSettings.skybox;
   try
   {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);var source=JsonUtility.FromJson<ZH01VisualReviewSetup.Parameters>(File.ReadAllText(Root+"/SourceMetadata/unity_scene_parameters.json"));var material=new Material(Shader.Find("SoundSmuggler/ZH01/BlenderEnvironmentSky"));material.SetTexture("_MainTex",ZH01SourceSkyAssets.Build());material.SetFloat("_Strength",source.cameraSkyStrength);material.SetFloat("_SourceHDRGammaEncoded",0);material.SetFloat("_NativeSkyGammaOutput",0);for(int r=0;r<3;r++)material.SetVector("_RotationRow"+r,new Vector4(source.skyRotation[r*3],source.skyRotation[r*3+1],source.skyRotation[r*3+2],0));RenderSettings.skybox=material;
    var reports=new System.Collections.Generic.List<string>();
    for(int index=0;index<2;index++)
    {
     int width=128,height=index==0?55:72;var root=new GameObject("Actual original sky comparison");var camera=root.AddComponent<Camera>();camera.enabled=false;camera.allowHDR=true;camera.clearFlags=CameraClearFlags.Skybox;camera.cullingMask=0;camera.aspect=(float)width/height;
     if(index==0){var c=source.cameras[0];camera.transform.position=new Vector3(c.position[0],c.position[1],c.position[2]);camera.transform.rotation=Quaternion.LookRotation(new Vector3(c.forward[0],c.forward[1],c.forward[2]),new Vector3(c.up[0],c.up[1],c.up[2]));camera.fieldOfView=2*Mathf.Atan(36f/20.5599994659f/2/camera.aspect)*Mathf.Rad2Deg;}
     else{camera.transform.position=new Vector3(10,11.2f,-45.5f);camera.transform.rotation=Quaternion.LookRotation(new Vector3(4,15.4f,-38)-camera.transform.position,Vector3.up);camera.fieldOfView=2*Mathf.Atan(36f/28/2/camera.aspect)*Mathf.Rad2Deg;}
     var rt=new RenderTexture(width,height,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();camera.targetTexture=rt;camera.Render();var prior=RenderTexture.active;RenderTexture.active=rt;var read=new Texture2D(width,height,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,width,height),0,0);read.Apply();var actual=read.GetPixels();var expected=new float[actual.Length*4];Buffer.BlockCopy(File.ReadAllBytes(Output+"/Blender_original_sky_"+index+".bytes"),0,expected,0,expected.Length*4);double error=0,energy=0;float max=0;
     for(int i=0;i<actual.Length;i++)for(int k=0;k<3;k++){float e=Mathf.Abs(actual[i][k]-expected[i*4+k]);error+=e;energy+=expected[i*4+k];max=Mathf.Max(max,e);}reports.Add("camera="+index+" meanAbsolute="+(error/(actual.Length*3))+" relativeL1="+(error/Math.Max(1e-8,energy))+" max="+max);
     if(error/Math.Max(1e-8,energy)>.01)throw new Exception("Actual scene-linear sky differs from Blender: "+reports.Last());File.WriteAllBytes(Output+"/Unity_original_sky_"+index+".exr",read.EncodeToEXR(Texture2D.EXRFlags.OutputAsFloat));RenderTexture.active=prior;rt.Release();UnityEngine.Object.DestroyImmediate(rt);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(root);
    }
    File.WriteAllLines(Output+"/Actual_sky_comparison.txt",reports);foreach(var report in reports)Debug.Log("ZH01_ORIGINAL_SKY_COMPARISON "+report);UnityEngine.Object.DestroyImmediate(material);
   }
   finally{RenderSettings.skybox=priorSky;}
  }
  public static void Run(){int exit=0;try{Verify();}catch(Exception ex){Debug.LogException(ex);exit=1;}EditorApplication.Exit(exit);}
 }
}
