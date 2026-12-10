using System;
using System.Collections.Generic;
using System.IO;
using SoundSmuggler;
public static class ArchiveV33BuildEntry {
 public static void Build(){
  var lines=new List<string>();Action<bool,string> check=(ok,s)=>{lines.Add((ok?"PASS ":"FAIL ")+s);if(!ok)throw new Exception(s);};
  check(BroadcastRouting.BlockReason(0,0,0,0).Length>0,"Sampling required");
  check(BroadcastRouting.BlockReason(0,1,0,0)=="","West A accepted without mandatory clue gate");
  check(BroadcastRouting.BlockReason(0,1,0,1).Length>0,"West B rejected");
  check(BroadcastRouting.BlockReason(1,2,0,1)=="","East B may be completed first");
  check(BroadcastRouting.BlockReason(1,2,0,0).Length>0,"East A rejected");
  check(BroadcastRouting.BlockReason(2,4,0,0).Length>0,"Upper blocked before ground");
  check(BroadcastRouting.BlockReason(2,4,1,0).Length>0,"One ground segment insufficient");
  check(BroadcastRouting.BlockReason(2,4,3,0)=="","Both ground segments unlock upper A");
  check(BroadcastRouting.BlockReason(2,4,3,1).Length>0,"Upper B rejected");
  check(BroadcastRouting.BlockReason(2,7,7,0).Length>0,"Completed terminal cannot reward again");
  check(BroadcastRouting.BlockReason(-1,7,0,0).Length>0,"Invalid terminal rejected");
  ArchiveV25Build.BuildTo("ArchiveV33");Directory.CreateDirectory("Builds/ArchiveV33/MapValidation");File.WriteAllLines("Builds/ArchiveV33/MapValidation/routing-checks.txt",lines);
 }
}
