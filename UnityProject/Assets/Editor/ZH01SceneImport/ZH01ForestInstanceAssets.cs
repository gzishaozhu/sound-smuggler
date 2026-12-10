using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01ForestInstanceAssets
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  const string Revision="+actual_gn_forest_v165";
  static string ReadText(BinaryReader reader)=>Encoding.UTF8.GetString(reader.ReadBytes(reader.ReadUInt16()));
  static Bounds WorldBounds(Mesh mesh,Matrix4x4 matrix){var b=mesh.bounds;var c=matrix.MultiplyPoint3x4(b.center);var x=matrix.MultiplyVector(new Vector3(b.extents.x,0,0));var y=matrix.MultiplyVector(new Vector3(0,b.extents.y,0));var z=matrix.MultiplyVector(new Vector3(0,0,b.extents.z));return new Bounds(c,new Vector3(Mathf.Abs(x.x)+Mathf.Abs(y.x)+Mathf.Abs(z.x),Mathf.Abs(x.y)+Mathf.Abs(y.y)+Mathf.Abs(z.y),Mathf.Abs(x.z)+Mathf.Abs(y.z)+Mathf.Abs(z.z))*2);}
  public static void Install()
  {
   var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"Generated/ZH01_RenderData.asset");if(!data)throw new Exception("Original calibrated render data absent");if(data.revision.Contains(Revision)){Debug.Log("ZH01_GN_FOREST_ALREADY_INSTALLED");return;}
   var additions=new List<ZH01DrawBatch>();int instances=0;long repeatedVertices=0;var report=new StringBuilder("Recovered original Geometry Nodes instances omitted by native FBX. Original prototypes and actual evaluated matrices, no decimation, no billboard. Source receiver mask0/layer8.\n");
   using(var reader=new BinaryReader(File.OpenRead(Root+"SourceMetadata/source_gn_forest.bytes")))
   {
    if(Encoding.ASCII.GetString(reader.ReadBytes(8))!="ZH01GNF1")throw new Exception("Original GN forest header mismatch");int prototypes=reader.ReadInt32();if(prototypes!=2)throw new Exception("Expected original trunk and needles prototypes");
    for(int prototype=0;prototype<prototypes;prototype++)
    {
     string sourceName=ReadText(reader),materialName=ReadText(reader);int vertices=reader.ReadInt32(),indexCount=reader.ReadInt32(),count=reader.ReadInt32();if(vertices<1||vertices>300000||indexCount<3||indexCount>1000000||count!=10504)throw new Exception("Invalid source GN prototype dimensions");
     var positions=new Vector3[vertices];var normals=new Vector3[vertices];var uv=new Vector2[vertices];var originalNormals=new List<Vector3>(vertices);
     for(int i=0;i<vertices;i++){positions[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());normals[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());uv[i]=new Vector2(reader.ReadSingle(),reader.ReadSingle());originalNormals.Add(new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle()));}
     var indices=new int[indexCount];for(int i=0;i<indexCount;i++)indices[i]=reader.ReadInt32();var mesh=new Mesh{name="ZH01_GNForest_"+prototype+"_"+sourceName,indexFormat=IndexFormat.UInt32};mesh.vertices=positions;mesh.normals=normals;mesh.uv=uv;mesh.SetUVs(3,originalNormals);mesh.triangles=indices;mesh.RecalculateBounds();mesh.RecalculateTangents();
     string path=Root+"Generated/Meshes/ZH01_GNForest_"+prototype+".asset";var existing=AssetDatabase.LoadAssetAtPath<Mesh>(path);if(existing){EditorUtility.CopySerialized(mesh,existing);UnityEngine.Object.DestroyImmediate(mesh);mesh=existing;EditorUtility.SetDirty(mesh);}else AssetDatabase.CreateAsset(mesh,path);
     var material=AssetDatabase.LoadAssetAtPath<Material>(Root+"Materials/"+materialName+".mat");if(!material)throw new Exception("Missing unchanged source forest material "+materialName);material.enableInstancing=true;
     var cells=new Dictionary<Vector2Int,List<Matrix4x4>>();
     for(int i=0;i<count;i++){var matrix=new Matrix4x4();for(int r=0;r<4;r++)for(int c=0;c<4;c++)matrix[r,c]=reader.ReadSingle();var bounds=WorldBounds(mesh,matrix);var cell=new Vector2Int(Mathf.FloorToInt(bounds.center.x/48),Mathf.FloorToInt(bounds.center.z/48));if(!cells.TryGetValue(cell,out var list)){list=new List<Matrix4x4>();cells[cell]=list;}list.Add(matrix);}
     foreach(var cell in cells.OrderBy(c=>c.Key.x).ThenBy(c=>c.Key.y))for(int start=0;start<cell.Value.Count;start+=1023){var matrices=cell.Value.Skip(start).Take(1023).ToArray();var bounds=WorldBounds(mesh,matrices[0]);foreach(var matrix in matrices)bounds.Encapsulate(WorldBounds(mesh,matrix));additions.Add(new ZH01DrawBatch{mesh=mesh,submesh=0,material=material,layer=8,matrices=matrices,bounds=bounds});}
     instances+=count;repeatedVertices+=(long)count*vertices;report.AppendLine(sourceName+" material="+materialName+" vertices="+vertices+" triangles="+(indexCount/3)+" instances="+count+" spatialCells="+cells.Count);
    }
    if(reader.BaseStream.Position!=reader.BaseStream.Length)throw new Exception("Unconsumed original forest geometry payload");
   }
   if(instances!=21008)throw new Exception("Original forest instance count mismatch");var old=data.batches;data.batches=old.Concat(additions).ToArray();data.sourceRenderers+=instances;foreach(var batch in additions)data.worldBounds.Encapsulate(batch.bounds);data.revision+=Revision;EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
   report.AppendLine("Original existing batches="+old.Length+"; added batches="+additions.Count+"; original GN instances restored="+instances+"; repeated source vertices added="+repeatedVertices+"; all existing batches retained="+old.SequenceEqual(data.batches.Take(old.Length)));
   File.WriteAllText(Root+"Reports/ActualGeometryNodesForestRecovery.txt",report.ToString());Debug.Log("ZH01_ACTUAL_GN_FOREST_RECOVERED "+report);
  }
  public static void Run(){int exit=0;try{Install();}catch(Exception e){Debug.LogException(e);exit=1;}EditorApplication.Exit(exit);}
 }
}
