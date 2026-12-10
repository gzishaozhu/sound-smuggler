using UnityEditor;
public static class ArchiveV34BuildEntry {
 public static void Build(){
  foreach(var name in new[]{"V34_MapClean","V34_MapOriginal"}){var t=(TextureImporter)AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/"+name+".png");t.npotScale=TextureImporterNPOTScale.None;t.maxTextureSize=2048;t.textureCompression=TextureImporterCompression.Uncompressed;t.mipmapEnabled=false;t.SaveAndReimport();}
  ArchiveV25Build.BuildTo("ArchiveV34");
 }
}
