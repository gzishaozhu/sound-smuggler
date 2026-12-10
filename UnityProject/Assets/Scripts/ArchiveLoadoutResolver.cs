using System;using UnityEngine;
namespace SoundSmuggler {
 [Serializable] public sealed class ArchiveLoadoutSnapshot {
  public string melee="fists",ranged="",activeOne="pulse",activeTwo="decoy",passiveOne="",passiveTwo="";
  public bool recorder,boots,coil,recorderUpgraded,bootsUpgraded,coilUpgraded;
  public bool Valid(){
   return ArchiveLoadout.ValidWeapon(melee)&&melee!="projector"&&(string.IsNullOrEmpty(ranged)||ranged=="projector")
    &&ArchiveV20Progression.ValidSkill(activeOne)&&ArchiveV20Progression.ValidSkill(activeTwo)&&activeOne!=activeTwo
    &&(string.IsNullOrEmpty(passiveOne)||passiveOne!=passiveTwo)
    &&(string.IsNullOrEmpty(passiveOne)||passiveOne=="light"||passiveOne=="steady")
    &&(string.IsNullOrEmpty(passiveTwo)||passiveTwo=="light"||passiveTwo=="steady");
  }
 }
 public struct ArchiveResolvedStats {
  public int damage;public float reach,cooldown,noiseMultiplier,pulseCooldown,normalCalibration,benchmarkCalibration;
  public string weapon,skillOne,skillTwo;
 }
 public static class ArchiveLoadoutResolver {
  public static ArchiveLoadoutSnapshot FromLedger(ArchiveV20Progression ledger){
   if(ledger==null)return null;
   return new ArchiveLoadoutSnapshot{melee=ledger.MeleeWeapon,ranged=ledger.RangedWeapon,activeOne=ledger.ActiveSkill(0),activeTwo=ledger.ActiveSkill(1),passiveOne=ledger.HasPassive("light")?"light":"",passiveTwo=ledger.HasPassive("steady")?"steady":"",
    recorder=ledger.IsEquipped("recorder_head"),boots=ledger.IsEquipped("quiet_boots"),coil=ledger.IsEquipped("pulse_coil"),
    recorderUpgraded=ledger.IsUpgraded("recorder_head"),bootsUpgraded=ledger.IsUpgraded("quiet_boots"),coilUpgraded=ledger.IsUpgraded("pulse_coil")};
  }
  public static bool TryBuildLedger(ArchiveV20Progression ledger,out ArchiveResolvedStats stats,out string error){return TryBuild(FromLedger(ledger),out stats,out error);}
  public static bool TryBuild(ArchiveLoadoutSnapshot input,out ArchiveResolvedStats stats,out string error){
   stats=new ArchiveResolvedStats();error="";
   if(input==null||!input.Valid()){error="配装字段冲突或无效";return false;}
   stats.weapon=input.melee;stats.damage=ArchiveLoadout.Damage(input.melee);stats.reach=ArchiveLoadout.Reach(input.melee);stats.cooldown=ArchiveLoadout.Cooldown(input.melee);
   float light=input.passiveOne=="light"||input.passiveTwo=="light"?.7f:1f;
   float steady=input.passiveOne=="steady"||input.passiveTwo=="steady"?.9f:1f;
   stats.noiseMultiplier=(input.boots?(input.bootsUpgraded?.5f:.65f):1)*light;
   stats.pulseCooldown=input.coil?(input.coilUpgraded?6:8):10;
   // Preserve current tuning. Passive redesign is tracked separately in V45 D13c.
   stats.normalCalibration=(input.recorder?(input.recorderUpgraded?1.2f:1.5f):1.8f)*steady;
   stats.benchmarkCalibration=(input.recorder?5:6)*steady;
   stats.skillOne=input.activeOne;stats.skillTwo=input.activeTwo;return true;
  }
 }
}
