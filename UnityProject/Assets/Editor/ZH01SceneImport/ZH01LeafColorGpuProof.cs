using System;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
 public static class ZH01LeafColorGpuProof
 {
  [Serializable]class Probe{public string name;public float[] uv,color;public float alpha;}
  [Serializable]class Table{public Probe[] cases;}
  public static void Run()
  {
   int exit=0;var prior=RenderTexture.active;var target=new RenderTexture(1,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);target.Create();var read=new Texture2D(1,1,TextureFormat.RGBAFloat,false,true);
   try
   {
    const string folder=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\FoliageTests";var probes=JsonUtility.FromJson<Table>(File.ReadAllText(folder+"/Blender_original_leaf_probes.json")).cases;var report=new System.Text.StringBuilder("Actual original Blender node base color/opacity vs native GPU graph sampling at16 leaf UV points. Does not test illumination.\n");float colorError=0,alphaError=0;
    foreach(var probe in probes)
    {
     var source=new Material(Shader.Find("SoundSmuggler/ZH01/SourceSurface"));var material=new Material(Shader.Find("Hidden/ZH01/SourceImageGraphProbe"));
     try{if(!ZH01MaterialRecipes.Apply(source,probe.name))throw new Exception("Missing original leaf recipe");material.CopyPropertiesFromMaterial(source);ZH01SourceColorPrograms.Apply(material,probe.name);material.SetVector("_ProbeUV",new Vector4(probe.uv[0],probe.uv[1],0,0));material.SetFloat("_ProbeMode",0);Graphics.SetRenderTarget(target);if(!material.SetPass(0))throw new Exception("Leaf graph probe shader unavailable");Graphics.DrawProceduralNow(MeshTopology.Triangles,3);RenderTexture.active=target;read.ReadPixels(new Rect(0,0,1,1),0,0);read.Apply();var actual=read.GetPixel(0,0);float error=Mathf.Max(Mathf.Abs(actual.r-probe.color[0]),Mathf.Abs(actual.g-probe.color[1]),Mathf.Abs(actual.b-probe.color[2]));colorError=Mathf.Max(colorError,error);material.SetFloat("_ProbeMode",1);Graphics.SetRenderTarget(target);material.SetPass(0);Graphics.DrawProceduralNow(MeshTopology.Triangles,3);read.ReadPixels(new Rect(0,0,1,1),0,0);read.Apply();float alpha=read.GetPixel(0,0).r;alphaError=Mathf.Max(alphaError,Mathf.Abs(alpha-probe.alpha));report.AppendLine(probe.name+" UV="+string.Join(",",probe.uv)+" nativeRGB="+actual.ToString("F8")+" BlenderRGB="+string.Join(",",probe.color)+" error="+error+" nativeAlpha="+alpha+" BlenderAlpha="+probe.alpha);}
     finally{UnityEngine.Object.DestroyImmediate(source);UnityEngine.Object.DestroyImmediate(material);}
    }
    report.AppendLine("maximum color error="+colorError+" opacity error="+alphaError);File.WriteAllText(folder+"/Actual_native_leaf_color_opacity.txt",report.ToString());if(colorError>.004f||alphaError>.002f)throw new Exception(report.ToString());Debug.Log("ZH01_LEAF_COLOR_OPACITY_GPU_PASS "+report);
   }
   catch(Exception e){Debug.LogException(e);exit=1;}
   finally{RenderTexture.active=prior;target.Release();UnityEngine.Object.DestroyImmediate(target);UnityEngine.Object.DestroyImmediate(read);}
   EditorApplication.Exit(exit);
  }
 }
}
