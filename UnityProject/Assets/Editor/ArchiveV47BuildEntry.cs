using System;
using UnityEngine;
using UnityEditor;
using SoundSmuggler;
public static class ArchiveV47BuildEntry {
 public static void Build(){
  var c=ArchiveContentCatalog.Load();
  foreach(var s in c.scenes)if(!AssetDatabase.LoadAssetAtPath<SceneAsset>("Assets/Scenes/"+s.resource+".unity"))throw new Exception("Missing scene "+s.resource);
  foreach(var scene in new[]{"SilentTenement","BroadcastSpine","UnheardMuseum"})if(ArchiveContentCatalog.ForScene(scene)==null)throw new Exception("Unmapped scene");
  var invalid=JsonUtility.FromJson<ArchiveContentCatalog.Catalog>(JsonUtility.ToJson(c));invalid.chapters[1].id=invalid.chapters[0].id;if(ArchiveContentCatalog.Validate(invalid).Count==0)throw new Exception("Duplicate validator failed");
  invalid=JsonUtility.FromJson<ArchiveContentCatalog.Catalog>(JsonUtility.ToJson(c));invalid.sources[0].songId="missing";if(ArchiveContentCatalog.Validate(invalid).Count==0)throw new Exception("Reference validator failed");
  if(ArchiveContentCatalog.ForScene("BroadcastSpine").id!="MOD-03"||ArchiveContentCatalog.ForScene("BroadcastSpine").ruleset!="benchmark")throw new Exception("Benchmark mapping failed");
  Debug.Log("A02_CATALOG_PASS worlds="+c.worlds.Length+" chapters="+c.chapters.Length+" songs="+c.songs.Length+" sources="+c.sources.Length+" duplicate_and_missing_reference_rejected");
  ArchiveV45BuildEntry.BuildVersion("ArchiveV47");
 }
}
