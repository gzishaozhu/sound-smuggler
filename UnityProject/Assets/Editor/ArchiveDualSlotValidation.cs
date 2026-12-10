using System;
using System.IO;
using UnityEngine;
using SoundSmuggler;

public static class ArchiveDualSlotValidation {
 static void Check(bool ok,string message) {if(!ok)throw new Exception("A06B: "+message);Debug.Log("A06B_CHECK "+message);}
 public static void Run() {
  string root=Path.GetFullPath("Library/ArchiveDualSlotValidation/"+Guid.NewGuid().ToString("N"));
  Directory.CreateDirectory(root);ArchiveProfiles.ConfigureForTests(root);
  try {
   ArchiveResolvedStats stats;string error;
   var fresh=ArchiveV20Progression.NewForTest();
   Check(ArchiveLoadoutResolver.TryBuildLedger(fresh,out stats,out error),"empty passive slots are valid");
   Check(!fresh.EquipWeapon("projector"),"locked weapon rejected");
   var invalid=new ArchiveLoadoutSnapshot{melee="projector"};
   Check(!invalid.Valid(),"ranged weapon rejected in melee slot");
   invalid=new ArchiveLoadoutSnapshot{ranged="dagger"};
   Check(!invalid.Valid(),"melee weapon rejected in ranged slot");
   invalid=new ArchiveLoadoutSnapshot{passiveOne="light",passiveTwo="light"};
   Check(!invalid.Valid(),"duplicate populated passive rejected");
   foreach(string legacy in new[]{"dagger","projector"}) {
    string path=Path.Combine(root,legacy+".json");
    // Deliberately omit new fields to exercise real pre-V53 JSON.
    File.WriteAllText(path,"{\"schemaVersion\":1,\"weapon\":\""+legacy+"\",\"fragments\":[],\"optionalSounds\":[],\"chapters\":[]}");
    var old=ArchiveV20Progression.OpenIsolatedForTest(path);
    Check(old.MeleeWeapon==(legacy=="projector"?"fists":"dagger"),"legacy melee migration "+legacy);
    Check(old.RangedWeapon==(legacy=="projector"?"projector":""),"legacy ranged migration "+legacy);
   }
   string file=Path.Combine(root,"dual.json");
   var ledger=ArchiveV20Progression.OpenIsolatedForTest(file);
   Check(ledger.CompleteRun("test-unlock","TEST",null,null,1).saved,"unlock fixture saved");
   Check(ledger.EquipWeapon("dagger")&&ledger.EquipWeapon("projector"),"equip both slots");
   ledger=ArchiveV20Progression.OpenIsolatedForTest(file);
   Check(ledger.MeleeWeapon=="dagger"&&ledger.RangedWeapon=="projector","two slots survive reopen");
   var snapshot=ArchiveLoadoutResolver.FromLedger(ledger);
   snapshot.melee="blade";
   Check(ledger.MeleeWeapon=="dagger","snapshot does not mutate ledger");
   Check(ledger.EquipWeapon("blade")&&ledger.RangedWeapon=="projector","melee replacement preserves ranged");
   Check(ArchiveLoadoutResolver.TryBuildLedger(ledger,out stats,out error),"dual-slot ledger resolves");
   var entry=ArchiveLoadoutResolver.FromLedger(ledger);
   var combat=new ArchiveCombatLoadout(entry);
   entry.melee="fists";
   Check(combat.Weapon=="blade","combat owns immutable entry values");
   Check(combat.Skill(-1)==null&&combat.Skill(2)==null,"invalid active slots do not alias slot two");
   Check(!combat.TrySwitch(true,0)&&!combat.TrySwitch(false,.2f),"pause and attack recovery block switching");
   Check(combat.TrySwitch(false,0)&&combat.Weapon=="projector","switch to ranged");
   Check(combat.TrySwitch(false,0)&&combat.Weapon=="blade","switch back to melee");
   Check(ledger.MeleeWeapon=="blade"&&ledger.RangedWeapon=="projector","combat switching does not write profile");
   Check(!new ArchiveCombatLoadout(new ArchiveLoadoutSnapshot()).TrySwitch(false,0),"empty ranged slot cannot switch");
   File.WriteAllText(Path.Combine(root,"Report.txt"),"RESULT=PASS");
  } finally {ArchiveProfiles.ConfigureForTests(null);}
  Debug.Log("A06B_DUAL_SLOT_PASS "+root);
 }
}
