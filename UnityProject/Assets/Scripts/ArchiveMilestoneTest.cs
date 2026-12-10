using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
namespace SoundSmuggler {
 public sealed class ArchiveMilestoneTest:MonoBehaviour {
  public void Begin(bool traversal){StartCoroutine(Run(traversal));}
  IEnumerator Run(bool ok){
   var report=new List<string>();var ui=ArchiveFrontEnd.Instance;var ledger=ArchiveV20Progression.ForSession(false);
   bool reward=ledger.XP>=100&&ledger.Coins>=100&&ledger.DisplayStars("MOD-03")>0&&ledger.HasRecordedEvidence("MOD-LEGACY-02-REC-0");
   ok&=reward;report.Add("Actual extraction yields progression and permanent recording: "+reward);
   ui.GoHome();float end=Time.realtimeSinceStartup+40;while(ui.Page!="lobby"&&Time.realtimeSinceStartup<end)yield return null;
   bool purchase=ledger.Buy("medkit")&&ledger.EquipWeapon("dagger")&&ledger.EquipSkill(0,"parry")&&ledger.SavePreset();ok&=purchase;report.Add("Reward buys equipment and free unlocked skill: "+purchase);
   foreach(var page in new[]{"collection","progress","inventory","shop","armory","skills","bestiary","settings"}){ui.Show(page);yield return null;bool ready=ui.Page==page;ok&=ready;report.Add("Shared public page "+page+": "+ready);}
   var reload=ArchiveV20Progression.OpenIsolatedForTest(ArchiveProfiles.LedgerPath);
   bool disk=reload.XP==ledger.XP&&reload.Coins==ledger.Coins&&reload.Medkits==1&&reload.MeleeWeapon=="dagger"&&reload.ActiveSkill(0)=="parry"&&reload.HasRecordedEvidence("MOD-LEGACY-02-REC-0")&&reload.HasPreset;
   ok&=disk;report.Add("Reopened ledger retains settlement, loadout and collection: "+disk);
   if(System.Array.Exists(System.Environment.GetCommandLineArgs(),a=>a=="-inquirytest")){
    bool optional=reload.HasOptional(BroadcastInquiryRules.OptionalId)&&reload.HasOptional(BroadcastDeviceRules.Id)&&reload.BestStars("MOD-LEGACY-02")>=2;
    ok&=optional;report.Add("Both optional recordings and actual exit rating persist: "+optional);
   }
   ui.Show("lobby");ui.Launch("BroadcastSpine");end=Time.realtimeSinceStartup+40;while(ui.Page!="hud"&&Time.realtimeSinceStartup<end)yield return null;
   var chapter=FindObjectOfType<ChapterExpedition>();bool entry=ui.Page=="hud"&&chapter&&chapter.Survival&&chapter.Survival.ActiveSkillId(0)=="parry";
   ok&=entry;report.Add("Reentry uses saved active skill: "+entry);
   report.Add("LIMIT: real controller traversal + scripted interactions; reopen is a disk reload, not OS process restart; modern broadcast main fragment now commits, but song assembly and other eras remain pending.");
   report.Add("RESULT="+(ok?"PASS":"FAIL"));File.WriteAllLines(Path.Combine(Application.dataPath,"..","ChapterValidation","B19_roundtrip.txt"),report);
   File.WriteAllText(Path.Combine(Application.dataPath,"..","ChapterValidation","MilestoneProfileRoot.txt"),ArchiveProfiles.StorageRoot);Application.Quit(ok?0:2);
  }
 }
}
