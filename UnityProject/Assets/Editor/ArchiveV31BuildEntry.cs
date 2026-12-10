using UnityEditor;
public static class ArchiveV31BuildEntry {
 public static void Build(){
  foreach(var name in new[]{"V31_Settings","V31_SettingsClean"}){var t=(TextureImporter)AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/"+name+".png");t.npotScale=TextureImporterNPOTScale.None;t.maxTextureSize=2048;t.textureCompression=TextureImporterCompression.Uncompressed;t.mipmapEnabled=false;t.SaveAndReimport();}
  ArchiveV25Build.BuildTo("ArchiveV31");
  var path=System.IO.Path.GetFullPath("Temp/settings-"+System.DateTime.UtcNow.Ticks+".json");
  System.Func<SoundSmuggler.ArchiveV20Progression> read=()=> (SoundSmuggler.ArchiveV20Progression)System.Activator.CreateInstance(typeof(SoundSmuggler.ArchiveV20Progression),System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic,null,new object[]{path,false},null);
  var ledger=read();var options=ledger.CopyOptions();options.masterVolume=.65f;options.uiVolume=.36f;options.invertY=true;options.mouseSensitivity=1.6f;
  if(!ledger.SetOptions(options))throw new System.Exception("Settings save failed");var loaded=read().Options;
  if(!loaded.invertY||UnityEngine.Mathf.Abs(loaded.uiVolume-.36f)>.001f||UnityEngine.Mathf.Abs(loaded.masterVolume-.65f)>.001f||UnityEngine.Mathf.Abs(loaded.mouseSensitivity-1.6f)>.001f)throw new System.Exception("Settings reload failed");
  System.IO.Directory.CreateDirectory("Builds/ArchiveV31/SettingsValidation");System.IO.File.WriteAllText("Builds/ArchiveV31/SettingsValidation/persistence.txt","PASS isolated file save/reload: volume, UI volume, invert Y, sensitivity.\nNo player save modified.");
 }
}
