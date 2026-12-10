using System;
using UnityEngine;
using SoundSmuggler;
public static class ArchiveRiskBatchValidation {
 static void Check(bool value,string text){if(!value)throw new Exception(text);Debug.Log("C07_C10_CHECK "+text);}
 public static void Build(){
  ArchiveInquiryBatchValidation.Validate();
  Check(!BroadcastDeviceRules.Unlock(0,2,1,1,1,false),"Device cannot open without evidence");
  Check(BroadcastDeviceRules.Unlock(2,2,1,1,1,false)&&!BroadcastDeviceRules.Unlock(2,2,1,2,1,false),"Light bypass differs from main terminal");
  Check(BroadcastDeviceRules.Unlock(0,1,0,3,0,true),"Downed guard gives second solution");
  var trap=new BroadcastTrapWindow();Check(!trap.Tick(1,true,false,false),"Trap warns before damage");trap.Tick(5,true,false,true);Check(trap.Warning==1,"Pause freezes warning");Check(!trap.Tick(0,false,false,false)&&trap.Warning==0,"Leaving warning region avoids hit");Check(trap.Tick(1.5f,true,false,false)&&!trap.Tick(1,true,false,false),"Trap cooldown rejects repeated hits");Check(!trap.Tick(20,true,true,false),"Disarmed trap never hits");
  var sequence=new BroadcastFinaleSequence();sequence.Submit(2,1);sequence.Tick(100,true);Check(sequence.Step==1&&sequence.Remaining==12,"Pause freezes relay");Check(sequence.Tick(12,false)&&sequence.Step==0,"Timeout resets only combination");sequence.Submit(2,1);sequence.Tick(1,false);sequence.Submit(1,0);sequence.Submit(3,0);Check(sequence.Ready&&!sequence.Tick(50,false),"Completed sequence survives timer");
  var e=new ArchiveRunEvidence();Check(BroadcastDeviceRules.Stars(e)==0,"Failure grants no stars");e.extracted=true;Check(BroadcastDeviceRules.Stars(e)==1,"Main exit one star");e.deviceRecorded=true;Check(BroadcastDeviceRules.Stars(e)==2,"Optional exit two stars");e.environmentRecorded=true;e.clueMask=15;Check(BroadcastDeviceRules.Stars(e)==3,"Two optional and full investigation three stars");
  e.deviceUnlocked=e.trapDisabled=true;var restored=new ArchiveRunEvidence();restored.RestoreFrom(JsonUtility.FromJson<ArchiveRunEvidence>(JsonUtility.ToJson(e)));Check(restored.deviceRecorded&&restored.deviceUnlocked&&restored.trapDisabled,"Device state snapshot restored");
  var ledger=ArchiveV20Progression.NewForTest();var reward=ledger.CompleteRun("two-optionals","MOD-LEGACY-02",null,new[]{BroadcastDeviceRules.Id,BroadcastInquiryRules.OptionalId},3,e);Check(reward.saved&&ledger.HasOptional(BroadcastDeviceRules.Id)&&ledger.HasOptional(BroadcastInquiryRules.OptionalId)&&ledger.BestStars("MOD-LEGACY-02")==3,"Collection and best rating committed together");
  var mainLedger=ArchiveV20Progression.NewForTest();var mainReward=mainLedger.CompleteRun("main-fragment","MOD-03","FRAGMENT-MOD-03-MAIN",null,1,e);Check(mainReward.saved&&mainLedger.HasFragment("FRAGMENT-MOD-03-MAIN"),"Modern broadcast main fragment commits on exit");
  var houndPatrol=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.SilentHound,ArchiveGuardEncounterRules.GuardState.Patrol,new ArchiveGuardEncounterRules.Context{distance=20,scent=0,noise=0,lineOfSight=0},.1f);Check(houndPatrol==ArchiveGuardEncounterRules.GuardState.Patrol,"Hound stays on patrol without evidence");
  var houndInvestigate=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.SilentHound,ArchiveGuardEncounterRules.GuardState.Patrol,new ArchiveGuardEncounterRules.Context{distance=8,scent=.9f,noise=0,lineOfSight=0,hasRecentClue=true},.1f);Check(houndInvestigate==ArchiveGuardEncounterRules.GuardState.Investigate,"Hound investigates a bounded scent clue");
  var houndChase=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.SilentHound,ArchiveGuardEncounterRules.GuardState.Investigate,new ArchiveGuardEncounterRules.Context{distance=5,scent=.9f,noise=.8f,lineOfSight=1},.1f);Check(houndChase==ArchiveGuardEncounterRules.GuardState.Chase,"Hound chases only after strong combined evidence");
  var houndRecover=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.SilentHound,ArchiveGuardEncounterRules.GuardState.Search,new ArchiveGuardEncounterRules.Context{distance=20,scent=0,noise=0,lineOfSight=0,stateAge=2.3f},.1f);Check(houndRecover==ArchiveGuardEncounterRules.GuardState.Recover,"Hound recovers after search timeout");
  Check(ArchiveAdvancedEncounterRules.CanStartCall(true,false,false,0),"Listener can start a quiet callout");
  Check(ArchiveAdvancedEncounterRules.TickCall(ArchiveAdvancedEncounterRules.CallState.Calling,2.1f,.2f,false,false)==ArchiveAdvancedEncounterRules.CallState.Completed,"Callout completes after telegraph");
  Check(ArchiveAdvancedEncounterRules.TickCall(ArchiveAdvancedEncounterRules.CallState.Calling,.5f,.1f,true,false)==ArchiveAdvancedEncounterRules.CallState.Interrupted,"Callout is interruptible");
  Check(ArchiveAdvancedEncounterRules.ResolveMarker(6,.5f,false,false)==ArchiveAdvancedEncounterRules.MarkerResponse.Investigate&&ArchiveAdvancedEncounterRules.ResolveMarker(6,.5f,false,true)==ArchiveAdvancedEncounterRules.MarkerResponse.Reject,"Repeated weak decoy is rejected");
  Check(ArchiveAdvancedEncounterRules.CanCalibratorHeal(60,1,0,true)&&!ArchiveAdvancedEncounterRules.CanCalibratorHeal(100,1,0,true),"Calibrator heal has sample and health bounds");
  Check(ArchiveAdvancedEncounterRules.Dodge(0,40,.2f)==ArchiveAdvancedEncounterRules.DodgeResult.Invulnerable&&ArchiveAdvancedEncounterRules.Dodge(0,10,.2f)==ArchiveAdvancedEncounterRules.DodgeResult.Unavailable,"Dodge has a timed invulnerability and stamina gate");
  Check(ArchiveAdvancedEncounterRules.CanMelee(false,0,2,true,false)&&!ArchiveAdvancedEncounterRules.CanMelee(false,0,2,false,false),"Melee requires facing and clear reach");
  var fists=ArchiveCombatLoadoutRules.Weapon("fists");var pistol=ArchiveCombatLoadoutRules.Weapon("pistol");Check(pistol.damage>fists.damage&&pistol.noise>fists.noise,"Weapon damage has a noise tradeoff");
  Check(ArchiveCombatLoadoutRules.CanEquipSkill("cloak",0,true,true)&&!ArchiveCombatLoadoutRules.CanEquipSkill("cloak",2,true,true)&&!ArchiveCombatLoadoutRules.CanEquipSkill("cloak",0,true,false),"Active skills are limited to two safe-zone slots");
  Check(ArchiveCombatLoadoutRules.TickCooldown(4,2,false)==2&&ArchiveCombatLoadoutRules.TickCooldown(4,2,true)==4,"Cooldown freezes while paused");
  Check(!ArchiveCombatLoadoutRules.CanUseSkill("pulse",0,0,false)&&ArchiveCombatLoadoutRules.CanUseSkill("pulse",1,0,false)&&!ArchiveCombatLoadoutRules.CanUseSkill("pulse",1,1,false),"Sample skills require a sample and ready cooldown");
  Check(ArchiveCombatLoadoutRules.NoiseAfterAttack(0,fists,false)<ArchiveCombatLoadoutRules.NoiseAfterAttack(0,pistol,false),"Attack noise feeds perception");
  var reroute=ArchiveRouteDifficultyRules.Reroute(3,true,true);Check(reroute.mainlineReachable&&reroute.right==ArchiveRouteDifficultyRules.RouteState.Rerouted,"Route weaver preserves one mainline path");
  Check(ArchiveRouteDifficultyRules.Classify(0,0,2,2)==ArchiveRouteDifficultyRules.PlayStyle.Stealth&&ArchiveRouteDifficultyRules.Classify(1,4,0,0)==ArchiveRouteDifficultyRules.PlayStyle.Combat,"Playstyle classification distinguishes stealth and combat");
  Check(ArchiveRouteDifficultyRules.Stars(ArchiveRouteDifficultyRules.PlayStyle.Stealth,4,2,true,false)==3&&ArchiveRouteDifficultyRules.Stars(ArchiveRouteDifficultyRules.PlayStyle.Combat,4,2,true,true)==2,"Style-aware chapter rating");
  Check(ArchiveRouteDifficultyRules.DifficultyMultiplier(9,3,0)>ArchiveRouteDifficultyRules.DifficultyMultiplier(2,0,3),"Difficulty grows by chapter and failure, softens with mastery");
  Check(ArchiveRouteDifficultyRules.RecordEvent("hound-pounce",new string[]{"listener-call"})&&!ArchiveRouteDifficultyRules.RecordEvent("listener-call",new string[]{"listener-call"}),"Bestiary events record once");
  Check(ArchiveAnimationRules.LocomotionFor(0f,true)==ArchiveAnimationRules.Locomotion.Idle&&ArchiveAnimationRules.LocomotionFor(3.4f,true)==ArchiveAnimationRules.Locomotion.Run&&ArchiveAnimationRules.LocomotionFor(0.2f,false)==ArchiveAnimationRules.Locomotion.Jump,"Animation locomotion selects idle/run/jump");
  Check(ArchiveAnimationRules.ClipName(ArchiveAnimationRules.Locomotion.Run,false)=="Walk"&&ArchiveAnimationRules.CanUseHandheld(true,true,false)&&!ArchiveAnimationRules.CanUseHandheld(false,true,false),"Animation fallback and first-person handheld gate");
  Check(ArchiveAnimationRules.InteractionEndsWithoutLock(0.8f,0.7f,false)&&ArchiveAnimationRules.InteractionEndsWithoutLock(0.1f,2f,true),"Interaction timing never soft-locks");
  Check(ArchiveAnimationRules.WeaponClip("sword",ArchiveAnimationRules.WeaponPhase.Heavy)=="HeavySlash"&&ArchiveAnimationRules.WeaponClip("pistol",ArchiveAnimationRules.WeaponPhase.Reload)=="PistolReload"&&ArchiveAnimationRules.WeaponClip("dagger",ArchiveAnimationRules.WeaponPhase.Primary)=="DaggerStab","Weapon action clips map to each loadout");
  Check(ArchiveAnimationRules.GuardClip(ArchiveGuardEncounterRules.GuardKind.Listener,ArchiveGuardEncounterRules.GuardState.Chase)=="AttackReady"&&ArchiveAnimationRules.GuardClip(ArchiveGuardEncounterRules.GuardKind.SilentHound,ArchiveGuardEncounterRules.GuardState.Chase)=="PounceReady"&&ArchiveAnimationRules.GuardClip(ArchiveGuardEncounterRules.GuardKind.Listener,ArchiveGuardEncounterRules.GuardState.Stunned)=="Hurt","Guard telegraph and hit-reaction clips stay aligned");
  Check(ArchiveAnimationRules.CalibratorClip(true,true)=="Interact"&&ArchiveAnimationRules.CalibratorClip(true,false)=="Idle","Calibrator remains a support NPC outside interaction");
  var stealth=ArchiveRouteDifficultyRules.Classify(0,0,2,4);
  var combat=ArchiveRouteDifficultyRules.Classify(2,4,0,1);
  var hybrid=ArchiveRouteDifficultyRules.Classify(2,1,1,3);
  Check(stealth==ArchiveRouteDifficultyRules.PlayStyle.Stealth&&combat==ArchiveRouteDifficultyRules.PlayStyle.Combat&&hybrid==ArchiveRouteDifficultyRules.PlayStyle.Hybrid,"Three playstyles classify deterministically");
  Check(ArchiveRouteDifficultyRules.Stars(stealth,4,2,true,false)==3&&ArchiveRouteDifficultyRules.Stars(combat,1,0,true,true)==1&&ArchiveRouteDifficultyRules.Stars(hybrid,4,1,true,false)==2,"Three playstyles have readable rating thresholds");
  var stealthEvidence=new ArchiveRunEvidence{extracted=true,recordings=new System.Collections.Generic.List<string>{"main"},guards=new System.Collections.Generic.List<string>(),counters=new System.Collections.Generic.List<string>{"quiet"}};
  var combatEvidence=new ArchiveRunEvidence{extracted=true,recordings=new System.Collections.Generic.List<string>{"main"},guards=new System.Collections.Generic.List<string>{"listener"},counters=new System.Collections.Generic.List<string>()};
  var hybridEvidence=new ArchiveRunEvidence{extracted=true,recordings=new System.Collections.Generic.List<string>{"main","optional"},guards=new System.Collections.Generic.List<string>{"hound"},counters=new System.Collections.Generic.List<string>{"pulse"}};
  var sl=ArchiveV20Progression.NewForTest();var sr=sl.CompleteRun("stealth-run","MOD-03","FRAGMENT-STEALTH",null,ArchiveRouteDifficultyRules.Stars(stealth,4,2,true,false),stealthEvidence);
  var cl=ArchiveV20Progression.NewForTest();var cr=cl.CompleteRun("combat-run","MOD-03","FRAGMENT-COMBAT",null,ArchiveRouteDifficultyRules.Stars(combat,1,0,true,true),combatEvidence);
  var hl=ArchiveV20Progression.NewForTest();var hr=hl.CompleteRun("hybrid-run","MOD-03","FRAGMENT-HYBRID",null,ArchiveRouteDifficultyRules.Stars(hybrid,4,1,true,false),hybridEvidence);
  Check(sr.saved&&cr.saved&&hr.saved&&sl.BestStars("MOD-03")==3&&cl.BestStars("MOD-03")==1&&hl.BestStars("MOD-03")==2,"Three complete routes settle rewards independently");
  var failed=new ArchiveRunEvidence{extracted=false,recordings=new System.Collections.Generic.List<string>(),guards=new System.Collections.Generic.List<string>(),counters=new System.Collections.Generic.List<string>()};
  var fl=ArchiveV20Progression.NewForTest();var fr=fl.CompleteRun("failed-run","MOD-03","FRAGMENT-FAIL",null,3,failed);
  Check(!fr.saved&&fl.BestStars("MOD-03")==0,"Failed extraction grants no progression");
  var stereo=AcousticRecipe.For(2,1).Clip();var mono=AcousticRecipe.For(2,1).Clip(true);Check(stereo.channels==2&&mono.channels==1,"Actual stereo and mono samples");UnityEngine.Object.DestroyImmediate(stereo);UnityEngine.Object.DestroyImmediate(mono);
  Debug.Log("C07_C10_RISK_RULES_PASS");ArchiveIncrementalBuild.Build("ArchiveV65");
 }
 public static void BuildFull(){
  ArchiveInquiryBatchValidation.Validate();
  ArchiveV45BuildEntry.BuildVersion("ArchiveV66");
 }
}
