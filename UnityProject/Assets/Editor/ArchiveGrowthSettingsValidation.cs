using System;
using SoundSmuggler;
using UnityEngine;
public static class ArchiveGrowthSettingsValidation {
 static void Check(bool b,string n){if(!b)throw new Exception(n);}
 public static void Build(){
  ArchivePublicBatchValidation.Validate();
  var p=ArchiveV20Progression.NewForTest();
  Check(!p.EquipSkill(0,"parry")&&!p.EquipSkill(0,"echo"),"Fresh growth locked");
  Check(p.HasSkill("pulse")&&p.HasSkill("cloak")&&p.HasSkill("quiet")&&p.HasSkill("decoy"),"Free core tools");
  var reward=p.CompleteRun("unique","MOD-01","MOD-01-MAIN",null,1);
  Check(reward.saved&&p.GrowthCondition("chapter","MOD-01",0)&&p.GrowthCondition("level","",2)&&p.GrowthCondition("coins","",100)&&p.EquipSkill(0,"parry"),"Chapter level coins");
  int xp=p.XP;p.CompleteRun("unique","MOD-01","MOD-01-MAIN",null,1);Check(p.XP==xp,"Repeat event no duplicate growth");
  for(int i=2;i<=9;i++)p.Complete("MOD-"+i.ToString("00"),"MOD-"+i.ToString("00")+"-MAIN",null,1);
  Check(p.GrowthCondition("song","MOD",0)&&p.GrowthCondition("era","MOD",0)&&p.EquipSkill(1,"echo"),"Song era conditions");
  var o=p.CopyOptions();Check(!ArchiveBindings.Assign(o,"interact",KeyCode.W,out var error),"Binding conflict");
  Check(!ArchiveBindings.Assign(o,"interact",KeyCode.Escape,out error),"Reserved escape");
  Check(ArchiveBindings.Assign(o,"interact",KeyCode.H,out error)&&p.SetOptions(o)&&ArchiveBindings.Key(p.Options,"interact")==KeyCode.H,"Binding saves");
  o=p.CopyOptions();o.masterVolume=float.NaN;Check(!p.SetOptions(o),"NaN rejected");
  Debug.Log("B16_B18_RULES_PASS");ArchiveV45BuildEntry.BuildVersion("ArchiveV63");
 }
}
