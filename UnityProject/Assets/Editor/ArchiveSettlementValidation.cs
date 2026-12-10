using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveSettlementValidation {
 public static void Run(){
  string root=Path.GetFullPath("Library/ArchiveSettlementValidation/"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  var lines=new List<string>();Action<bool,string> check=(ok,msg)=>{lines.Add((ok?"PASS ":"FAIL ")+msg);if(!ok)throw new Exception(msg);};
  try{
   string path=Path.Combine(root,"progress.json");var p=ArchiveV20Progression.OpenIsolatedForTest(path);
   var a=p.CompleteRun("run-one","TEST-01","TEST-FRAGMENT",new[]{"OPT-B","OPT-A"},3);check(a.saved&&p.Coins==100,"first reward atomically saved");
   var again=p.CompleteRun("run-one","TEST-01","TEST-FRAGMENT",new[]{"OPT-A","OPT-B"},3);check(again.saved&&again.xp==a.xp&&p.Coins==100,"duplicate returns same receipt without paying twice");
   p=ArchiveV20Progression.OpenIsolatedForTest(path);check(p.CompleteRun("run-one","TEST-01","TEST-FRAGMENT",new[]{"OPT-A","OPT-B"},3).saved&&p.Coins==100,"duplicate after reload remains idempotent");
   check(!p.CompleteRun("run-one","TEST-02",null,null,1).saved&&p.Coins==100,"run ID payload mismatch rejected");
   var replay=p.CompleteRun("run-two","TEST-01","TEST-FRAGMENT",null,1);check(replay.saved&&!replay.newFragment&&p.Coins==120,"new run gets repeat reward without duplicate fragment");
   check(!p.CompleteRun("failed-run","TEST-01",null,null,0).saved&&p.Coins==120,"zero-star failure pays nothing");
   string before=File.ReadAllText(path);Directory.CreateDirectory(path+".tmp");var failed=p.CompleteRun("retry-run","TEST-03",null,null,1);check(!failed.saved&&p.Coins==120&&!p.HasSettlement("retry-run"),"write failure rolls back balance and receipt");check(File.ReadAllText(path)==before,"write failure preserves disk");Directory.Move(path+".tmp",path+".blocked-test-artifact");
   check(p.CompleteRun("retry-run","TEST-03",null,null,1).saved&&p.Coins==220,"same run can retry after disk fault removed");
   lines.Add("RESULT=PASS");
  }finally{File.WriteAllLines(Path.Combine(root,"Report.txt"),lines);ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("A04_SETTLEMENT_PASS "+root);
 }
}
