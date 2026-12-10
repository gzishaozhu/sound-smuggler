using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;
// Runtime-only batches need not forcibly reimport every unchanged FBX and material.
public static class ArchiveIncrementalBuild {
 public static void Build(string version){
  AssetDatabase.Refresh();
  foreach(var path in new[]{"Assets/Resources/LiyuanPlayable/Liyuan.fbx","Assets/Resources/ArchiveActors/Player.fbx","Assets/Resources/ArchiveActors/Listener.fbx","Assets/Resources/ArchiveActors/Hound.fbx","Assets/Resources/ArchiveActors/Calibrator.fbx"})
   if(!AssetDatabase.LoadAssetAtPath<GameObject>(path))throw new Exception("Required model unavailable: "+path);
  string output="Builds/"+version;Directory.CreateDirectory(output);
  var report=BuildPipeline.BuildPlayer(new[]{"Assets/Scenes/ArchiveMenu.unity","Assets/Scenes/ArchiveTutorial.unity","Assets/Scenes/SilentTenement.unity","Assets/Scenes/BroadcastSpine.unity","Assets/Scenes/BroadcastSpineFinale.unity","Assets/Scenes/UnheardMuseum.unity"},output+"/SoundSmuggler.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
  Debug.Log(version.ToUpperInvariant()+"_BUILD "+report.summary.result);
  if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Incremental build failed");
 }
}
