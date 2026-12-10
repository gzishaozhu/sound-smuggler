using System;
using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler {
 public static class ArchiveContentCatalog {
  [Serializable] public class World {public string id,name;}
  [Serializable] public class Scene {public string id,resource;}
  [Serializable] public class Chapter {public string id,worldId,sceneId,status,ruleset,mainSourceId;public int number;}
  [Serializable] public class Song {public string id,worldId,status;}
  [Serializable] public class Source {public string id,chapterId,songId,fragmentId,status;}
  [Serializable] public class Catalog {public int schemaVersion;public World[] worlds;public Scene[] scenes;public Chapter[] chapters;public Song[] songs;public Source[] sources;}
  static Catalog data;
  public static Catalog Load(){if(data==null){var asset=Resources.Load<TextAsset>("ArchiveContent/catalog_v47");if(!asset)throw new InvalidOperationException("Content catalog missing");data=JsonUtility.FromJson<Catalog>(asset.text);var errors=Validate(data);if(errors.Count>0){data=null;throw new InvalidOperationException(string.Join("; ",errors));}}return data;}
  public static Chapter ForScene(string resource){var c=Load();var s=Array.Find(c.scenes,x=>x.resource==resource);return s==null?null:Array.Find(c.chapters,x=>x.sceneId==s.id);}
  // Legacy records are evidence of prototype play, never permission to grant a song.
  public static string LegacyChapterId(int number){return number==1?"MOD-01":number==2?"MOD-03":number==3?"MOD-06":null;}
  public static string AdaptLegacyRecord(string record){return record=="MOD-LEGACY-01"?"MOD-01":record=="MOD-LEGACY-02"?"MOD-03":record=="MOD-LEGACY-03"?"MOD-06":null;}
  public static List<string> Validate(Catalog c){
   var errors=new List<string>();if(c==null||c.schemaVersion!=1||c.worlds==null||c.scenes==null||c.chapters==null||c.songs==null||c.sources==null){errors.Add("Invalid catalog schema");return errors;}
   var all=new HashSet<string>();Action<string> add=id=>{if(string.IsNullOrEmpty(id)||!all.Add(id))errors.Add("Duplicate/empty ID: "+id);};
   foreach(var w in c.worlds)add(w.id);foreach(var s in c.scenes)add(s.id);foreach(var s in c.songs)add(s.id);foreach(var ch in c.chapters)add(ch.id);foreach(var s in c.sources){add(s.id);add(s.fragmentId);}
   foreach(var w in c.worlds){if(Array.FindAll(c.chapters,x=>x.worldId==w.id).Length!=9)errors.Add("World requires nine chapters: "+w.id);if(Array.FindAll(c.songs,x=>x.worldId==w.id).Length!=3)errors.Add("World requires three songs: "+w.id);}
   var slots=new HashSet<string>();var usedScenes=new HashSet<string>();
   foreach(var ch in c.chapters){
    if(!Array.Exists(c.worlds,x=>x.id==ch.worldId)||ch.number<1||ch.number>9||!slots.Add(ch.worldId+":"+ch.number))errors.Add("Invalid chapter identity: "+ch.id);
    if(ch.status!="planned"&&ch.status!="prototype")errors.Add("Unknown chapter status: "+ch.id);
    if(ch.ruleset!="standard"&&ch.ruleset!="legacy"&&ch.ruleset!="benchmark")errors.Add("Unknown ruleset: "+ch.id);
    if(ch.status=="prototype"&&(!Array.Exists(c.scenes,x=>x.id==ch.sceneId)||!usedScenes.Add(ch.sceneId)))errors.Add("Invalid prototype scene: "+ch.id);
    if(!Array.Exists(c.sources,x=>x.id==ch.mainSourceId&&x.chapterId==ch.id))errors.Add("Missing main source: "+ch.id);
   }
   foreach(var s in c.sources){var ch=Array.Find(c.chapters,x=>x.id==s.chapterId);var song=Array.Find(c.songs,x=>x.id==s.songId);if(ch==null||song==null||ch.worldId!=song.worldId)errors.Add("Invalid source reference: "+s.id);}
   foreach(var song in c.songs){if(!Array.Exists(c.worlds,x=>x.id==song.worldId)||Array.FindAll(c.sources,x=>x.songId==song.id).Length!=3)errors.Add("Invalid song membership: "+song.id);}
   return errors;
  }
 }
}
