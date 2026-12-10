using System;
using System.IO;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01LinkedLightAssets
    {
        const string Root="Assets/Art/Environments/ZhouChapter01";
        static Texture2D Table(string file,string name)
        {
            using(var r=new BinaryReader(File.OpenRead(Root+"/SourceMetadata/ExactLighting/"+file)))
            {
                var header=new string(r.ReadChars(8));if(header!="ZH01LTC1"&&header!="ZH01FGD1"&&header!="ZH01DFG1")throw new Exception("Bad lighting table");int n=r.ReadInt32();var pixels=new Color[n*n];for(int i=0;i<pixels.Length;i++)pixels[i]=new Color(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                string path=Root+"/Generated/"+name+".asset";var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(path);if(!texture){texture=new Texture2D(n,n,TextureFormat.RGBAFloat,false,true);AssetDatabase.CreateAsset(texture,path);}texture.SetPixels(pixels);texture.filterMode=FilterMode.Bilinear;texture.wrapMode=TextureWrapMode.Clamp;texture.Apply(false,false);EditorUtility.SetDirty(texture);return texture;
            }
        }
        public static Texture2D PrepareDielectricIntegral()=>Table("Blender_principled_dielectric_integral_64.bytes","ZH01_BlenderDielectricIntegral");
        public static ZH01LinkedLightData Create()
        {
            string path=Root+"/Generated/ZH01_ExactLinkedLights.asset";var data=AssetDatabase.LoadAssetAtPath<ZH01LinkedLightData>(path);if(!data){data=ScriptableObject.CreateInstance<ZH01LinkedLightData>();AssetDatabase.CreateAsset(data,path);}
            data.membershipMasks=ZH01ExactLightLinks.MembershipMasks();data.groupCount=ZH01ExactLightLinks.GroupCount;data.areaPositionRadius=new Vector4[33];data.areaForward=new Vector4[33];data.areaRightSize=new Vector4[33];data.areaUpSize=new Vector4[33];data.ltcMatrix=Table("Unity_GGX_LTC_64.bytes","ZH01_GgxLtcMatrix");data.ggxIntegral=Table("GGX_correlated_integral_64.bytes","ZH01_GgxIntegral");data.blenderDielectricIntegral=Table("Blender_principled_dielectric_integral_64.bytes","ZH01_BlenderDielectricIntegral");EditorUtility.SetDirty(data);return data;
        }
        public static Texture2D Cookie(int index)
        {
            Directory.CreateDirectory(Root+"/Generated/LightCookies");string path=Root+"/Generated/LightCookies/source_"+index+".asset";var t=AssetDatabase.LoadAssetAtPath<Texture2D>(path);if(!t){t=new Texture2D(1,1,TextureFormat.RGBA32,false,true);AssetDatabase.CreateAsset(t,path);}t.SetPixels32(new[]{new Color32((byte)index,0,0,255)});t.wrapMode=TextureWrapMode.Clamp;t.filterMode=FilterMode.Point;t.Apply();EditorUtility.SetDirty(t);return t;
        }
    }
}
