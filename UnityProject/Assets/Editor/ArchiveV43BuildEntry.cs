using UnityEditor;
public static class ArchiveV43BuildEntry {
 public static void Build(){
  AssetDatabase.Refresh();
  foreach(var name in new[]{"Bestiary","Armory","Skills"}){
   var t=AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V43_"+name+".png") as TextureImporter;
   t.maxTextureSize=2048;t.npotScale=TextureImporterNPOTScale.None;t.mipmapEnabled=false;t.textureCompression=TextureImporterCompression.Uncompressed;t.SaveAndReimport();
  }
  ArchiveV25Build.BuildTo("ArchiveV43");
 }
}
