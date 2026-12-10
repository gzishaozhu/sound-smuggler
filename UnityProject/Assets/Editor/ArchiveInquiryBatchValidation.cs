using System;
using SoundSmuggler;
using UnityEngine;
public static class ArchiveInquiryBatchValidation {
 static void Check(bool ok,string s){if(!ok)throw new Exception(s);}
 public static void Validate(){
  ArchivePublicBatchValidation.Validate();
  Check(!BroadcastInquiryRules.CanOpen(0,7),"Samples alone do not unlock");
  Check(BroadcastInquiryRules.CanOpen(1,0),"Handover route independent");
  Check(!BroadcastInquiryRules.CanOpen(8,0)&&BroadcastInquiryRules.CanOpen(8,2),"Maintenance plus east audition route");
  var e=new ArchiveRunEvidence{clueMask=9,cabinetOpened=true,environmentRecorded=true};e.RecordCompleted(BroadcastInquiryRules.OptionalId);
  var copy=new ArchiveRunEvidence();copy.RestoreFrom(JsonUtility.FromJson<ArchiveRunEvidence>(JsonUtility.ToJson(e)));
  Check(copy.clueMask==9&&copy.cabinetOpened&&copy.environmentRecorded,"Snapshot restores investigation");
  var p=ArchiveV20Progression.NewForTest();
  Check(!p.CompleteRun("no-exit","MOD-LEGACY-02",null,new[]{BroadcastInquiryRules.OptionalId},1,e).saved&&!p.HasOptional(BroadcastInquiryRules.OptionalId),"Unextracted optional cannot enter collection");
  e.extracted=true;Check(p.CompleteRun("exit","MOD-LEGACY-02",null,new[]{BroadcastInquiryRules.OptionalId},1,e).saved&&p.HasOptional(BroadcastInquiryRules.OptionalId),"Optional collected on exit");
  var skipped=ArchiveV20Progression.NewForTest();Check(skipped.CompleteRun("skip","MOD-LEGACY-02",null,null,1,new ArchiveRunEvidence{extracted=true}).saved&&!skipped.HasOptional(BroadcastInquiryRules.OptionalId),"Optional skippable");
  Debug.Log("C02_C06_INQUIRY_RULES_PASS");
 }
 public static void Build(){Validate();ArchiveV45BuildEntry.BuildVersion("ArchiveV64");}
 public static void BuildIncremental(){Validate();ArchiveIncrementalBuild.Build("ArchiveV64");}
}
