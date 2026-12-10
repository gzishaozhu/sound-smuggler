using System;
using System.IO;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveEventBridgeValidation {
 static void Check(bool ok,string message){if(!ok)throw new Exception(message);}
 public static void Run(){
  string root=Path.GetFullPath("Library/ArchiveEventBridgeValidation/"+Guid.NewGuid().ToString("N"));
  Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  try{
   string path=Path.Combine(root,"progress.json");var ledger=ArchiveV20Progression.OpenIsolatedForTest(path);
   var events=new ArchiveRunEvidence();events.RecordCompleted("record-one");events.RecordCompleted("record-one");
   events.GuardObserved("modern-listener");events.CounterSucceeded("listener-pulse");
   Check(events.recordings.Count==1,"Duplicate event was not deduplicated");
   Check(!ledger.CompleteRun("events-run","TEST",null,null,1,events).saved&&ledger.Coins==0,"Unextracted evidence granted reward");
   events.extracted=true;
   Directory.CreateDirectory(path+".tmp");
   Check(!ledger.CompleteRun("events-run","TEST",null,null,1,events).saved&&!ledger.HasObservedGuard("modern-listener")&&ledger.Coins==0,"Failure did not roll back evidence");
   Directory.Move(path+".tmp",path+".blocked-test-artifact");
   Check(ledger.CompleteRun("events-run","TEST",null,null,1,events).saved,"Extracted evidence not saved");
   ledger=ArchiveV20Progression.OpenIsolatedForTest(path);
   Check(ledger.HasObservedGuard("modern-listener")&&ledger.HasRecordedEvidence("record-one")&&ledger.HasCounterEvidence("listener-pulse"),"Evidence missing after reload");
   Check(ledger.CompleteRun("events-run","TEST",null,null,1,events).saved&&ledger.Coins==100,"Duplicate extraction paid twice");
   Check(!ArchiveV20Progression.NewForTest().HasObservedGuard("modern-listener"),"Evidence leaked to another profile");
   File.WriteAllText(Path.Combine(root,"Report.txt"),"RESULT=PASS");
  }finally{ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("A07_EVENT_TRANSACTION_PASS "+root);
 }
 public static void Validate(){ArchiveEquipmentValidation.Validate();Run();}
}
