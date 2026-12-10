using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
namespace SoundSmuggler {
 // Three local identities; the original "local" ledger and PlayerPrefs keys are never renamed.
 public static class ArchiveProfiles {
  [Serializable] public sealed class Entry { public string id,name; public int emblem; }
  [Serializable] sealed class Index { public int version=1;public string active="local";public List<Entry> entries=new List<Entry>();public List<Entry> removed=new List<Entry>(); }
  static Index data; static string testRoot; static bool healthy=true,recovered;
  public static string StorageRoot=>testRoot??Application.persistentDataPath;
  public static bool IsTest=>testRoot!=null;
  static string PathName=>Path.Combine(StorageRoot,"archive_profiles_v45.json");
  public static void ConfigureForTests(string path){testRoot=path;data=null;healthy=true;recovered=false;}
  static bool ValidId(string id){Guid parsed;return id=="local"||(!string.IsNullOrEmpty(id)&&id.Length==32&&Guid.TryParseExact(id,"N",out parsed));}
  static bool ValidIndex(Index d){
   if(d==null||d.version!=1||d.entries==null||d.entries.Count>3)return false;
   var ids=new HashSet<string>();
   foreach(var e in d.entries)if(e==null||!ValidId(e.id)||!ids.Add(e.id)||!ValidateName(e.name,out var error)||e.emblem<0||e.emblem>2)return false;
   return d.entries.Count==0?d.active=="local":ids.Contains(d.active);
  }
 public static void Ensure(){
   if(data!=null)return;
   foreach(var path in new[]{PathName,PathName+".bak"})if(File.Exists(path)){
    try {var d=JsonUtility.FromJson<Index>(File.ReadAllText(path));if(ValidIndex(d)){data=d;recovered=path.EndsWith(".bak",StringComparison.Ordinal);return;}}catch(Exception){}
   }
   if(File.Exists(PathName)||File.Exists(PathName+".bak"))healthy=false;
   data=new Index();
   if(!IsTest){
    var old=PlayerPrefs.GetString("archive_v7_profile","");
    if(old.Length>0||File.Exists(Path.Combine(StorageRoot,"sound_smuggler_v20_progress.json")))
     data.entries.Add(new Entry{id="local",name=old.Length>0?old:"原有档案",emblem=PlayerPrefs.GetInt("archive_v45_emblem",0)});
   }
  }
  public static bool Healthy {get{Ensure();return healthy;}}
  public static string ActiveId {get{Ensure();return data.active;}}
  public static string KeyScope=>ActiveId=="local"?"local":"local_"+ActiveId;
  public static Entry[] Entries {get{Ensure();return data.entries.ToArray();}}
  public static Entry Current {get{Ensure();return data.entries.Find(x=>x.id==data.active);}}
  public static string LedgerPath {
   get {
    Ensure();if(!healthy)throw new InvalidOperationException("档案索引及备份损坏，已禁止写入。");
    string id=ActiveId;if(!ValidId(id))throw new InvalidOperationException("Invalid profile id");
    string target=Path.Combine(StorageRoot,"Profiles",id,"progress.json");
    string old=Path.Combine(StorageRoot,id=="local"?"sound_smuggler_v20_progress.json":"sound_smuggler_v45_"+id+".json");
    if(!File.Exists(target)&&!File.Exists(target+".bak")&&(File.Exists(old)||File.Exists(old+".bak"))){
     Directory.CreateDirectory(Path.GetDirectoryName(target));
     // Preserve both original files. Stage copies before publishing the primary.
     if(File.Exists(old))File.Copy(old,target+".migration",true);
     if(File.Exists(old+".bak"))File.Copy(old+".bak",target+".bak",false);
     else if(File.Exists(old))File.Copy(old,target+".bak",false);
     if(File.Exists(target+".migration"))File.Move(target+".migration",target);
    }
    return target;
   }
  }
  public static bool Rename(string id,string name,int emblem,out string error){
   Ensure();if(!ValidateName(name,out error))return false;
   if(!healthy){error="档案损坏，拒绝覆盖";return false;}
   var entry=data.entries.Find(x=>x.id==id);if(entry==null){error="档案不存在";return false;}
   if(data.entries.Exists(x=>x.id!=id&&x.name==name.Trim())){error="该名称已存在";return false;}
   string old=entry.name;int oldEmblem=entry.emblem;entry.name=name.Trim();entry.emblem=Mathf.Clamp(emblem,0,2);
   if(Save()){error="";return true;}entry.name=old;entry.emblem=oldEmblem;error="写入失败，原资料保留";return false;
  }
  public static bool ValidateName(string value,out string error){
   value=(value??"").Trim();int count=new StringInfo(value).LengthInTextElements;
   if(count<1||count>12){error="请输入1—12个字符的档案名称。";return false;}
   foreach(char c in value)if(char.IsControl(c)){error="名称不能包含换行或控制字符。";return false;}
   error="";return true;
  }
  public static bool Create(string name,int emblem,out string error){
   Ensure();if(!ValidateName(name,out error))return false;
   if(!healthy){error="档案索引损坏；原文件已保留，请先恢复备份。";return false;}
   if(data.entries.Count>=3){error="已有3份档案，请选择已有档案。";return false;}
   if(data.entries.Exists(x=>x.name==name.Trim())){error="该名称已存在，请换一个名称或进入已有档案。";return false;}
   var old=JsonUtility.ToJson(data);
   var e=new Entry{id=Guid.NewGuid().ToString("N"),name=name.Trim(),emblem=Mathf.Clamp(emblem,0,2)};
   data.entries.Add(e);data.active=e.id;
   if(Save()){error="";return true;}data=JsonUtility.FromJson<Index>(old);error="无法写入档案。没有覆盖原有进度，请检查磁盘后重试。";return false;
  }
  public static bool Select(string id){
   Ensure();if(!healthy||!data.entries.Exists(x=>x.id==id))return false;
   string old=data.active;data.active=id;if(Save())return true;data.active=old;return false;
  }
  // Delete from the selectable roster but retain metadata and original files for manual recovery.
  public static bool Delete(string id,out string error){
   Ensure();
   if(!healthy){error="档案索引损坏，未做任何更改。";return false;}
   var entry=data.entries.Find(x=>x.id==id);
   if(entry==null){error="没有找到所选档案。";return false;}
   string previous=JsonUtility.ToJson(data);
   if(data.removed==null)data.removed=new List<Entry>();
   data.removed.Add(entry);data.entries.Remove(entry);
   if(data.active==id)data.active=data.entries.Count==0?"local":data.entries[0].id;
   if(Save()){error="";return true;}
   data=JsonUtility.FromJson<Index>(previous);error="无法保存删除操作，档案和进度均未改变。";return false;
  }
  static bool Save(){
   try{if(!healthy)return false;ArchiveSafeFile.Write(PathName,JsonUtility.ToJson(data,true),recovered);recovered=false;return true;}
   catch(Exception e){Debug.LogWarning("Profile save failed: "+e.Message);return false;}
  }
 }
}
