using System;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01LandingCorrespondenceAudit
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        static string K(Vector3 p){return Mathf.RoundToInt(p.x*1000)+","+Mathf.RoundToInt(p.y*1000)+","+Mathf.RoundToInt(p.z*1000);}
        public static void Run()
        {
            var model=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"/SourceModels/02_ForecourtAndWings.fbx");var correction=ZH01EnvironmentImporter.Calibrate(model);var source=new HashSet<string>();var points=new List<Vector3>();var lines=new List<string>();
            foreach(var f in model.GetComponentsInChildren<MeshFilter>(true).Where(f=>f.name=="corner pavilion fitted upper floor around stair shaft.002"||f.name=="corner pavilion fitted upper floor around stair shaft.006"))
            {var m=correction*f.transform.localToWorldMatrix;foreach(var v in f.sharedMesh.vertices){var p=m.MultiplyPoint3x4(v);if(source.Add(K(p))){points.Add(p);lines.Add("SOURCE "+f.name+" "+p.ToString("F5"));}}}
            var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(Root+"/Generated/ZH01_RenderData.asset");var nearest=points.Select(p=>float.MaxValue).ToArray();
            foreach(var batch in data.batches)
            {
                if(batch.bounds.center.z>10||batch.bounds.center.z< -120||Mathf.Abs(batch.bounds.center.x)<35||Mathf.Abs(batch.bounds.center.x)>115)continue;
                var vertices=batch.mesh.vertices;
                foreach(var m in batch.matrices)
                {
                    var c=m.MultiplyPoint3x4(batch.mesh.bounds.center);if(Mathf.Abs(c.x)<35||Mathf.Abs(c.x)>115||c.z>10||c.z< -120)continue;int matches=0;var near=new List<string>();
                    foreach(var v in vertices)
                    {
                        var p=m.MultiplyPoint3x4(v);if(Mathf.Abs(p.x)<70||Mathf.Abs(p.x)>82||p.y<12||p.y>15||p.z< -65||p.z> -51)continue;
                        if(source.Contains(K(p)))matches++;
                        for(int j=0;j<points.Count;j++){float d=(p-points[j]).sqrMagnitude;if(d<nearest[j])nearest[j]=d;}
                        if(near.Count<12)near.Add(p.ToString("F5"));
                    }
                    if(near.Count>0)lines.Add("CANDIDATE material="+batch.material.name+" mesh="+batch.mesh.name+" sourceMatches="+matches+" sample="+string.Join(";",near));
                }
            }
            for(int i=0;i<points.Count;i++)lines.Add("NEAREST "+points[i].ToString("F5")+" d="+Mathf.Sqrt(nearest[i]));
            File.WriteAllLines(@"E:\game\ZH01_Blender_Rebuild\landing_correspondence_audit.txt",lines);Debug.Log("ZH01_LANDING_AUDIT_DONE sourceVertices="+source.Count);
        }
    }
}
