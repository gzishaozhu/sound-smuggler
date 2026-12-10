using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01SmallPartOptimizer
    {
        const string Root = "Assets/Art/Environments/ZhouChapter01";
        static string Cell(Bounds b) { return Mathf.FloorToInt(b.center.x/48) + "_" + Mathf.FloorToInt(b.center.z/48); }
        public static void Optimize()
        {
            string path=Root+"/Generated/ZH01_RenderData.asset";var data=AssetDatabase.LoadAssetAtPath<ZH01RenderData>(path);
            if(!data)throw new Exception("Calibrated render data is missing.");
            string backup=Root+"/Generated/ZH01_RenderData_beforeSmallMerge.asset";
            if(!File.Exists(backup))AssetDatabase.CopyAsset(path,backup);
            var report=new List<string>();int threshold=512;
            foreach(int t in new[]{512,1024,2048})
            {
                long vertices=data.batches.Where(b=>b.mesh.vertexCount<=t).Sum(b=>(long)b.mesh.vertexCount*b.matrices.Length);
                report.Add("threshold="+t+"; expanded small-part vertices="+vertices);
                if(vertices<=8000000)threshold=t;
            }
            var small=data.batches.Where(b=>b.mesh.vertexCount<=threshold).ToArray();
            var keep=data.batches.Where(b=>b.mesh.vertexCount>threshold).ToList();int before=data.batches.Length,serial=0;
            var groups=small.GroupBy(b=>b.material.GetInstanceID()+"_"+b.layer+"_"+Cell(b.bounds));
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach(var group in groups)
                {
                    var first=group.First();var combined=new List<CombineInstance>();int vertices=0;
                    Action flush=()=>
                    {
                        if(combined.Count==0)return;
                        var mesh=new Mesh{name="ZH01 spatial small parts "+serial,indexFormat=IndexFormat.UInt32};mesh.CombineMeshes(combined.ToArray(),true,true,false);mesh.RecalculateBounds();
                        string meshPath=Root+"/Generated/Meshes/smallparts_"+serial.ToString("D5")+".asset";
                        var prior=AssetDatabase.LoadAssetAtPath<Mesh>(meshPath);
                        if(prior){EditorUtility.CopySerialized(mesh,prior);UnityEngine.Object.DestroyImmediate(mesh);mesh=prior;EditorUtility.SetDirty(mesh);}else AssetDatabase.CreateAsset(mesh,meshPath);
                        keep.Add(new ZH01DrawBatch{mesh=mesh,material=first.material,submesh=0,layer=first.layer,matrices=new[]{Matrix4x4.identity},bounds=mesh.bounds});serial++;combined.Clear();vertices=0;
                    };
                    foreach(var batch in group)foreach(var matrix in batch.matrices)
                    {
                        if(vertices+batch.mesh.vertexCount>100000)flush();
                        combined.Add(new CombineInstance{mesh=batch.mesh,subMeshIndex=batch.submesh,transform=matrix});vertices+=batch.mesh.vertexCount;
                    }
                    flush();
                }
                data.batches=keep.ToArray();data.revision+=";spatial small-part batching; visual/physics acceptance pending";EditorUtility.SetDirty(data);AssetDatabase.SaveAssets();
            }
            finally{AssetDatabase.StopAssetEditing();}
            report.Add("before="+before+"; after="+data.batches.Length+"; chosen threshold="+threshold+"; merged small-part chunks="+serial);
            report.Add("No decimation. Original vertices, normals, UVs, vertex colors and placements are transformed into spatial chunks. This count is not a measured frame rate.");
            File.WriteAllLines(Root+"/Reports/SmallPartOptimization.txt",report);Debug.Log("ZH01_SMALL_PART_OPTIMIZATION "+report[report.Count-2]);
        }
    }
}
