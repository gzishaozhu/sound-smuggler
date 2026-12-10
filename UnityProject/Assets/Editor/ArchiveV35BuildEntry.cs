using UnityEditor;
public static class ArchiveV35BuildEntry {
 public static void Build(){
  foreach(var name in new[]{"V35_Recorder","V35_GoalPaper"}){var t=(TextureImporter)AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/"+name+".png");if(t){t.npotScale=TextureImporterNPOTScale.None;t.maxTextureSize=4096;t.textureCompression=TextureImporterCompression.Uncompressed;t.mipmapEnabled=false;t.alphaIsTransparency=true;t.SaveAndReimport();}}
  ArchiveV25Build.BuildTo("ArchiveV35");
 }
}
