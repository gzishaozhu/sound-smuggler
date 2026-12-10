using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01NormalGpuProof
 {
  const string Output=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\NormalTests";
  [Serializable]class Test{public string name,file;public int width,height;public float[] center;public float size;}
  [Serializable]class Tests{public Test[] tests;}
  static string Check(Test test,int index)
  {
   var source=AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Environments/ZhouChapter01/Materials/"+test.name+".mat");if(!source)throw new Exception("Missing material "+test.name);
   var material=new Material(source){enableInstancing=true};ZH01MaterialRecipes.Apply(material,test.name);
   var primitive=GameObject.CreatePrimitive(PrimitiveType.Quad);var mesh=primitive.GetComponent<MeshFilter>().sharedMesh;UnityEngine.Object.DestroyImmediate(primitive);
   var center=new Vector3(test.center[0],test.center[2],test.center[1]);var root=new GameObject("Actual source normal test "+index);var camera=root.AddComponent<Camera>();camera.enabled=false;camera.transform.position=center+Vector3.up*3;camera.transform.rotation=Quaternion.LookRotation(Vector3.down,Vector3.forward);camera.orthographic=false;camera.fieldOfView=2*Mathf.Atan(test.size*.5f/3)*Mathf.Rad2Deg;camera.aspect=1;camera.allowHDR=true;camera.renderingPath=RenderingPath.DeferredShading;camera.nearClipPlane=.1f;camera.farClipPlane=10;camera.cullingMask=1<<9;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
   var data=ScriptableObject.CreateInstance<ZH01RenderData>();data.revision="source_light_linked_normal_proof";data.batches=new[]{new ZH01DrawBatch{mesh=mesh,material=material,layer=9,matrices=new[]{Matrix4x4.TRS(center,Quaternion.Euler(90,0,0),Vector3.one*test.size)},bounds=new Bounds(center,Vector3.one*test.size)}};var env=root.AddComponent<ZH01InstancedEnvironment>();env.data=data;
   var target=new RenderTexture(test.width,test.height,24,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();camera.targetTexture=target;var raw=new RenderTexture(test.width,test.height,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);raw.Create();var command=new CommandBuffer{name="Actual shader world-normal readback"};command.Blit(BuiltinRenderTextureType.GBuffer2,raw);camera.AddCommandBuffer(CameraEvent.AfterGBuffer,command);var read=new Texture2D(test.width,test.height,TextureFormat.RGBAFloat,false,true);var prior=RenderTexture.active;
   try
   {
    Shader.SetGlobalFloat("_ZH01PlanarReflectionEnabled",0);env.SubmitDraws(camera);camera.Render();if(camera.actualRenderingPath!=RenderingPath.DeferredShading)throw new Exception("Normal proof requires actual deferred GBuffer; camera fell back to "+camera.actualRenderingPath);RenderTexture.active=raw;read.ReadPixels(new Rect(0,0,test.width,test.height),0,0);read.Apply();var actual=read.GetPixels();var sourceValues=new float[actual.Length*4];Buffer.BlockCopy(File.ReadAllBytes(Output+"/Blender_original_normal_"+index+".bytes"),0,sourceValues,0,sourceValues.Length*4);var angles=new System.Collections.Generic.List<float>();
    for(int y=2;y<test.height-2;y++)for(int x=2;x<test.width-2;x++){int i=y*test.width+x;var expected=new Vector3(sourceValues[i*4]*2-1,sourceValues[i*4+1]*2-1,sourceValues[i*4+2]*2-1);var value=actual[i];var normal=new Vector3(value.r*2-1,value.b*2-1,value.g*2-1);angles.Add(Vector3.Angle(expected,normal));}
    for(int i=0;i<actual.Length;i++){var v=actual[i];actual[i]=new Color(v.r,v.b,v.g,1);}read.SetPixels(actual);read.Apply();File.WriteAllBytes(Output+"/Unity_actual_normal_"+index+".exr",read.EncodeToEXR(Texture2D.EXRFlags.OutputAsFloat));var png=new Texture2D(test.width,test.height,TextureFormat.RGBA32,false,true);png.SetPixels(actual);png.Apply();File.WriteAllBytes(Output+"/Unity_actual_normal_"+index+".png",png.EncodeToPNG());UnityEngine.Object.DestroyImmediate(png);angles.Sort();return test.name+" shader="+material.shader.name+"; angular degrees mean="+angles.Average()+" p95="+angles[(int)(angles.Count*.95f)]+" max="+angles.Last();
   }
   finally{RenderTexture.active=prior;camera.RemoveCommandBuffer(CameraEvent.AfterGBuffer,command);command.Release();target.Release();raw.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(raw);UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(root);UnityEngine.Object.DestroyImmediate(data);UnityEngine.Object.DestroyImmediate(material);}
  }
  public static void Verify()
  {
   EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);var tests=JsonUtility.FromJson<Tests>(File.ReadAllText(Output+"/source_normal_references.json"));var reports=tests.tests.Select((t,i)=>Check(t,i)).ToArray();File.WriteAllLines(Output+"/Actual_normal_comparison.txt",reports);foreach(var report in reports)Debug.Log("ZH01_ORIGINAL_NORMAL_COMPARISON "+report);
  }
  public static void Run(){int exit=0;try{Verify();}catch(Exception ex){Debug.LogException(ex);exit=1;}EditorApplication.Exit(exit);}
 }
}
