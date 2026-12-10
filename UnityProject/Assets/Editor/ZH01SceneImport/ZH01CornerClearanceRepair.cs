using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using System.Linq;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01CornerClearanceRepair
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        static bool Inside(Vector3 p,float x)
        {
            const float e=.002f;return p.x>=x-1.8f-e&&p.x<=x+1.8f+e&&p.y>=13.25f-e&&p.y<=13.75f+e&&p.z>=-63.75f-e&&p.z<=-53+e;
        }
        static string TriangleKey(Vector3 a,Vector3 b,Vector3 c)
        {
            Func<Vector3,string> key=p=>Mathf.RoundToInt(p.x*1000)+","+Mathf.RoundToInt(p.y*1000)+","+Mathf.RoundToInt(p.z*1000);
            var keys=new[]{key(a),key(b),key(c)};Array.Sort(keys,StringComparer.Ordinal);return string.Join("/",keys);
        }
        public static void ApplyExactSourceTriangles()
        {
            var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"/Generated/ZH01_RenderData.asset");if(data.revision.Contains("exact_source_floor_triangles"))return;
            var model=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"/SourceModels/02_ForecourtAndWings.fbx");var correction=ZH01EnvironmentImporter.Calibrate(model);var expected=new HashSet<string>();
            foreach(var f in model.GetComponentsInChildren<MeshFilter>(true).Where(f=>f.name=="corner pavilion fitted upper floor around stair shaft.002"||f.name=="corner pavilion fitted upper floor around stair shaft.006"))
            {
                var matrix=correction*f.transform.localToWorldMatrix;var vertices=f.sharedMesh.vertices.Select(matrix.MultiplyPoint3x4).ToArray();var tris=f.sharedMesh.triangles;
                for(int i=0;i<tris.Length;i+=3)expected.Add(TriangleKey(vertices[tris[i]],vertices[tris[i+1]],vertices[tris[i+2]]));
            }
            if(expected.Count==0)throw new Exception("Expected exact native source landing triangles missing");
            var matched=new HashSet<string>();int touched=0;
            foreach(var batch in data.batches.Where(b=>AssetDatabase.GetAssetPath(b.mesh).Contains("/v146_headroom_")).GroupBy(b=>b.mesh).Select(g=>g.First()))
            {
                var mesh=batch.mesh;var vertices=mesh.vertices;var normals=mesh.normals;var triangles=mesh.triangles;var restore=new bool[vertices.Length];
                for(int t=0;t<triangles.Length;t+=3)
                {
                    int a=triangles[t],b=triangles[t+1],c=triangles[t+2];
                    if(((Inside(vertices[a],76)&&Inside(vertices[b],76)&&Inside(vertices[c],76))||(Inside(vertices[a],-76)&&Inside(vertices[b],-76)&&Inside(vertices[c],-76)))&&vertices[a].y>=13.649f&&vertices[b].y>=13.649f&&vertices[c].y>=13.649f)restore[a]=restore[b]=restore[c]=true;
                }
                for(int i=0;i<vertices.Length;i++)if(restore[i]){vertices[i].y=13.75f+(vertices[i].y-13.75f)/.2f;if(normals.Length==vertices.Length){var n=normals[i];n.y*=.2f;normals[i]=n.normalized;}}
                var mark=new bool[vertices.Length];
                for(int t=0;t<triangles.Length;t+=3)
                {
                    int a=triangles[t],b=triangles[t+1],c=triangles[t+2];var key=TriangleKey(vertices[a],vertices[b],vertices[c]);if(expected.Contains(key)){mark[a]=mark[b]=mark[c]=true;matched.Add(key);}
                }
                for(int i=0;i<vertices.Length;i++)if(mark[i]){vertices[i].y=13.75f+(vertices[i].y-13.75f)*.2f;if(normals.Length==vertices.Length){var n=normals[i];n.y/=.2f;normals[i]=n.normalized;}touched++;}
                mesh.vertices=vertices;if(normals.Length==vertices.Length)mesh.normals=normals;mesh.RecalculateBounds();if(mesh.uv.Length==vertices.Length)mesh.RecalculateTangents();EditorUtility.SetDirty(mesh);
            }
            if(matched.Count!=expected.Count)throw new Exception("Exact landing geometry correspondence incomplete: "+matched.Count+"/"+expected.Count);
            data.revision+=";exact_source_floor_triangles";EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
            File.AppendAllText(Root+"/Reports/CornerHeadroomRepair.txt","\nExact follow-up: restored surrounding roof/stone vertices; repaired ONLY triangles matched to the two actual native source landing objects. Unique source triangles="+matched.Count+"; vertices="+touched+".");Debug.Log("ZH01_EXACT_SOURCE_LANDING_REPAIR_PASS triangles="+matched.Count+" vertices="+touched);
        }
        public static void Apply()
        {
            var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"/Generated/ZH01_RenderData.asset");
            if(data.revision.Contains("v146_corner_headroom"))return;
            var result=new List<ZH01DrawBatch>();int repairedInstances=0,repairedVertices=0;
            var targets=new[]{new Bounds(new Vector3(76,13.5f,-58.375f),new Vector3(3.604f,.504f,10.754f)),new Bounds(new Vector3(-76,13.5f,-58.375f),new Vector3(3.604f,.504f,10.754f))};
            foreach(var batch in data.batches)
            {
                if(!batch.bounds.Intersects(targets[0])&&!batch.bounds.Intersects(targets[1])){result.Add(batch);continue;}
                var remaining=new List<Matrix4x4>();var sourceVertices=batch.mesh.vertices;var sourceNormals=batch.mesh.normals;var uv=batch.mesh.uv;var colors=batch.mesh.colors;var triangles=batch.mesh.GetTriangles(batch.submesh);
                foreach(var matrix in batch.matrices)
                {
                    var vertices=new Vector3[sourceVertices.Length];for(int i=0;i<vertices.Length;i++)vertices[i]=matrix.MultiplyPoint3x4(sourceVertices[i]);
                    var marked=new bool[vertices.Length];int changed=0;
                    for(int t=0;t<triangles.Length;t+=3)
                    {
                        int a=triangles[t],b=triangles[t+1],c=triangles[t+2];
                        if((Inside(vertices[a],76)&&Inside(vertices[b],76)&&Inside(vertices[c],76))||(Inside(vertices[a],-76)&&Inside(vertices[b],-76)&&Inside(vertices[c],-76))){marked[a]=marked[b]=marked[c]=true;}
                    }
                    for(int i=0;i<vertices.Length;i++)if(marked[i]&&vertices[i].y<13.749f){vertices[i].y=13.75f+(vertices[i].y-13.75f)*.2f;changed++;}
                    if(changed==0){remaining.Add(matrix);continue;}
                    var mesh=new Mesh{name="v146 unchanged landing top with corrected underside "+repairedInstances,indexFormat=IndexFormat.UInt32};mesh.vertices=vertices;
                    if(sourceNormals.Length==vertices.Length)
                    {
                        var normals=new Vector3[vertices.Length];var normalMatrix=matrix.inverse.transpose;
                        for(int i=0;i<normals.Length;i++){var n=normalMatrix.MultiplyVector(sourceNormals[i]);if(marked[i])n.y/=.2f;normals[i]=n.normalized;}mesh.normals=normals;
                    }
                    if(uv.Length==vertices.Length)mesh.uv=uv;if(colors.Length==vertices.Length)mesh.colors=colors;mesh.triangles=triangles;mesh.RecalculateBounds();if(uv.Length==vertices.Length&&sourceNormals.Length==vertices.Length)mesh.RecalculateTangents();
                    string path=Root+"/Generated/Meshes/v146_headroom_"+repairedInstances.ToString("D3")+".asset";AssetDatabase.CreateAsset(mesh,path);
                    result.Add(new ZH01DrawBatch{mesh=mesh,submesh=0,material=batch.material,layer=batch.layer,matrices=new[]{Matrix4x4.identity},bounds=mesh.bounds});repairedInstances++;repairedVertices+=changed;
                }
                if(remaining.Count>0)result.Add(new ZH01DrawBatch{mesh=batch.mesh,submesh=batch.submesh,material=batch.material,layer=batch.layer,matrices=remaining.ToArray(),bounds=batch.bounds});
            }
            if(repairedInstances==0)throw new Exception("Expected original corner landing geometry was not found. Do not certify repaired headroom.");
            data.batches=result.ToArray();data.revision+=";v146_corner_headroom";EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
            File.WriteAllText(Root+"/Reports/CornerHeadroomRepair.txt","Two landing footprints and topY13.75 remain unchanged; underside13.25 raised to13.65, matching source Blender v146. Modified triangle-contained vertices="+repairedVertices+"; world mesh instances="+repairedInstances+". Dedicated collisions must use the same two plank underside positions. Other scene geometry retained.");Debug.Log("ZH01_V146_VISUAL_HEADROOM_REPAIRED instances="+repairedInstances+" vertices="+repairedVertices);
        }
    }
}
