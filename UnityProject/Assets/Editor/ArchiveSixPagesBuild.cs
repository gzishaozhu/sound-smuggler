using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class ArchiveSixPagesBuild {
 public static void Build(){
  var scenes=EditorBuildSettings.scenes.Where(s=>s.enabled).Select(s=>s.path).ToList();
  const string finale="Assets/Scenes/BroadcastSpineFinale.unity";
  if(File.Exists(finale)&&!scenes.Contains(finale))scenes.Add(finale);
  string output=Environment.GetEnvironmentVariable("SOUND_SMUGGLER_BUILD_OUTPUT");
  if(string.IsNullOrWhiteSpace(output))output="Builds/ArchiveSixPagesQuality/SoundSmuggler.exe";
  Directory.CreateDirectory(Path.GetDirectoryName(output));
  var result=BuildPipeline.BuildPlayer(scenes.ToArray(),output,BuildTarget.StandaloneWindows64,BuildOptions.StrictMode);
  if(result.summary.result!=BuildResult.Succeeded)throw new Exception("Six pages build: "+result.summary.result);
  Debug.Log("SIX_PAGES_BUILD_PASS "+output);
 }
}

public sealed class ArchiveSixPagesTextureImport:AssetPostprocessor {
 void OnPreprocessTexture(){
  if(!assetPath.StartsWith("Assets/Resources/ArchiveSixPages/",StringComparison.Ordinal))return;
  var t=(TextureImporter)assetImporter;
  t.npotScale=TextureImporterNPOTScale.None;t.mipmapEnabled=false;t.maxTextureSize=assetPath.Contains("/cards/")?512:2048;
  t.textureCompression=TextureImporterCompression.CompressedHQ;t.wrapMode=TextureWrapMode.Clamp;
 }
}
