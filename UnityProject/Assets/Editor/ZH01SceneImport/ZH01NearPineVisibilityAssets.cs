using System;using System.IO;using System.Text;using System.Linq;using System.Collections.Generic;using UnityEditor;using UnityEngine;using UnityEngine.Rendering;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01NearPineVisibilityAssets
 {
  const string Root="Assets/Art/Environments/ZhouChapter01/";
  sealed class Replacement{public Mesh mesh;public Matrix4x4 nativeToCanonical;public float maxError;}
  static Mesh Near()
  {
   using(var r=new BinaryReader(File.OpenRead(Root+"SourceMetadata/canonical_original_leaf_geometry.bytes")))
   {
    if(Encoding.ASCII.GetString(r.ReadBytes(8))!="ZH01VLF1")throw new Exception("Invalid original leaf geometry");int n=r.ReadInt32(),ni=r.ReadInt32();if(n!=24480||ni!=36720)throw new Exception("Unexpected original leaf counts "+n+" "+ni);
    var p=new Vector3[n];var normals=new Vector3[n];var uv=new Vector2[n];var original=new List<Vector3>();var colors=new Color[n];
    for(int i=0;i<n;i++){p[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());normals[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());uv[i]=new Vector2(r.ReadSingle(),r.ReadSingle());original.Add(new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle()));colors[i]=new Color(1,1,1,r.ReadSingle());}
    var indices=new int[ni];for(int i=0;i<ni;i++)indices[i]=r.ReadInt32();if(r.BaseStream.Position!=r.BaseStream.Length)throw new Exception("Trailing source leaf bytes");
    var mesh=new Mesh{name="ZH01_OriginalNearPineNeedles",indexFormat=IndexFormat.UInt32};mesh.vertices=p;mesh.normals=normals;mesh.uv=uv;mesh.SetUVs(3,original);mesh.colors=colors;mesh.triangles=indices;mesh.RecalculateBounds();mesh.RecalculateTangents();return mesh;
   }
  }
  sealed class Correspondence
  {
   public Vector3[] positions,normals;public Vector2[] uv;public Dictionary<Vector3Int,List<int>> cells=new Dictionary<Vector3Int,List<int>>();public HashSet<string> triangles;
   static Vector3Int Cell(Vector3 p)=>new Vector3Int(Mathf.RoundToInt(p.x*1000),Mathf.RoundToInt(p.y*1000),Mathf.RoundToInt(p.z*1000));
   static string Tri(int a,int b,int c){if(a>b){int t=a;a=b;b=t;}if(b>c){int t=b;b=c;c=t;}if(a>b){int t=a;a=b;b=t;}return a+","+b+","+c;}
   public Correspondence(Mesh mesh){positions=mesh.vertices;uv=mesh.uv;var ns=new List<Vector3>();mesh.GetUVs(3,ns);normals=ns.ToArray();for(int i=0;i<positions.Length;i++){var k=Cell(positions[i]);if(!cells.TryGetValue(k,out var list)){list=new List<int>();cells.Add(k,list);}list.Add(i);}var ind=mesh.triangles;triangles=new HashSet<string>();for(int i=0;i<ind.Length;i+=3)triangles.Add(Tri(ind[i],ind[i+1],ind[i+2]));}
   public float Check(Mesh native,Matrix4x4 frame)
   {
    var p=native.vertices;var t=native.uv;var ns=new List<Vector3>();native.GetUVs(3,ns);if(p.Length!=positions.Length||ns.Count!=p.Length)throw new Exception("Vertex/normal count changed");var map=new int[p.Length];var used=new HashSet<int>();float error=0;
    for(int i=0;i<p.Length;i++){Vector3 point=frame.MultiplyPoint3x4(p[i]);var key=Cell(point);int found=-1;float best=.001f;
     for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++)if(cells.TryGetValue(key+new Vector3Int(x,y,z),out var list))foreach(int j in list){float distance=(point-positions[j]).magnitude;if(distance<best&&(t[i]-uv[j]).sqrMagnitude<1e-9f&&Vector3.Dot(ns[i].normalized,normals[j].normalized)>.9999f){found=j;best=distance;}}
     if(found<0)throw new Exception("No original position/UV/normal correspondence at vertex "+i+" local="+point);map[i]=found;used.Add(found);error=Mathf.Max(error,best);
    }
    if(used.Count!=positions.Length)throw new Exception("Non-bijective original leaf correspondence "+used.Count);
    var indices=native.triangles;if(indices.Length!=triangles.Count*3)throw new Exception("Triangle counts differ");var mapped=new HashSet<string>();for(int i=0;i<indices.Length;i+=3)mapped.Add(Tri(map[indices[i]],map[indices[i+1]],map[indices[i+2]]));if(!mapped.SetEquals(triangles))throw new Exception("Original triangle topology differs");return error;
   }
  }
  static Dictionary<string,Matrix4x4> Frames(){var result=new Dictionary<string,Matrix4x4>();using(var r=new BinaryReader(File.OpenRead(Root+"SourceMetadata/source_object_frames.bytes"))){if(Encoding.ASCII.GetString(r.ReadBytes(8))!="ZH01OBJ1")throw new Exception("Bad frames");int n=r.ReadInt32();for(int i=0;i<n;i++){string name=Encoding.UTF8.GetString(r.ReadBytes(r.ReadUInt16()));var m=new Matrix4x4();for(int a=0;a<4;a++)for(int b=0;b<4;b++)m[a,b]=r.ReadSingle();result[name]=m;}}return result;}
  public static void Audit(){int exit=0;try{Process(false);}catch(Exception e){Debug.LogException(e);exit=1;}EditorApplication.Exit(exit);}
  public static void InstallAndCapture(){try{Process(true);ZH01NativeVisualCapture.Run();}catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}}
  static void Process(bool install)
  {
   var near=Near();var hero=AssetDatabase.LoadAssetAtPath<Mesh>(Root+"Generated/Meshes/ZH01_GNForest_1.asset");var refs=new Dictionary<int,Mesh>{{24480,near},{45600,hero}};var lookup=refs.ToDictionary(k=>k.Key,k=>new Correspondence(k.Value));var frames=Frames();var swap=Matrix4x4.identity;swap[1,1]=swap[2,2]=0;swap[1,2]=swap[2,1]=1;
   var replacements=new Dictionary<Mesh,Replacement>();var failed=new Dictionary<Mesh,string>();var report=new StringBuilder("Exact original native leaf geometry correspondence, source local frames and complete topology checked before replacement.\n");
   foreach(string file in Directory.GetFiles(Root+"SourceModels","*.fbx")){
    var model=AssetDatabase.LoadAssetAtPath<GameObject>(file.Replace('\\','/'));var correction=ZH01EnvironmentImporter.Calibrate(model);
    foreach(var filter in model.GetComponentsInChildren<MeshFilter>(true)){
     var mesh=filter.sharedMesh;if(!mesh||replacements.ContainsKey(mesh)||failed.ContainsKey(mesh)||!refs.ContainsKey(mesh.vertexCount))continue;var renderer=filter.GetComponent<MeshRenderer>();if(!renderer||!renderer.sharedMaterials.Any(m=>m&&(m.name=="scanned pine needles"||m.name=="hero pine needles with natural light transmission")))continue;
     try{if(!frames.TryGetValue(filter.name,out var original))throw new Exception("Source frame missing "+filter.name);var frame=swap*original.inverse*swap*correction*filter.transform.localToWorldMatrix;float error=lookup[mesh.vertexCount].Check(mesh,frame);replacements.Add(mesh,new Replacement{mesh=refs[mesh.vertexCount],nativeToCanonical=frame,maxError=error});report.AppendLine("PASS "+mesh.name+" maxOriginalLocalError="+error);}
     catch(Exception e){failed[mesh]=e.Message;report.AppendLine("UNMATCHED "+mesh.name+": "+e.Message);}
    }
   }
   var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"Generated/ZH01_RenderData.asset");int batches=0,instances=0,unmatched=0;float maxWorldError=0;
   foreach(var batch in data.batches){if(batch.mesh==hero||!batch.material||!(batch.material.name=="scanned pine needles"||batch.material.name=="hero pine needles with natural light transmission"))continue;if(!replacements.TryGetValue(batch.mesh,out var replacement)){unmatched++;report.AppendLine("UNMATCHED_BATCH "+batch.mesh.name+" vertices="+batch.mesh.vertexCount);continue;}batches++;instances+=batch.matrices.Length;foreach(var matrix in batch.matrices){float scale=Mathf.Max(matrix.GetColumn(0).magnitude,Mathf.Max(matrix.GetColumn(1).magnitude,matrix.GetColumn(2).magnitude));maxWorldError=Mathf.Max(maxWorldError,scale*replacement.maxError);}}
   report.AppendLine("Matched mesh prototypes="+replacements.Count+"; failed="+failed.Count+"; target batches="+batches+"; instances="+instances+"; unmatched batches="+unmatched+"; conservative max world vertex displacement="+maxWorldError+" metres. Install="+install);
   File.WriteAllText(Root+"Reports/NearPineOriginalGeometryCorrespondence.txt",report.ToString());Debug.Log("ZH01_NEAR_PINE_CORRESPONDENCE "+report.ToString().Split('\n').LastOrDefault(x=>x.Length>0));
   if(install){
    if(batches!=273||instances!=1207||maxWorldError>.0003f)throw new Exception("Reviewed source correspondence changed; installation stopped");
    string meshPath=Root+"Generated/Meshes/ZH01_OriginalNearPineNeedles.asset";var saved=AssetDatabase.LoadAssetAtPath<Mesh>(meshPath);if(saved){EditorUtility.CopySerialized(near,saved);UnityEngine.Object.DestroyImmediate(near);}else{AssetDatabase.CreateAsset(near,meshPath);saved=near;}near=saved;
    var materials=new Dictionary<string,Material>();foreach(string name in new[]{"scanned pine needles","hero pine needles with natural light transmission"}){var source=AssetDatabase.LoadAssetAtPath<Material>(Root+"Materials/"+name+".mat");string path=Root+"Materials/"+(name=="scanned pine needles"?"Near_ScannedNeedlesVisibility":"Near_HeroNeedlesVisibility")+".mat";var material=AssetDatabase.LoadAssetAtPath<Material>(path);if(!material){material=new Material(source);AssetDatabase.CreateAsset(material,path);}material.name=name;if(!ZH01MaterialRecipes.Apply(material,name))throw new Exception("Source needle material unavailable");if(!material.HasProperty("_SourcePrototypeAOEnabled"))throw new Exception("Source AO shader missing");material.SetFloat("_SourcePrototypeAOEnabled",1);EditorUtility.SetDirty(material);materials[name]=material;}
    foreach(var batch in data.batches)if(replacements.TryGetValue(batch.mesh,out var replacement)&&materials.TryGetValue(batch.material.name,out var material)){var inverse=replacement.nativeToCanonical.inverse;for(int i=0;i<batch.matrices.Length;i++)batch.matrices[i]=batch.matrices[i]*inverse;batch.mesh=replacement.mesh==hero?hero:near;batch.material=material;}
    EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();Debug.Log("ZH01_NEAR_PINE_VISIBILITY_INSTALLED original source geometry retained; native instances="+instances+" unmatched batches retained="+unmatched);
   }else UnityEngine.Object.DestroyImmediate(near);
  }
 }
}
