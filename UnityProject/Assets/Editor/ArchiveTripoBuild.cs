using System;
using System.IO;
using UnityEngine;
using UnityEditor;
public static class ArchiveTripoBuild
{
 public static void Prepare()
 {
  const string path="Assets/Art/Tripo/PlayerV15.fbx";
  var importer=AssetImporter.GetAtPath(path) as ModelImporter;if(!importer)return;
  importer.importAnimation=true;importer.animationType=ModelImporterAnimationType.Legacy;importer.animationWrapMode=WrapMode.Loop;
  importer.importTangents=ModelImporterTangents.CalculateMikk;importer.isReadable=true;importer.SaveAndReimport();
  foreach(string name in new[]{"BaseColor","Normal","ORM"}){
   var ti=AssetImporter.GetAtPath("Assets/Art/Tripo/PlayerTextures/"+name+".png") as TextureImporter;if(!ti)throw new Exception("Missing Tripo texture "+name);
   ti.textureType=name=="Normal"?TextureImporterType.NormalMap:TextureImporterType.Default;ti.sRGBTexture=name=="BaseColor";ti.maxTextureSize=2048;ti.mipmapEnabled=true;ti.anisoLevel=4;ti.textureCompression=TextureImporterCompression.CompressedHQ;ti.SaveAndReimport();
  }
  const string dir="Assets/Resources/ArchiveActors";Directory.CreateDirectory(dir);AssetDatabase.Refresh();
  const string mp=dir+"/PlayerV15_PBR.mat";var material=AssetDatabase.LoadAssetAtPath<Material>(mp);
  if(!material){material=new Material(Resources.Load<Shader>("ArchiveCharacterPBR"));AssetDatabase.CreateAsset(material,mp);}
  material.SetTexture("_MainTex",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Tripo/PlayerTextures/BaseColor.png"));
  material.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Tripo/PlayerTextures/Normal.png"));
  material.SetTexture("_ORM",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Tripo/PlayerTextures/ORM.png"));EditorUtility.SetDirty(material);
  var model=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path));
  try{
   foreach(var renderer in model.GetComponentsInChildren<Renderer>()){var mats=renderer.sharedMaterials;for(int i=0;i<mats.Length;i++)mats[i]=material;renderer.sharedMaterials=mats;}
   var animation=model.GetComponentInChildren<Animation>();if(!animation)throw new Exception("Tripo model missing Legacy animation");
   foreach(string action in new[]{"Idle","Walk","Jump","Interact","Pulse","Hurt","Cloak"}){bool found=false;foreach(AnimationState clip in animation)if(clip.name.Contains(action))found=true;if(!found)throw new Exception("Tripo clip missing: "+action);}
   PrefabUtility.SaveAsPrefabAsset(model,dir+"/TripoPlayer.prefab");AssetDatabase.SaveAssets();Debug.Log("TRIPO_PLAYER_PREPARED PBR + 7 clips");
  }finally{UnityEngine.Object.DestroyImmediate(model);}
 }
}
