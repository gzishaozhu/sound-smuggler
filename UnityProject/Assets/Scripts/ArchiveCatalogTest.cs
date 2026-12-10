using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler {
public sealed class ArchiveCatalogTest:MonoBehaviour {
 readonly List<string> report=new List<string>();bool failed;string folder;
 void Check(bool ok,string text){report.Add((ok?"PASS ":"FAIL ")+text);failed|=!ok;}
 void Click(string name){foreach(var b in FindObjectsOfType<Button>())if(b.name==name&&b.interactable){b.onClick.Invoke();return;}Check(false,"Missing button "+name);}
 IEnumerator Capture(string name){
  yield return null;var camera=new GameObject("Catalog validation camera").AddComponent<Camera>();camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Color.black;
  var canvases=FindObjectsOfType<Canvas>();foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=camera;c.planeDistance=.5f;}
  var rt=new RenderTexture(1672,941,24);rt.Create();camera.targetTexture=rt;camera.aspect=1672f/941;Canvas.ForceUpdateCanvases();camera.Render();
  var old=RenderTexture.active;RenderTexture.active=rt;var tex=new Texture2D(1672,941,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1672,941),0,0);tex.Apply();File.WriteAllBytes(Path.Combine(folder,name+".png"),tex.EncodeToPNG());
  RenderTexture.active=old;camera.targetTexture=null;foreach(var c in canvases){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}
  Destroy(tex);rt.Release();Destroy(rt);Destroy(camera.gameObject);Canvas.ForceUpdateCanvases();yield return null;Canvas.ForceUpdateCanvases();
 }
 void HitTest(){
  Canvas.ForceUpdateCanvases();foreach(var b in FindObjectsOfType<Button>()){
   if(!b.interactable)continue;
   var modal=GameObject.Find("设计图大图遮罩");
   if(modal&&!b.transform.IsChildOf(modal.transform))continue;
   var r=b.GetComponent<RectTransform>();var e=new PointerEventData(EventSystem.current){position=RectTransformUtility.WorldToScreenPoint(null,r.TransformPoint(r.rect.center))};
   var hits=new List<RaycastResult>();EventSystem.current.RaycastAll(e,hits);Check(hits.Count>0&&hits[0].gameObject.GetComponentInParent<Button>()==b,"Hit "+b.name);
  }
 }
 IEnumerator Start(){
  folder=Path.Combine(Application.dataPath,"..","CatalogValidation");Directory.CreateDirectory(folder);yield return null;
  Click("访客试玩");yield return null;var ui=ArchiveFrontEnd.Instance;Check(ui.IsGuest,"Guest save isolation");
  foreach(var page in new[]{"bestiary","armory","skills"}){ui.Show(page);yield return null;HitTest();yield return Capture(page);}
  Click("技能节点0");yield return null;Click("装备技能");yield return null;
  var ledger=ArchiveV20Progression.ForSession(true);Check(ledger.ActiveSkill(0)=="cloak","Equip cloak into F");Click("关闭详情");yield return null;
  Click("主动槽1");yield return null;Click("装备技能");yield return null;Check(ledger.ActiveSkill(1)=="cloak"&&ledger.ActiveSkill(0)=="decoy","Duplicate skill swaps slots");Click("关闭详情");yield return null;
  Click("技能节点4");yield return null;
  foreach(var b in FindObjectsOfType<Button>())if(b.name=="装备技能")Check(!b.interactable,"Parry locked before level two");
  Check(!ledger.EquipSkill(-1,"pulse")&&!ledger.EquipSkill(0,"invalid"),"Invalid slot and skill rejected");
  Click("被动槽0");yield return null;Check(ledger.HasPassive("light"),"Light passive saved");
  Click("被动槽1");yield return null;Check(ledger.HasPassive("steady"),"Steady passive saved");
  for(int i=0;i<6;i++){Click("技能节点"+i);yield return null;Check(GameObject.Find("技能批准设计图")&&!FindObjectOfType<ArchiveModelPreview>(),"Skill illustration "+i+" no model");}
  Click("技能训练");yield return null;Check(GameObject.Find("技能大图")&&!FindObjectOfType<ArchiveModelPreview>(),"Skill full art no model");HitTest();yield return Capture("skill_large");Click("关闭详情");yield return null;
  yield return Capture("skills_selected");
  ui.Show("bestiary");yield return null;Click("猎犬卡");yield return null;HitTest();yield return Capture("hound_selected");
  Check(!System.Array.Exists(FindObjectsOfType<Text>(),t=>t.text.Contains("非模型截图")),"Removed concept disclaimer");
  Click("守卫行为1");yield return null;Check(System.Array.Exists(FindObjectsOfType<Text>(),t=>t.text.Contains("15伤害")),"Hound pounce explanation matches gameplay");Click("关闭详情");yield return null;
  Click("查看演示");yield return null;HitTest();Check(GameObject.Find("守卫大图"),"Guard independent large art");yield return Capture("hound_large");Click("关闭详情");yield return null;
   Click("未知守卫卡");yield return null;Check(System.Array.Exists(FindObjectsOfType<Text>(),t=>t.text.Contains("中立支援")),"Calibrator complete neutral dossier");HitTest();yield return Capture("calibrator");
   string[][] abilityIds={new[]{"ListenerWatch","ListenerPressure","ListenerCall"},new[]{"HoundTrack","HoundPounce","HoundInvestigate"},new[]{"CalibratorHeal","CalibratorSample","CalibratorCooldown"}};
   string[] guardCards={"巡听者卡","猎犬卡","未知守卫卡"};
   int abilityCoins=ledger.Coins;string abilityWeapon=ledger.MeleeWeapon;
   for(int g=0;g<3;g++){
    Click(guardCards[g]);yield return null;HitTest();yield return Capture("ability_cards_"+g);
    for(int a=0;a<3;a++){
     Click("守卫行为"+a);yield return null;var art=GameObject.Find("守卫技能大图");
     Check(art&&System.Array.Exists(art.GetComponentsInChildren<Image>(),i=>i.sprite&&i.sprite.texture.name.Contains(abilityIds[g][a])),"Distinct correct ability art "+abilityIds[g][a]);
     Check(!FindObjectOfType<ArchiveModelPreview>(),"Ability detail no model "+g+"-"+a);HitTest();yield return Capture("ability_"+g+"_"+a);
     if(g==0&&a==2)Check(System.Array.Exists(FindObjectsOfType<Text>(),t=>t.text.Contains("尚未实装")),"Planned call not advertised as implemented");
     Click("下一能力");yield return null;Click("上一能力");yield return null;
     Check(GameObject.Find("守卫技能大图"),"Ability navigation keeps dialog valid");Click("关闭详情");yield return null;
    }
   }
   Check(ledger.Coins==abilityCoins&&ledger.MeleeWeapon==abilityWeapon,"Ability viewing has no economy or loadout side effects");
   Click("时代0");yield return null;Check(!GameObject.Find("查看演示").GetComponent<Button>().interactable,"Unbuilt era disables modern demo");yield return Capture("era_empty");
  Click("时代8");yield return null;Check(GameObject.Find("查看演示").GetComponent<Button>().interactable,"Modern restores real guard demo");
  var missing=new GameObject("Missing preview test",typeof(RectTransform)).AddComponent<ArchiveModelPreview>();missing.Initialize("MissingValidationModel",false);
  Check(!missing.Ready&&missing.Error.Length>0&&missing.GetComponentInChildren<Text>(),"Missing model has explicit readable error");Destroy(missing.gameObject);yield return null;
  ui.Show("armory");yield return null;Click("武器分类0");yield return null;HitTest();yield return Capture("fists_selected");
  Click("武器装备");yield return null;Check(FindObjectOfType<ScrollRect>()!=null,"Weapon explanation opens");Click("关闭详情");yield return null;
  string beforeWeapon=ledger.MeleeWeapon;int beforeCoins=ledger.Coins;
  Click("武器数值比较");yield return null;Check(ledger.MeleeWeapon==beforeWeapon&&ledger.Coins==beforeCoins,"Comparison has no equipment or coin side effects");Click("关闭详情");yield return null;
  Check(!ledger.EquipWeapon("blade"),"Weapon rejects equip before reward");
  ledger.Complete("V44-TEST",null,null,1);Check(ledger.EquipWeapon("blade")&&ledger.Weapon=="blade","Chapter reward unlocks real blade");
  ui.Show("armory");yield return null;Click("武器分类2");yield return null;Click("武器训练");yield return new WaitForSecondsRealtime(.3f);
  Check(GameObject.Find("武器大图")&&!FindObjectOfType<ArchiveModelPreview>(),"Weapon uses concept illustration not model");yield return Capture("blade_preview");Click("关闭详情");yield return null;
  Click("目录返回");yield return null;Check(ui.Page=="lobby","Return lobby");
  foreach(var name in new[]{"守卫图谱","武器库","技能系统"}){Click(name);yield return null;Click("目录返回");yield return null;}
  var fresh=ArchiveV20Progression.NewForTest();Check(fresh.ActiveSkill(0)=="pulse"&&fresh.ActiveSkill(1)=="decoy","New saves preserve default combat skills");
  report.Add(failed?"RESULT FAIL":"RESULT PASS");File.WriteAllLines(Path.Combine(folder,"checks.txt"),report);Application.Quit(failed?2:0);
 }
}
}
