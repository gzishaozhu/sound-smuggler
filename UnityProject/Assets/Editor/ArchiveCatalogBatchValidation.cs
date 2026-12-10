using System;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveCatalogBatchValidation {
 static void Check(bool value,string message){if(!value)throw new Exception(message);}
 public static void Build(){
  ArchivePageBatchValidation.Validate();
  var ledger=ArchiveV20Progression.NewForTest();
  Check(ArchiveCatalogRules.GuardKnowledge(ledger,"modern-listener")==0,"Unknown knowledge");
  var evidence=new ArchiveRunEvidence();evidence.GuardObserved("modern-listener");evidence.extracted=true;
  Check(ledger.CompleteRun("observe","TEST",null,null,1,evidence).saved,"Save observation");
  Check(ArchiveCatalogRules.GuardKnowledge(ledger,"modern-listener")==1,"Observed tier");
  evidence.CounterSucceeded("listener-pulse");
  Check(ledger.CompleteRun("counter","TEST",null,null,1,evidence).saved,"Save counter");
  Check(ArchiveCatalogRules.GuardKnowledge(ledger,"modern-listener")==2,"Nonlethal counter tier");
  Check(ArchiveCatalogRules.GuardKnowledge(ledger,"modern-hound")==0&&ArchiveCatalogRules.GuardKnowledge(ledger,"zhou-listener")==0,"No guard or era leakage");
  foreach(var id in new[]{"cloak","quiet","decoy","pulse","parry","echo"})Check(ledger.EquipSkill(0,id),"All six skills equip");
  Debug.Log("B06_B10_RULES_PASS");
  ArchiveV45BuildEntry.BuildVersion("ArchiveV58");
 }
}
