using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01ForestGeometryAudit
 {
  [Serializable]class Item{public string name,mesh;public string[] materials;public float[] matrix;public int vertices;}
  [Serializable]class Report{public Item[] instances;}
  public static void Run()
  {
   int exit=0;
   try{var all=new System.Collections.Generic.List<Item>();foreach(var file in Directory.GetFiles("Assets/Art/Environments/ZhouChapter01/SourceModels","*.fbx")){var model=AssetDatabase.LoadAssetAtPath<GameObject>(file.Replace('\\','/'));var correction=ZH01EnvironmentImporter.Calibrate(model);foreach(var f in model.GetComponentsInChildren<MeshFilter>(true)){var renderer=f.GetComponent<MeshRenderer>();var materials=renderer?renderer.sharedMaterials.Select(m=>m?m.name:"missing").ToArray():new string[0];if(!materials.Any(name=>name.Contains("pine"))&&!f.name.Contains("rooted distant")&&!f.name.Contains("mountain"))continue;var matrix=correction*f.transform.localToWorldMatrix;all.Add(new Item{name=f.name,mesh=f.sharedMesh.name,vertices=f.sharedMesh.vertexCount,materials=materials,matrix=Enumerable.Range(0,16).Select(i=>matrix[i/4,i%4]).ToArray()});}}File.WriteAllText(@"E:\game\ZH01_Blender_Rebuild\actual_unity_all_forest_instances_v165.json",JsonUtility.ToJson(new Report{instances=all.ToArray()}));Debug.Log("ZH01_ACTUAL_NATIVE_ALL_FOREST_INSTANCE_AUDIT "+all.Count);}
   catch(Exception e){Debug.LogException(e);exit=1;}
   EditorApplication.Exit(exit);
  }
 }
}
