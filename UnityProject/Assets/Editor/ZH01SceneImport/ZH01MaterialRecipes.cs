using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MaterialRecipes
    {
        const string Root = "Assets/Art/Environments/ZhouChapter01";
        [Serializable] public class Recipe
        {
            public string name, baseTexture, roughTexture, heightTexture, alphaTexture;
            public float[] color, scale, offset, noiseStretch, noiseLow, noiseHigh, textureLow, textureHigh, emission;
            public float metallic, roughness, coordMode, boxProjection, vertexColor, noiseMode, noiseScale, textureGrayRamp;
            public float dielectricF0=.04f;
            public float coatWeight,coatRoughness=.03f;
            public float boxBlend=.2f,heightDistance=.01f,heightStrength=.5f,heightInvert,heightSRGB,heightUV,heightBox=1,heightBoxBlend=.2f;public float[] heightScale,heightOffset;
            public float brickMode,brickScale,brickWidth,brickHeight,brickMortarSize,brickMortarSmooth;
            public float[] brickColor1,brickColor2,brickMortar;
            public float textureRampMin, textureRampMax, saturation, brightness, cutoff, cull, bumpScale, alphaChannel, emissionStrength;
            public bool requiresExactBake;
        }
        [Serializable] class Recipes { public Recipe[] materials; }
        static Dictionary<string, Recipe> recipes;
        static readonly Dictionary<string, Texture2D> textures = new Dictionary<string, Texture2D>();
        static Color ColorOf(float[] v, Color fallback) { return v != null && v.Length >= 3 ? new Color(v[0], v[1], v[2], v.Length > 3 ? v[3] : 1) : fallback; }
        static Vector4 VectorOf(float[] v, Vector4 fallback) { return v != null && v.Length >= 3 ? new Vector4(v[0], v[1], v[2], 0) : fallback; }
        static Texture2D Texture(string file, int role,bool alphaFromGray=false)
        {
            if (string.IsNullOrEmpty(file)) return null;
            var key = file + "_" + role;
            if (textures.TryGetValue(key, out var result)) return result;
            var path = Root + "/Textures/" + file;
            // Keep raw heights outside native FBX normal-map references. Unity's
            // deferred bump-map checker otherwise changes the shared importer again.
            if(role==2)
            {
                string raw=Root+"/Textures/SourceHeight/"+file;Directory.CreateDirectory(Path.GetDirectoryName(raw));
                if(!File.Exists(raw)){File.Copy(path,raw);AssetDatabase.ImportAsset(raw);}path=raw;
            }
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (!importer) return null;
            var type = TextureImporterType.Default;
            bool srgb = role == 0;
            bool alphaSettings=role==3&&(!importer.mipMapsPreserveCoverage||importer.alphaSource!=(alphaFromGray?TextureImporterAlphaSource.FromGrayScale:TextureImporterAlphaSource.FromInput));
            var platform=importer.GetPlatformTextureSettings("Standalone");var exactFormat=role==2?TextureImporterFormat.RGBAHalf:TextureImporterFormat.RGBA32;bool precisionSettings=!platform.overridden||platform.format!=exactFormat||importer.npotScale!=TextureImporterNPOTScale.None;
            if (importer.textureType != type || importer.sRGBTexture != srgb || importer.convertToNormalmap||alphaSettings||precisionSettings)
            {
                importer.convertToNormalmap = false;
                importer.textureType = type; importer.sRGBTexture = srgb;
                importer.wrapMode = TextureWrapMode.Repeat; importer.anisoLevel = 8; importer.maxTextureSize = 2048;
                importer.filterMode=FilterMode.Trilinear;
                if(role==3){importer.alphaSource=alphaFromGray?TextureImporterAlphaSource.FromGrayScale:TextureImporterAlphaSource.FromInput;importer.mipMapsPreserveCoverage=true;importer.alphaTestReferenceValue=.35f;importer.mipmapEnabled=true;}
                importer.npotScale=TextureImporterNPOTScale.None;importer.textureCompression=TextureImporterCompression.Uncompressed;platform.name="Standalone";platform.overridden=true;platform.maxTextureSize=4096;platform.format=exactFormat;importer.SetPlatformTextureSettings(platform);
                importer.SaveAndReimport();
            }
            result = AssetDatabase.LoadAssetAtPath<Texture2D>(path); textures[key] = result; return result;
        }
        public static bool Apply(Material mat, string sourceName)
        {
            if (recipes == null)
            {
                string path = Root + "/SourceMetadata/unity_material_recipes.json";
                recipes = new Dictionary<string, Recipe>();
                if (File.Exists(path)) foreach (var r in JsonUtility.FromJson<Recipes>(File.ReadAllText(path)).materials) recipes[r.name] = r;
            }
            if (!recipes.TryGetValue(sourceName, out var recipe)) return false;
            var shader = Shader.Find("SoundSmuggler/ZH01/SourceSurface");
            if (!shader) throw new Exception("Missing source-surface shader.");
            mat.shader = shader; mat.enableInstancing = true;
            var baseTex = Texture(recipe.baseTexture, 0); var roughTex = Texture(recipe.roughTexture, 1); var normalTex = Texture(recipe.heightTexture, 2); var alphaTex = Texture(recipe.alphaTexture, 3,recipe.alphaChannel<.5f);
            mat.SetTexture("_MainTex", baseTex); mat.SetTexture("_RoughTex", roughTex); mat.SetTexture("_SourceHeightTex", normalTex); mat.SetTexture("_AlphaTex", alphaTex);
            mat.SetFloat("_HasTexture", baseTex ? 1 : 0); mat.SetFloat("_HasRoughness", roughTex ? 1 : 0); mat.SetFloat("_HasNormal", normalTex ? 1 : 0); mat.SetFloat("_HasAlpha", alphaTex ? 1 : 0); mat.SetFloat("_AlphaChannel", alphaTex?1:recipe.alphaChannel);
            mat.SetColor("_Color", ColorOf(recipe.color, Color.white)); mat.SetFloat("_Metallic", recipe.metallic); mat.SetFloat("_Roughness", recipe.roughness);
            mat.SetFloat("_DielectricF0", recipe.dielectricF0);
            mat.SetFloat("_WaterSurface",sourceName=="canal water"?1:0);
            mat.SetFloat("_TwoSided",recipe.cull==0?1:0);
            mat.SetFloat("_BoxBlend",recipe.boxBlend);mat.SetFloat("_HeightDistance",recipe.heightDistance);mat.SetFloat("_HeightStrength",recipe.heightStrength);mat.SetFloat("_HeightInvert",recipe.heightInvert);mat.SetFloat("_HeightSRGB",recipe.heightSRGB);mat.SetFloat("_HeightUseUV",recipe.heightUV);mat.SetFloat("_HeightBox",recipe.heightBox);mat.SetFloat("_HeightBoxBlend",recipe.heightBoxBlend);mat.SetVector("_HeightScale",VectorOf(recipe.heightScale,Vector4.one));mat.SetVector("_HeightOffset",VectorOf(recipe.heightOffset,Vector4.zero));
            mat.SetFloat("_CoatWeight",recipe.coatWeight);mat.SetFloat("_CoatRoughness",recipe.coatRoughness);
            mat.SetFloat("_BrickMode",recipe.brickMode);mat.SetVector("_BrickSize",new Vector4(recipe.brickWidth,recipe.brickHeight,recipe.brickMortarSize,recipe.brickMortarSmooth));mat.SetFloat("_BrickScale",recipe.brickScale);
            mat.SetColor("_BrickColor1",ColorOf(recipe.brickColor1,Color.gray));mat.SetColor("_BrickColor2",ColorOf(recipe.brickColor2,Color.gray));mat.SetColor("_BrickMortar",ColorOf(recipe.brickMortar,Color.gray));
            mat.SetVector("_MapScale", VectorOf(recipe.scale, Vector4.one)); mat.SetVector("_MapOffset", VectorOf(recipe.offset, Vector4.zero));
            mat.SetFloat("_UseUV", recipe.coordMode); mat.SetFloat("_BoxProjection", recipe.boxProjection); mat.SetFloat("_VertexColor", recipe.vertexColor);
            mat.SetFloat("_GrayRamp", recipe.textureGrayRamp); mat.SetColor("_TextureLow", ColorOf(recipe.textureLow, Color.black)); mat.SetColor("_TextureHigh", ColorOf(recipe.textureHigh, Color.white)); mat.SetVector("_RampMinMax", new Vector4(recipe.textureRampMin, recipe.textureRampMax, 0, 0));
            mat.SetFloat("_NoiseMode", recipe.noiseMode); mat.SetFloat("_NoiseScale", recipe.noiseScale); mat.SetVector("_NoiseStretch", VectorOf(recipe.noiseStretch, Vector4.one));
            mat.SetColor("_NoiseLow", ColorOf(recipe.noiseLow, Color.gray)); mat.SetColor("_NoiseHigh", ColorOf(recipe.noiseHigh, Color.white));
            mat.SetFloat("_Saturation", recipe.saturation); mat.SetFloat("_Brightness", recipe.brightness); mat.SetFloat("_BumpScale", recipe.bumpScale); mat.SetFloat("_Cutoff", recipe.cutoff); mat.SetFloat("_Cull", recipe.cull);
            mat.SetColor("_EmissionColor", ColorOf(recipe.emission, Color.black) * recipe.emissionStrength);
            var serialized=new SerializedObject(mat);var slots=serialized.FindProperty("m_SavedProperties.m_TexEnvs");for(int i=slots.arraySize-1;i>=0;i--)if(slots.GetArrayElementAtIndex(i).FindPropertyRelative("first").stringValue=="_BumpMap")slots.DeleteArrayElementAtIndex(i);serialized.ApplyModifiedPropertiesWithoutUndo();
            ZH01SourceColorPrograms.Apply(mat,sourceName);
            if(mat.HasProperty("_SourcePrototypeAOEnabled"))mat.SetFloat("_SourcePrototypeAOEnabled",(AssetDatabase.GetAssetPath(mat)==Root+"/Materials/GN_ForestNeedlesVisibility.mat"||AssetDatabase.GetAssetPath(mat)==Root+"/Materials/Near_ScannedNeedlesVisibility.mat"||AssetDatabase.GetAssetPath(mat)==Root+"/Materials/Near_HeroNeedlesVisibility.mat")?1:0);
            return true;
        }
    }
}
