using System;
using System.IO;
using UnityEngine;
namespace SoundSmuggler {
 [Serializable] public sealed class ArchiveRunSnapshot {
  public ArchiveRunEvidence evidence;
  public int schemaVersion=1;public string profileId,runId,chapterId,sceneId,phase;public int completedMask,sampleMask,selectedBand,selectedRhythm,selectedIntensity;public bool guest;public long savedUtcTicks;
  public bool Valid(){return schemaVersion==1&&!string.IsNullOrEmpty(profileId)&&!string.IsNullOrEmpty(runId)&&!string.IsNullOrEmpty(sceneId)&&completedMask>=0&&completedMask<8&&sampleMask>=0&&sampleMask<8&&selectedBand>=1&&selectedBand<=3&&selectedRhythm>=0&&selectedRhythm<=2&&selectedIntensity>=1&&selectedIntensity<=3;}
 }
 public static class ArchiveRunSnapshots {
  static string Root=>Path.Combine(ArchiveProfiles.StorageRoot,"Profiles");
  public static string PathFor(string id,string runId){if(string.IsNullOrEmpty(id)||string.IsNullOrEmpty(runId))return null;return Path.Combine(Root,id,"Runs",runId+".json");}
  public static bool Save(ArchiveRunSnapshot snap,out string error){error="";if(snap==null||!snap.Valid()){error="快照内容无效";return false;}try{var path=PathFor(snap.profileId,snap.runId);ArchiveSafeFile.Write(path,JsonUtility.ToJson(snap,true));return true;}catch(Exception e){error=e.Message;return false;}}
  public static ArchiveRunSnapshot Load(string id,string runId,out string error){error="";try{var path=PathFor(id,runId);if(!File.Exists(path)&&!File.Exists(path+".bak")){error="快照不存在";return null;}foreach(var candidate in new[]{path,path+".bak"})if(File.Exists(candidate)){try{var s=JsonUtility.FromJson<ArchiveRunSnapshot>(File.ReadAllText(candidate));if(s!=null&&s.Valid()&&s.profileId==id&&s.runId==runId)return s;}catch(Exception){continue;}}error="快照损坏";return null;}catch(Exception e){error=e.Message;return null;}}
  public static bool Delete(string id,string runId){var path=PathFor(id,runId);if(path==null)return false;try{if(File.Exists(path))File.Delete(path);if(File.Exists(path+".bak"))File.Delete(path+".bak");return true;}catch{return false;}}
 }
}
