using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class ArchiveMilestoneReloadTest:MonoBehaviour {
  readonly List<string> report=new List<string>();bool failed;
  void Check(bool ok,string n){report.Add((ok?"PASS ":"FAIL ")+n);failed|=!ok;}
  void Click(string n){foreach(var b in FindObjectsOfType<Button>())if(b.name==n&&b.interactable){b.onClick.Invoke();return;}Check(false,"Missing "+n);}
  IEnumerator Start(){
   yield return null;var ui=ArchiveFrontEnd.Instance;
   Click("已有档案");yield return null;Click("档案卡0");yield return null;Click("进入所选档案");yield return null;
   Check(!ui.IsGuest&&ui.Page=="lobby","Isolated saved profile reopened after process restart");
   var p=ArchiveV20Progression.ForSession(false);
   Check(p.XP==100&&p.Coins==70&&p.Medkits==1&&p.HasPreset&&p.MeleeWeapon=="dagger"&&p.ActiveSkill(0)=="parry"&&p.HasRecordedEvidence("MOD-LEGACY-02-REC-0"),"Progression equipment collection preserved after process restart");
   foreach(var page in new[]{"collection","progress","inventory","shop","armory","skills","bestiary","settings"}){ui.Show(page);yield return null;Check(ui.Page==page,"Reopen "+page);}
   ui.Show("lobby");ui.Launch("BroadcastSpine");float end=Time.realtimeSinceStartup+40;while(ui.Page!="hud"&&Time.realtimeSinceStartup<end)yield return null;
   var c=FindObjectOfType<ChapterExpedition>();Check(c&&c.Survival&&c.Survival.ActiveSkillId(0)=="parry","Restarted process enters chapter with saved loadout");
   report.Add(failed?"RESULT FAIL":"RESULT PASS");File.WriteAllLines(Path.Combine(Application.dataPath,"..","ChapterValidation","B19_process_restart.txt"),report);Application.Quit(failed?2:0);
  }
 }
}
