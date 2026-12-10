using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01AtmosphereAssets
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        [Serializable] class Volume { public string name,file;public float[] source_min,source_max,color;public int[] grid; }
        [Serializable] class Metadata { public Volume[] volumes; }
        static Vector3 Position(float[] p){return new Vector3(p[0],p[2],p[1]);}
        static Bounds Box(float[] lo,float[] hi){var a=Position(lo);var b=Position(hi);return new Bounds((a+b)*.5f,b-a);}
        static Color ColorOf(float[] p){return new Color(p[0],p[1],p[2],1);}
        public static ZH01AtmosphereData Build()
        {
            string source=Root+"/SourceMetadata/Atmosphere";var meta=JsonUtility.FromJson<Metadata>(File.ReadAllText(source+"/density_metadata.json"));var fields=new Texture3D[2];
            for(int i=0;i<2;i++)
            {
                var v=meta.volumes[i];var bytes=File.ReadAllBytes(source+"/"+v.file);int nx,ny,nz;var colors=new Color[v.grid[0]*v.grid[1]*v.grid[2]];
                using(var r=new BinaryReader(new MemoryStream(bytes))){if(new string(r.ReadChars(8))!="ZH01FOG1")throw new Exception("Invalid source density data");nx=r.ReadInt32();ny=r.ReadInt32();nz=r.ReadInt32();if(colors.Length!=nx*ny*nz)throw new Exception("Source density dimensions disagree");for(int j=0;j<colors.Length;j++){float density=r.ReadSingle();if(float.IsNaN(density)||density<0||density>.05f)throw new Exception("Invalid measured fog density");colors[j]=new Color(density,0,0,1);}}
                var texture=new Texture3D(nx,ny,nz,TextureFormat.RGBAHalf,false){name="Actual Blender source fog density "+i,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};texture.SetPixels(colors);texture.Apply(false,true);
                string path=Root+"/Generated/ZH01_SourceFogDensity_"+i+".asset";var existing=AssetDatabase.LoadAssetAtPath<Texture3D>(path);
                if(existing){EditorUtility.CopySerialized(texture,existing);UnityEngine.Object.DestroyImmediate(texture);EditorUtility.SetDirty(existing);texture=existing;}else AssetDatabase.CreateAsset(texture,path);fields[i]=texture;
            }
            string dataPath=Root+"/Generated/ZH01_Atmosphere.asset";var data=AssetDatabase.LoadAssetAtPath<ZH01AtmosphereData>(dataPath);if(!data){data=ScriptableObject.CreateInstance<ZH01AtmosphereData>();AssetDatabase.CreateAsset(data,dataPath);}
            data.riverDensity=fields[0];data.valleyDensity=fields[1];data.riverBounds=Box(meta.volumes[0].source_min,meta.volumes[0].source_max);data.valleyBounds=Box(meta.volumes[1].source_min,meta.volumes[1].source_max);data.riverColor=ColorOf(meta.volumes[0].color);data.valleyColor=ColorOf(meta.volumes[1].color);
            data.backgroundBounds=Box(new[]{-900f,395f,-5f},new[]{900f,1045f,175f});data.backgroundColor=new Color(.45f,.6f,.75f,1);data.backgroundDensity=.00045f;EditorUtility.SetDirty(data);Debug.Log("ZH01_SOURCE_FOG_ASSETS_READY actual source density lattices 128x128x32 x2");return data;
        }
    }
}
