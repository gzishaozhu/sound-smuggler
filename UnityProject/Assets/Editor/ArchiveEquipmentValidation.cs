using System;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveEquipmentValidation {
 public static void Run(){
  int count=0;
  for(int flags=0;flags<256;flags++){
   var s=new ArchiveLoadoutSnapshot{
    boots=(flags&1)!=0,bootsUpgraded=(flags&2)!=0,coil=(flags&4)!=0,coilUpgraded=(flags&8)!=0,
    recorder=(flags&16)!=0,recorderUpgraded=(flags&32)!=0,
    passiveOne=(flags&64)!=0?"light":"",passiveTwo=(flags&128)!=0?"steady":""};
   ArchiveResolvedStats v;string error;
   if(!ArchiveLoadoutResolver.TryBuild(s,out v,out error))throw new Exception(error);
   float noise=(s.boots?(s.bootsUpgraded?.5f:.65f):1)*(s.passiveOne=="light"?.7f:1);
   float pulse=s.coil?(s.coilUpgraded?6:8):10;
   float calibration=(s.recorder?5:6)*(s.passiveTwo=="steady"?.9f:1);
   if(Math.Abs(v.noiseMultiplier-noise)>.0001f||v.pulseCooldown!=pulse||Math.Abs(v.benchmarkCalibration-calibration)>.0001f)
    throw new Exception("Equipment combination mismatch "+flags);
   count++;
  }
  ArchiveDualSlotValidation.Run();
  Debug.Log("A06_EQUIPMENT_PASS combinations="+count);
 }
 public static void Validate(){
  ArchiveStorageValidation.Run();ArchiveSettlementValidation.Run();ArchiveSnapshotValidation.Run();
  ArchiveLoadoutValidation.Run();Run();
 }
}
