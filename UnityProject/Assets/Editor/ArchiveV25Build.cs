using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class ArchiveV25Build {
 [Serializable]class MatInfo{public string name;public float r,g,b,roughness,metallic;public bool baked;}
 [Serializable]class MatList{public MatInfo[] items;}
 public static void Build(){BuildTo("ArchiveV25");}
 public static void BuildTo(string version){
  AssetDatabase.Refresh();string root="Assets/Resources/LiyuanPlayable/";Directory.CreateDirectory("Assets/Art/LiyuanV20Materials");
  var importer=AssetImporter.GetAtPath(root+"Liyuan.fbx") as ModelImporter;
  if(!importer)throw new Exception("Liyuan model missing");
  importer.globalScale=1;importer.isReadable=true;importer.importAnimation=false;importer.importCameras=false;importer.importLights=false;
  var list=JsonUtility.FromJson<MatList>(File.ReadAllText(root+"Materials.json"));
  foreach(var a in list.items){
   string asset="Assets/Art/LiyuanV20Materials/"+a.name+".mat";var m=AssetDatabase.LoadAssetAtPath<Material>(asset);
   if(!m){m=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(m,asset);}
   if(a.name.StartsWith("Roof")||a.name.Contains("Leaf")||a.name=="FernGreen"||a.name=="Moss")m.shader=Shader.Find("SoundSmuggler/LiyuanTwoSided");
   m.color=new Color(a.r,a.g,a.b);m.SetFloat("_Metallic",a.metallic);m.SetFloat("_Glossiness",1-a.roughness);
   if(a.baked){m.color=Color.white;m.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(root+"Textures/"+a.name+"_BaseColor.png");string normal=root+"Textures/"+a.name+"_Normal.png";var ti=AssetImporter.GetAtPath(normal) as TextureImporter;if(ti){ti.textureType=TextureImporterType.NormalMap;ti.SaveAndReimport();m.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(normal));m.EnableKeyword("_NORMALMAP");m.SetFloat("_BumpScale",.45f);}}
   if(a.name=="Lamp"){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",new Color(.7f,.36f,.1f));}
   importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material),a.name),m);EditorUtility.SetDirty(m);
  }
  AssetDatabase.SaveAssets();importer.SaveAndReimport();
  foreach(string name in new[]{"Player","Listener","Hound","Calibrator"}){
   var actor=AssetImporter.GetAtPath("Assets/Resources/ArchiveActors/"+name+".fbx") as ModelImporter;
   if(!actor)throw new Exception("Blender actor missing: "+name);
   actor.importAnimation=true;actor.animationType=ModelImporterAnimationType.Legacy;actor.animationWrapMode=WrapMode.Loop;actor.SaveAndReimport();
  }
  var map=AssetImporter.GetAtPath(root+"Map.png") as TextureImporter;if(map){map.maxTextureSize=2048;map.mipmapEnabled=false;map.SaveAndReimport();}
  string output="Builds/"+version;Directory.CreateDirectory(output);
  var result=BuildPipeline.BuildPlayer(new[]{"Assets/Scenes/ArchiveMenu.unity","Assets/Scenes/ArchiveTutorial.unity","Assets/Scenes/SilentTenement.unity","Assets/Scenes/BroadcastSpine.unity","Assets/Scenes/UnheardMuseum.unity"},output+"/SoundSmuggler.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
  Debug.Log(version.ToUpperInvariant()+"_BUILD "+result.summary.result);if(result.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new Exception("Build failed");
 }
}
