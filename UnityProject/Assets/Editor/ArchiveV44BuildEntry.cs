using UnityEditor;
using UnityEngine;
public static class ArchiveV44BuildEntry {
 public static void Build(){
  AssetDatabase.Refresh();
  foreach(var name in new[]{"Bestiary","Armory","Skills"}){
   var t=AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V44_"+name+"Clean.png") as TextureImporter;
   t.maxTextureSize=2048;t.npotScale=TextureImporterNPOTScale.None;t.mipmapEnabled=false;t.textureCompression=TextureImporterCompression.Uncompressed;t.SaveAndReimport();
  }
  foreach(var name in new[]{"Blade","Dagger","Projector"}){
   var t=AssetImporter.GetAtPath("Assets/Resources/ArchiveWeapons/"+name+".fbx") as ModelImporter;t.importAnimation=false;t.importCameras=false;t.importLights=false;t.globalScale=1;t.SaveAndReimport();
  }
  ArchiveV25Build.BuildTo("ArchiveV44");
 }
}
