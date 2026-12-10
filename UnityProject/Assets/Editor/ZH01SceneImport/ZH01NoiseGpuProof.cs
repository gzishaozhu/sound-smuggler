using System;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01NoiseGpuProof
    {
        [Serializable] class Probe {public float[] point;public float blenderValue;}
        [Serializable] class Table {public Probe[] cases;}
        public static void Run()
        {
            int exit=0;try{Verify();}catch(Exception ex){Debug.LogException(ex);exit=1;}EditorApplication.Exit(exit);
        }
        public static void Verify()
        {
            const string folder=@"E:\game\ZH01_Blender_Rebuild\UnityValidation\Calibration\NoiseTests";
            var cases=JsonUtility.FromJson<Table>(File.ReadAllText(folder+"/Blender_noise_probes.json")).cases;
            var input=new Texture2D(cases.Length,1,TextureFormat.RGBAFloat,false,true){filterMode=FilterMode.Point};for(int i=0;i<cases.Length;i++)input.SetPixel(i,0,new Color(cases[i].point[0],cases[i].point[1],cases[i].point[2],1));input.Apply();
            var material=new Material(Shader.Find("Hidden/ZH01/SourceNoiseProbe"));var rt=new RenderTexture(cases.Length,1,0,RenderTextureFormat.ARGBFloat,RenderTextureReadWrite.Linear);rt.Create();var prior=RenderTexture.active;bool srgb=GL.sRGBWrite;Texture2D read=null;
            try
            {
                GL.sRGBWrite=false;Graphics.Blit(input,rt,material);RenderTexture.active=rt;read=new Texture2D(cases.Length,1,TextureFormat.RGBAFloat,false,true);read.ReadPixels(new Rect(0,0,cases.Length,1),0,0);read.Apply();var result=new System.Text.StringBuilder();float max=0;
                for(int i=0;i<cases.Length;i++){float actual=read.GetPixel(i,0).r,error=Mathf.Abs(actual-cases[i].blenderValue);max=Mathf.Max(max,error);result.AppendLine("sample="+i+" actualGPU="+actual+" actualBlender="+cases[i].blenderValue+" error="+error);}
                File.WriteAllText(folder+"/Unity_GPU_noise_comparison.txt",result.ToString());if(max>.002f)throw new Exception("Source noise validation failed: "+result);Debug.Log("ZH01_EXACT_SOURCE_NOISE_GPU_PASS maxError="+max+" "+result);
            }
            finally{GL.sRGBWrite=srgb;RenderTexture.active=prior;if(read)UnityEngine.Object.DestroyImmediate(read);UnityEngine.Object.DestroyImmediate(input);UnityEngine.Object.DestroyImmediate(material);rt.Release();UnityEngine.Object.DestroyImmediate(rt);}
        }
    }
}
