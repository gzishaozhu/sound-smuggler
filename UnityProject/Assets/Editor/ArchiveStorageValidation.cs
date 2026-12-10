using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveStorageValidation {
 public static void Run(){
  var lines=new List<string>();Action<bool,string> check=(ok,msg)=>{lines.Add((ok?"PASS ":"FAIL ")+msg);if(!ok)throw new Exception(msg);};
  string root=Path.GetFullPath("Library/ArchiveStorageValidation/"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  try{
   string error;check(ArchiveProfiles.Create("存档甲",0,out error),"create A");string a=ArchiveProfiles.ActiveId;
   string old=Path.Combine(root,"sound_smuggler_v45_"+a+".json");var seed=new ArchiveV20Progression.Data{coins=321,xp=120};File.WriteAllText(old,JsonUtility.ToJson(seed));File.Copy(old,old+".bak");string original=File.ReadAllText(old);
   string path=ArchiveProfiles.LedgerPath;check(path.Contains(Path.Combine("Profiles",a)),"profile directory path");check(File.ReadAllText(path)==original&&File.ReadAllText(old)==original,"copy migration preserves source");check(File.Exists(path+".bak"),"migration has backup");
   var ledger=ArchiveV20Progression.OpenIsolatedForTest(path);check(ledger.Coins==321,"migrated balance");
   check(ArchiveProfiles.Rename(a,"已改名称",2,out error),"rename succeeds");check(ArchiveProfiles.ActiveId==a&&ArchiveProfiles.LedgerPath==path,"rename preserves identity and ledger");
   check(ArchiveProfiles.Create("存档乙",1,out error),"create B");string bPath=ArchiveProfiles.LedgerPath;var b=ArchiveV20Progression.OpenIsolatedForTest(bPath);check(b.Coins==0,"B does not inherit A coins");check(b.Complete("TEST",null,null,1).saved&&b.Coins==100,"B earns independently");check(ArchiveV20Progression.OpenIsolatedForTest(path).Coins==321,"A untouched by B reward");
   ArchiveProfiles.Select(a);string index=Path.Combine(root,"archive_profiles_v45.json");string backup=File.ReadAllText(index+".bak");File.WriteAllText(index,"damaged");ArchiveProfiles.ConfigureForTests(root);check(ArchiveProfiles.Healthy,"index backup recovery");check(ArchiveProfiles.Select(a),"save after recovery");check(File.ReadAllText(index+".bak")==backup,"good index backup preserved");check(Directory.GetFiles(root,"*.damaged-*").Length==1,"bad primary quarantined");
   string ledgerBackup=File.ReadAllText(path+".bak");File.WriteAllText(path,"bad ledger");ledger=ArchiveV20Progression.OpenIsolatedForTest(path);check(ledger.Healthy&&ledger.Coins==321,"ledger backup recovery");check(ledger.Complete("RECOVERY",null,null,1).saved,"save recovered ledger");check(File.ReadAllText(path+".bak")==ledgerBackup,"good ledger backup retained");
   File.WriteAllText(index,"broken-primary");File.WriteAllText(index+".bak","broken-backup");ArchiveProfiles.ConfigureForTests(root);check(!ArchiveProfiles.Healthy,"double corruption detected");check(!ArchiveProfiles.Create("不能覆盖",0,out error),"double corruption blocks creation");check(File.ReadAllText(index)=="broken-primary"&&File.ReadAllText(index+".bak")=="broken-backup","both corrupt files untouched");
   lines.Add("RESULT=PASS");
  }finally{File.WriteAllLines(Path.Combine(root,"Report.txt"),lines);ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("A03_STORAGE_PASS "+root);
 }
}
