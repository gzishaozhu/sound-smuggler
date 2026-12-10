using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01MaterialGraphReloadProof
 {
  public static void Run()
  {
   const string root="Assets/Art/Environments/ZhouChapter01/";int exit=0;var prior=RenderTexture.active;GameObject go=null,primitive=null;Texture2D read=null;RenderTexture rt=null;ZH01RenderData data=null;
   try
   {
    var graphs=AssetDatabase.LoadAssetAtPath<ZH01MaterialGraphData>(root+"Generated/ZH01_SourceMaterialPrograms.asset");var material=AssetDatabase.LoadAssetAtPath<Material>(root+"Materials/charcoal tiles.mat");AssetDatabase.ImportAsset(AssetDatabase.GetAssetPath(material),ImportAssetOptions.ForceUpdate);
    RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;RenderSettings.reflectionIntensity=0;Shader.SetGlobalFloat("_ZH01SourceGraphRawProof",1);Shader.SetGlobalFloat("_ZH01ExactLinkedLighting",0);
    primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);primitive=null;
    var point=new Vector3(.13f,.71f,.37f);go=new GameObject("Actual instanced source graph after material reload");var camera=go.AddComponent<Camera>();camera.enabled=false;camera.transform.position=point-Vector3.forward*2;camera.fieldOfView=30;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.nearClipPlane=.1f;camera.farClipPlane=5;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;camera.cullingMask=1<<9;
    data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_reload_proof";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(point,Quaternion.identity,Vector3.one*2)},bounds=new Bounds(point,Vector3.one*2)}};
    var environment=go.AddComponent<ZH01InstancedEnvironment>();environment.data=data;environment.materialGraphData=graphs;rt=new RenderTexture(3,3,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();camera.targetTexture=rt;environment.SubmitDraws(camera);camera.Render();RenderTexture.active=rt;read=new Texture2D(3,3,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,3,3),0,0);read.Apply();var actual=read.GetPixel(1,1);float error=Mathf.Max(Mathf.Abs(actual.r-.0255017597f),Mathf.Abs(actual.g-.0296542458f),Mathf.Abs(actual.b-.0319695473f));
    string report="Actual DrawMeshInstanced after forced material asset reimport, serialized graph supplied through cached per-material draw properties. GPU="+actual.ToString("F8")+" expected=(.02550176,.02965425,.03196955); maxError="+error;File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\GraphTests\Unity_instanced_graph_reload.txt",report);if(error>.001f)throw new Exception(report);Debug.Log("ZH01_INSTANCED_GRAPH_RELOAD_GPU_PASS "+report);
   }
   catch(Exception ex){Debug.LogException(ex);exit=1;}
   finally{Shader.SetGlobalFloat("_ZH01SourceGraphRawProof",0);RenderTexture.active=prior;if(go)UnityEngine.Object.DestroyImmediate(go);if(primitive)UnityEngine.Object.DestroyImmediate(primitive);if(read)UnityEngine.Object.DestroyImmediate(read);if(rt){rt.Release();UnityEngine.Object.DestroyImmediate(rt);}if(data)UnityEngine.Object.DestroyImmediate(data);}
   EditorApplication.Exit(exit);
  }
 }
}
