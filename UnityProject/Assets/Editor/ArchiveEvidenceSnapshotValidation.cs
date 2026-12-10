using System;
using System.IO;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveEvidenceSnapshotValidation {
 static void Check(bool ok,string message){if(!ok)throw new Exception(message);}
 public static void Run(){
  string root=Path.GetFullPath("Library/ArchiveEvidenceSnapshotValidation/"+Guid.NewGuid().ToString("N"));
  Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  try{
   string error;Check(ArchiveProfiles.Create("事件续玩",0,out error),"Create isolated profile");
   var e=new ArchiveRunEvidence();e.RecordCompleted("record-a");e.GuardObserved("modern-hound");e.CounterSucceeded("hound-pulse");e.extracted=true;
   var snapshot=new ArchiveRunSnapshot{profileId=ArchiveProfiles.ActiveId,runId="evidence-run",sceneId="BroadcastSpine",chapterId="MOD-03",completedMask=1,sampleMask=3,selectedBand=2,selectedRhythm=1,selectedIntensity=3,evidence=e};
   Check(ArchiveRunSnapshots.Save(snapshot,out error),"Save evidence snapshot");
   var restored=ArchiveRunSnapshots.Load(snapshot.profileId,snapshot.runId,out error);
   Check(restored!=null&&restored.evidence!=null,"Reload evidence snapshot");
   var resumed=new ArchiveRunEvidence();resumed.RestoreFrom(restored.evidence);
   Check(resumed.guards.Contains("modern-hound")&&resumed.counters.Contains("hound-pulse")&&resumed.recordings.Contains("record-a"),"Evidence survives resume");
   Check(!resumed.extracted,"Resume must require extraction again");
   resumed.GuardObserved("modern-listener");
   Check(!restored.evidence.guards.Contains("modern-listener"),"No shared list alias after restore");
   var fresh=ArchiveV20Progression.NewForTest();
   Check(!fresh.CompleteRun("run","TEST",null,null,1,resumed).saved,"Resumed evidence cannot pay before extraction");
   resumed.extracted=true;
   Check(fresh.CompleteRun("run","TEST",null,null,1,resumed).saved&&fresh.HasObservedGuard("modern-hound"),"Resume then extract publishes evidence");
   Check(ArchiveRunSnapshots.Load("different-profile",snapshot.runId,out error)==null,"Cross-profile resume rejected");
   resumed.RestoreFrom(null);Check(resumed.guards.Count==0&&!resumed.extracted,"Older snapshot without evidence remains compatible");
   File.WriteAllText(Path.Combine(root,"Report.txt"),"RESULT=PASS");
  } finally{ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("A07_EVIDENCE_SNAPSHOT_PASS "+root);
 }
 public static void Validate(){ArchiveEventBridgeValidation.Validate();Run();}
}
