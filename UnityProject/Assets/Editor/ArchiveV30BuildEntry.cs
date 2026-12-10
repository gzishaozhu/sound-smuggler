using UnityEditor;
public static class ArchiveV30BuildEntry
{
 public static void BuildArchiveV30()
 {
  foreach(var name in new[]{"Collection","Profile","Loadout"}) {
   var t=(TextureImporter)AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V27_"+name+".png");
   t.npotScale=TextureImporterNPOTScale.None;t.maxTextureSize=2048;t.textureCompression=TextureImporterCompression.Uncompressed;t.mipmapEnabled=false;t.SaveAndReimport();
  }
  ArchiveV25Build.BuildTo("ArchiveV30");
 }
}
