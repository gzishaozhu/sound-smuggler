using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01CollisionTriangleRepair
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        public static void Repair()
        {
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"/Prefabs/ZH01_Environment.prefab");var unique=new HashSet<Mesh>();int repaired=0,added=0;
            foreach(var collider in prefab.GetComponentsInChildren<MeshCollider>(true))
            {
                var mesh=collider.sharedMesh;if(!mesh||!unique.Add(mesh)||mesh.bounds.size.magnitude<16)continue;
                var vertices=new List<Vector3>(mesh.vertices);var original=mesh.triangles;var result=new List<int>(original.Length);var edges=new Dictionary<ulong,int>();var pending=new Stack<Vector3Int>();bool changed=false;
                for(int i=0;i<original.Length;i+=3)pending.Push(new Vector3Int(original[i],original[i+1],original[i+2]));
                while(pending.Count>0)
                {
                    var t=pending.Pop();float ab=(vertices[t.x]-vertices[t.y]).sqrMagnitude,bc=(vertices[t.y]-vertices[t.z]).sqrMagnitude,ca=(vertices[t.z]-vertices[t.x]).sqrMagnitude;
                    if(Mathf.Max(ab,Mathf.Max(bc,ca))<=256){result.Add(t.x);result.Add(t.y);result.Add(t.z);continue;}
                    changed=true;int a,b,c;if(ab>=bc&&ab>=ca){a=t.x;b=t.y;c=t.z;}else if(bc>=ca){a=t.y;b=t.z;c=t.x;}else{a=t.z;b=t.x;c=t.y;}
                    ulong key=((ulong)(uint)Math.Min(a,b)<<32)|(uint)Math.Max(a,b);if(!edges.TryGetValue(key,out var mid)){mid=vertices.Count;vertices.Add((vertices[a]+vertices[b])*.5f);edges[key]=mid;}
                    pending.Push(new Vector3Int(a,mid,c));pending.Push(new Vector3Int(mid,b,c));
                    if(vertices.Count>2000000)throw new Exception("Unexpected collision subdivision expansion: "+mesh.name);
                }
                if(!changed)continue;added+=vertices.Count-mesh.vertexCount;mesh.SetVertices(vertices);mesh.SetTriangles(result,0);mesh.RecalculateBounds();EditorUtility.SetDirty(mesh);repaired++;
            }
            AssetDatabase.SaveAssets();Directory.CreateDirectory(Root+"/Reports");File.WriteAllText(Root+"/Reports/CollisionTessellation.txt","Split only edges longer than16m. Positions stay on exactly the original triangles; visual geometry untouched. Corrects PhysX build pre-bake oversized-triangle rejection. Meshes="+repaired+"; added vertices="+added);Debug.Log("ZH01_COLLISION_LARGE_TRIANGLES_REPAIRED meshes="+repaired+" vertices="+added);
        }
    }
}
