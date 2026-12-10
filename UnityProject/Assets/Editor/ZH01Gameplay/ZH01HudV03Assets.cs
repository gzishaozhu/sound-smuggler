using System;
using UnityEditor;
using UnityEngine;
namespace SoundSmuggler.EditorTools
{
    public static class ZH01HudV03Assets
    {
        public static void Configure()
        {
            foreach(var name in new[]{"chapter","health","tones","mini_frame","seal","pulse","lure","keycap","ink"})
            {
                string path="Assets/Resources/ZH01UI/v03_"+name+".png";
                var importer=AssetImporter.GetAtPath(path) as TextureImporter;if(!importer)throw new Exception("Missing approved HUD sprite: "+path);
                importer.textureType=TextureImporterType.Default;importer.sRGBTexture=true;importer.alphaIsTransparency=true;
                importer.mipmapEnabled=false;importer.wrapMode=TextureWrapMode.Clamp;importer.filterMode=FilterMode.Bilinear;
                importer.npotScale=TextureImporterNPOTScale.None;importer.textureCompression=TextureImporterCompression.Uncompressed;
                importer.SaveAndReimport();
            }
            Debug.Log("ZH01_HUD_V03_NINE_ALPHA_ASSETS_CONFIGURED");
        }
    }
}
