using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEditor;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01SourceColorPrograms
    {
        [Serializable] class Program {public string name,specializedShader;public bool enabled,roughEnabled;public int count,result,roughResult;public float[] program;public string[] issues;}
        [Serializable] class Table {public Program[] materials;}
        static Dictionary<string,Program> programs;
        public static ZH01MaterialGraphData CreateRuntimeData(IEnumerable<Material> materials)
        {
            const string path="Assets/Art/Environments/ZhouChapter01/Generated/ZH01_SourceMaterialPrograms.asset";
            var data=AssetDatabase.LoadAssetAtPath<ZH01MaterialGraphData>(path);
            if(!data){data=ScriptableObject.CreateInstance<ZH01MaterialGraphData>();AssetDatabase.CreateAsset(data,path);}
            var bindings=new List<ZH01MaterialGraphData.Binding>();
            foreach(var material in materials)
            {
                Apply(material,material.name);
                if(!programs.TryGetValue(material.name,out var p)||(!p.enabled&&!p.roughEnabled)||p.count>64)continue;
                var values=new Vector4[384];for(int i=0;i<p.program.Length/4;i++)values[i]=new Vector4(p.program[i*4],p.program[i*4+1],p.program[i*4+2],p.program[i*4+3]);
                bindings.Add(new ZH01MaterialGraphData.Binding{material=material,instructions=values,count=p.count,colorResult=p.result,roughnessResult=p.roughResult,colorEnabled=p.enabled,roughnessEnabled=p.roughEnabled});
            }
            data.bindings=bindings.ToArray();EditorUtility.SetDirty(data);return data;
        }
        public static void Apply(Material material,string name)
        {
            if(programs==null)
            {
                programs=new Dictionary<string,Program>();string path="Assets/Art/Environments/ZhouChapter01/SourceMetadata/source_color_programs.json";
                if(File.Exists(path))foreach(var p in JsonUtility.FromJson<Table>(File.ReadAllText(path)).materials)programs[p.name]=p;
            }
            material.SetFloat("_SourceColorProgramCount",0);
            if(!programs.TryGetValue(name,out var program)||(!program.enabled&&!program.roughEnabled)||program.count>64)return;
            var values=new Vector4[384];for(int i=0;i<program.program.Length/4;i++)values[i]=new Vector4(program.program[i*4],program.program[i*4+1],program.program[i*4+2],program.program[i*4+3]);
            material.SetVectorArray("_SourceColorProgram",values);material.SetFloat("_SourceColorProgramCount",program.count);material.SetFloat("_SourceColorProgramResult",program.result);material.SetFloat("_SourceColorEnabled",program.enabled?1:0);material.SetFloat("_SourceRoughnessEnabled",program.roughEnabled?1:0);material.SetFloat("_SourceRoughnessProgramResult",program.roughResult);
            string current=material.shader?material.shader.name:"";
            if(!string.IsNullOrEmpty(program.specializedShader)&&(current=="SoundSmuggler/ZH01/SourceSurface"||current.StartsWith("SoundSmuggler/ZH01/Materials/")))
            {
                var specialized=Shader.Find(program.specializedShader);if(!specialized||!specialized.isSupported||ShaderUtil.ShaderHasError(specialized))throw new Exception("Original material graph shader unavailable: "+program.name+" "+program.specializedShader);material.shader=specialized;
            }

        }
    }
}
