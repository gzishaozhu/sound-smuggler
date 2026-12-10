using UnityEditor;
using UnityEngine;
using System.IO;
public static class ArchiveV19Build { public static void Build(){
 AssetDatabase.Refresh();
 var model=AssetImporter.GetAtPath("Assets/Resources/LiyuanLab/Liyuan.fbx") as ModelImporter;
 if(model){model.globalScale=1;model.isReadable=true;model.importAnimation=false;
 foreach(string name in new[]{"Plaster","Timber","Roof","Stone"}){
  string root="Assets/Art/LiyuanMaterials/";
  var normalImporter=AssetImporter.GetAtPath(root+name+"_Normal.png") as TextureImporter;
  if(normalImporter){normalImporter.textureType=TextureImporterType.NormalMap;normalImporter.SaveAndReimport();}
  string path=root+name+".mat";var mat=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!mat){mat=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(mat,path);}
  mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(root+name+"_BaseColor.png");mat.SetTexture("_BumpMap",AssetDatabase.LoadAssetAtPath<Texture2D>(root+name+"_Normal.png"));mat.EnableKeyword("_NORMALMAP");mat.SetFloat("_Glossiness",.18f);mat.SetFloat("_BumpScale",.5f);
  model.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material),name),mat);EditorUtility.SetDirty(mat);
 }
 AssetDatabase.SaveAssets();model.SaveAndReimport();}
 ArchiveBuild.BuildV19();
} }
