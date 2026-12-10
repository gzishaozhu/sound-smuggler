using System;
using System.IO;
using SoundSmuggler;
using UnityEngine;
public static class ArchivePublicBatchValidation {
 static void Check(bool value,string name){if(!value)throw new Exception(name);}
 public static void Validate(){
  ArchivePageBatchValidation.Validate();
  var ledger=ArchiveV20Progression.NewForTest();
  Check(ledger.Purchase("recorder_head","low")==ArchiveV20Progression.PurchaseResult.InsufficientCoins,"Insufficient coins");
  for(int n=0;n<12;n++)ledger.Complete("TEST"+n,null,null,1);
  int coins=ledger.Coins;
  Check(ledger.Purchase("recorder_head","buy1")==ArchiveV20Progression.PurchaseResult.Purchased,"Purchase");
  Check(ledger.Purchase("recorder_head","buy1")==ArchiveV20Progression.PurchaseResult.AlreadyProcessed&&ledger.Coins==coins-200,"Idempotent purchase");
  Check(ledger.Purchase("recorder_head","buy2")==ArchiveV20Progression.PurchaseResult.AlreadyOwned,"Owned rejection");
  Check(ledger.Purchase("medkit","buy1")==ArchiveV20Progression.PurchaseResult.Invalid,"Receipt payload collision");
  for(int n=0;n<3;n++)Check(ledger.Buy("medkit"),"Medical purchase");
  coins=ledger.Coins;Check(!ledger.Buy("medkit")&&ledger.Coins==coins,"Capacity no debit");
  Check(ledger.EquipWeapon("blade")&&ledger.EquipSkill(0,"cloak")&&ledger.TogglePassive("light")&&ledger.SavePreset(),"Full preset save");
  ledger.EquipWeapon("fists");ledger.EquipSkill(0,"echo");ledger.TogglePassive("light");
  Check(ledger.LoadPreset()&&ledger.MeleeWeapon=="blade"&&ledger.ActiveSkill(0)=="cloak"&&ledger.HasPassive("light"),"Full preset restores");
  Check(ledger.Dismantle("recorder_head")&&ledger.PresetError.Length>0&&!ledger.LoadPreset(),"Missing preset refuses partial application");
  ledger.Complete("MOD-LEGACY-02",null,null,3);
  Check(ledger.DisplayStars("MOD-03")==3&&ledger.SongFragments("MOD",0)==0,"Legacy maps but no false songs");
  var evidence=new ArchiveRunEvidence();evidence.RecordCompleted("MOD-LEGACY-02-REC-0");
  Check(!ledger.CompleteRun("not-extracted","TEST",null,null,1,evidence).saved&&!ledger.HasRecordedEvidence("MOD-LEGACY-02-REC-0"),"Temporary recording not collected");
  evidence.extracted=true;Check(ledger.CompleteRun("extracted","TEST",null,null,1,evidence).saved&&ledger.HasRecordedEvidence("MOD-LEGACY-02-REC-0"),"Extracted recording collected");
  var a=ArchiveStemPlayer.Generate(0);var b=ArchiveStemPlayer.Generate(1);var c=ArchiveStemPlayer.Generate(2);
  Check(a.Length==b.Length&&b.Length==c.Length&&a.Length==ArchiveStemPlayer.Rate*12,"Equal stem lengths");
  float peak=0;for(int i=0;i<a.Length;i++)peak=Mathf.Max(peak,Mathf.Abs(a[i]+b[i]+c[i]));Check(peak<.6f,"Ensemble headroom");
  Check(Resources.Load<Texture2D>("ArchiveUI/GuardConceptSheet"),"Approved guard design installed");
  string root=Path.GetFullPath("Library/PublicLedgerChecks/"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  try{
   string path=Path.Combine(root,"ledger.json");var disk=ArchiveV20Progression.OpenIsolatedForTest(path);
   for(int n=0;n<5;n++)Check(disk.Complete("DISK"+n,null,null,1).saved,"Disk seed");
   Check(disk.Buy("quiet_boots")&&disk.SavePreset(),"Disk equipment preset");
   var reload=ArchiveV20Progression.OpenIsolatedForTest(path);Check(reload.HasPreset&&reload.IsEquipped("quiet_boots"),"Reload preset");
   Directory.CreateDirectory(path+".tmp");int balance=reload.Coins;
   Check(reload.Purchase("medkit","blocked")==ArchiveV20Progression.PurchaseResult.SaveFailed&&reload.Coins==balance&&reload.Medkits==0,"Write failure rolls back transaction");
   Check(!reload.Dismantle("quiet_boots")&&reload.HasEquipment("quiet_boots"),"Write failure rolls back dismantle");
  }finally{ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("B11_B15_PUBLIC_RULES_PASS peak="+peak);
 }
 public static void BuildConcepts(){
  foreach(var id in new[]{"Listener","Hound","Fists","Dagger","Blade","Projector"}){
   var importer=UnityEditor.AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V60_"+id+"Concept.png") as UnityEditor.TextureImporter;
   if(importer==null)throw new Exception("Missing concept "+id);importer.maxTextureSize=2048;importer.npotScale=UnityEditor.TextureImporterNPOTScale.None;importer.mipmapEnabled=false;importer.textureCompression=UnityEditor.TextureImporterCompression.Uncompressed;importer.SaveAndReimport();
  }
  Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV60");
 }
  public static void BuildCatalogRepair(){
  foreach(var id in new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo","Calibrator"}){
   var importer=UnityEditor.AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V61_"+id+"Concept.png") as UnityEditor.TextureImporter;
   if(importer==null)throw new Exception("Missing design "+id);importer.maxTextureSize=4096;importer.npotScale=UnityEditor.TextureImporterNPOTScale.None;importer.mipmapEnabled=false;importer.textureCompression=UnityEditor.TextureImporterCompression.Uncompressed;importer.SaveAndReimport();
  }
   Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV61");
  }
  public static void BuildGuardAbilities(){
   UnityEditor.AssetDatabase.Refresh();
   foreach(var id in new[]{"ListenerWatch","ListenerPressure","ListenerCall","HoundTrack","HoundPounce","HoundInvestigate","CalibratorHeal","CalibratorSample","CalibratorCooldown"}){
    var importer=UnityEditor.AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/V62_"+id+"Concept.png") as UnityEditor.TextureImporter;
    if(importer==null)throw new Exception("Missing guard ability art "+id);
    importer.maxTextureSize=2048;importer.npotScale=UnityEditor.TextureImporterNPOTScale.None;importer.mipmapEnabled=false;importer.textureCompression=UnityEditor.TextureImporterCompression.Uncompressed;importer.SaveAndReimport();
   }
   Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV62");
  }
 public static void Build(){
  var importer=UnityEditor.AssetImporter.GetAtPath("Assets/Resources/ArchiveUI/GuardConceptSheet.png") as UnityEditor.TextureImporter;
  if(importer){importer.maxTextureSize=2048;importer.npotScale=UnityEditor.TextureImporterNPOTScale.None;importer.mipmapEnabled=false;importer.textureCompression=UnityEditor.TextureImporterCompression.Uncompressed;importer.SaveAndReimport();}
  Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV59");
 }
}
