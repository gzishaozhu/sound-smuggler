using System;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01ImageGraphGpuProof
 {
  [Serializable]class Probe{public string name;public float[] point,color;public float roughness;}
  [Serializable]class Table{public Probe[] cases;}
  public static void Run(){int exit=0;try{Verify();}catch(Exception ex){Debug.LogException(ex);exit=1;}EditorApplication.Exit(exit);}
  public static void Verify()
  {
   const string folder=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\ImageGraphTests";
   var probes=JsonUtility.FromJson<Table>(File.ReadAllText(folder+"/Blender_source_graph_probes.json")).cases;var report=new System.Text.StringBuilder();float maxError=0;var prior=RenderTexture.active;bool srgb=GL.sRGBWrite;var rt=new RenderTexture(1,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();var read=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
   try
   {
    GL.sRGBWrite=false;
    foreach(var probe in probes)
    {
     var source=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface"));var mat=new Material(Shader.Find("Hidden/ZH01/SourceImageGraphProbe"));
     try
     {
      if(!ZH01MaterialRecipes.Apply(source,probe.name))throw new Exception("Missing original material "+probe.name);mat.CopyPropertiesFromMaterial(source);ZH01SourceColorPrograms.Apply(mat,probe.name);mat.SetVector("_ProbePosition",new Vector4(probe.point[0],probe.point[1],probe.point[2],1));Graphics.SetRenderTarget(rt);if(!mat.SetPass(0))throw new Exception("Image graph probe pass unavailable");Graphics.DrawProceduralNow(MeshTopology.Triangles,3);RenderTexture.active=rt;read.ReadPixels(new Rect(0,0,1,1),0,0);read.Apply();var actual=read.GetPixel(0,0);float error=Mathf.Max(Mathf.Abs(actual.r-probe.color[0]),Mathf.Abs(actual.g-probe.color[1]),Mathf.Abs(actual.b-probe.color[2]),Mathf.Abs(actual.a-probe.roughness));maxError=Mathf.Max(maxError,error);report.AppendLine(probe.name+": GPU="+actual.ToString("F8")+" Blender="+string.Join(",",probe.color)+" rough="+probe.roughness+" maxError="+error);
     }
     finally{UnityEngine.Object.DestroyImmediate(source);UnityEngine.Object.DestroyImmediate(mat);}
    }
    File.WriteAllText(folder+"/Unity_GPU_source_image_graph_comparison.txt",report.ToString());if(maxError>.003f)throw new Exception("Source image/material graph differs: "+report);Debug.Log("ZH01_SOURCE_IMAGE_GRAPH_GPU_PASS maxError="+maxError+" "+report);
   }
   finally{RenderTexture.active=prior;GL.sRGBWrite=srgb;UnityEngine.Object.DestroyImmediate(read);rt.Release();UnityEngine.Object.DestroyImmediate(rt);}
  }
 }
}
