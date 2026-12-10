using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class LiyuanRoomLab {
  bool rhythmFound,accompanimentFound,sealOpened;float sideRecord;int hintLevel;GameObject collectionPanel,exitPanel;Text collectionText;
  void SetupChapterOne(Transform canvas){
   sealOpened=PlayerPrefs.GetInt("Zhou01_Seal",0)==1;
   collectionPanel=Card(canvas,"音乐收藏",410,135,780,610,new Color(.06f,.065f,.06f,.98f)).gameObject;
   HudText(collectionPanel.transform,35,28,700,50,30,"声音收藏 · 庭前初声");collectionText=HudText(collectionPanel.transform,35,105,700,360,22,"");
   HudButton(collectionPanel.transform,"试听主旋律",35,470,330,()=>{if(phase==2||PlayerPrefs.GetInt("Zhou01_Main",0)==1)replay.Play();else Say("尚未带回这段旋律。");});
   HudButton(collectionPanel.transform,"返回探索 · B",400,470,330,()=>ToggleCollection());collectionPanel.SetActive(false);
   exitPanel=Card(canvas,"撤离确认",510,285,580,300,new Color(.06f,.065f,.06f,.98f)).gameObject;
   HudText(exitPanel.transform,30,28,520,115,23,"主旋律已收录。\n现在带回，或留下寻找另外两段声音？");
   HudButton(exitPanel.transform,"带回并归档",30,160,250,()=>{CommitChapter();exitPanel.SetActive(false);SetPause(false);});HudButton(exitPanel.transform,"继续探索",300,160,250,()=>{exitPanel.SetActive(false);SetPause(false);});exitPanel.SetActive(false);
   ApplyApprovedHud();SetupGuard();
  }
  void ToggleCollection(){bool show=!collectionPanel.activeSelf;SetPause(show);pauseCard.SetActive(false);collectionPanel.SetActive(show);if(show){collectionText.text="主旋律 / 北声库  ·  "+CollectionState("Zhou01_Main",phase==2)+"\n\n节奏 / 西园听雨亭  ·  "+CollectionState("Zhou01_Rhythm",rhythmFound)+"\n\n伴奏 / 北园谱阁  ·  "+CollectionState("Zhou01_Accompaniment",accompanimentFound)+"\n\n本关主目标带回即可通关。额外两段可回访补齐。\n当前音频为测试素材，正式歌曲尚未完成。\n已归档内容不会因退出而消失。";}}
  string CollectionState(string key,bool local){return PlayerPrefs.GetInt(key,0)==1?"已归档":local?"已收录，待带回":"未收录";}
  void CommitChapter(){
   if(done)return;
   int stars=1+(examined.Contains("annex_score")?1:0)+(rhythmFound&&accompanimentFound?1:0);
   var ledger=ArchiveV20Progression.ForSession(ArchiveFrontEnd.Instance&&ArchiveFrontEnd.Instance.IsGuest);
   var extras=new System.Collections.Generic.List<string>();
   if(rhythmFound)extras.Add("ZH-01-RHYTHM");
   if(accompanimentFound)extras.Add("ZH-01-ACCOMP");
   var reward=ledger.Complete("ZH-01","ZH-01-MAIN",extras.ToArray(),stars);
   if(!reward.saved){Say("公共档案写入失败，请勿退出。旧进度未被覆盖。");return;}
   done=true;
   if(!(ArchiveFrontEnd.Instance&&ArchiveFrontEnd.Instance.IsGuest)){
    PlayerPrefs.SetInt("Zhou01_Main",1);PlayerPrefs.SetInt("Zhou01_Seal",1);PlayerPrefs.SetInt("Zhou01_NextEligible",1);
    if(rhythmFound)PlayerPrefs.SetInt("Zhou01_Rhythm",1);
    if(accompanimentFound)PlayerPrefs.SetInt("Zhou01_Accompaniment",1);
    PlayerPrefs.SetInt("Zhou01_BestStars",Mathf.Max(stars,PlayerPrefs.GetInt("Zhou01_BestStars",0)));
    PlayerPrefs.SetInt("Zhou01_Coins",ledger.Coins);PlayerPrefs.Save();
   }
   Say("归档成功 · "+reward.bestStars+" 星 · +"+reward.xp+" 经验 / +"+reward.coins+" 金币。周代歌曲 1："+ledger.SongFragments("ZH",0)+" / 3。下一关仍在制作。B 查看收藏。");
  }
  void ChapterActions(ref string prompt){
   if(Input.GetKeyDown(KeyCode.J)){string[] hints=!location?new[]{"查一查南门附近的迁移记录。","住户和工匠都可能知道保管地点。","到东居舍读笔记，或直接前往东北角北声库。"}:!sealOpened?new[]{"主旋律保存在北声库。","检查声源的封存盖板。","靠近北声库声源，按 E 开盖，再按住 E 录音。"}:new[]{"录下两段声音后带回南门。","两段各需约三秒，中断只重录当前段。","到地图最南端入口，按 E 确认归档。"};Say("免费提示："+hints[Mathf.Min(hintLevel++,2)]);}
   if(CanInspect("RECORDING")){if(!location){prompt="封存柜上锁 · 先找到住户笔记或工坊移交记录";if(Input.GetKeyDown(KeyCode.E))Say("没有移交编号，无法辨认该打开哪只封存盒。返回东居舍或制器作坊找记录。");}else if(!sealOpened){prompt="E 按移交记录打开封存盖板";if(Input.GetKeyDown(KeyCode.E)){sealOpened=true;Say("盖板已打开。设备会自动匹配基础频段；下次按住 E 录音。");}}}
   string side=CanInspect("WEST_LISTEN")?"WEST_LISTEN":CanInspect("ANNEX_E")?"ANNEX_E":null;
   if(side!=null&&!done){bool rhythm=side=="WEST_LISTEN",found=rhythm?rhythmFound:accompanimentFound;prompt=found?"本段已收录，带回南门即可归档":"按住 E 收录"+(rhythm?"节奏":"伴奏")+" · "+sideRecord.ToString("0.0")+" / 2 秒";if(!found&&Input.GetKey(KeyCode.E)){sideRecord+=Time.deltaTime;if(sideRecord>=2){if(rhythm)rhythmFound=true;else{accompanimentFound=true;examined.Add("annex_score");}sideRecord=0;Say("声音已收录。主目标带回时一同归档。");}}else sideRecord=0;}else sideRecord=0;
   if(Input.GetMouseButton(1)&&prompt.Length==0){var target=Marker("RECORDING").position-eye.transform.position;if(target.magnitude<18){float direction=Vector3.Dot(eye.transform.right,target.normalized);prompt=direction>.25f?"侦听：声音偏右":direction<-.25f?"侦听：声音偏左":"侦听：前方有微弱旋律";}else prompt="侦听：附近没有清晰的主旋律，先查看线索";}
  }
  void RequestExit(){if(done)return;paused=true;Cursor.lockState=CursorLockMode.None;Cursor.visible=true;soundSource.Pause();exitPanel.SetActive(true);}
  void ApplyApprovedHud(){
   var ink=new Color(.075f,.105f,.085f,.88f);var pale=new Color(.91f,.86f,.76f);
   foreach(var im in hudRoot.GetComponentsInChildren<ArchiveRoundedImage>(true)){im.color=ink;im.radius=18;}
   var task=hudRoot.transform.Find("当前任务");status.fontSize=20;status.color=pale;status.rectTransform.sizeDelta=new Vector2(560,90);task.GetComponent<RectTransform>().sizeDelta=new Vector2(600,105);
   HudText(task,24,0,420,36,29,"庭 前 初 声").font=Font.CreateDynamicFontFromOSFont("SimSun",29);status.rectTransform.anchoredPosition=new Vector2(24,-43);
   MapRect(task,"题头细线",230,16,46,1,new Color(.67f,.53f,.32f));
   foreach(var t in hudRoot.GetComponentsInChildren<Text>(true)){t.color=pale;var sh=t.gameObject.AddComponent<Shadow>();sh.effectColor=new Color(0,0,0,.65f);sh.effectDistance=new Vector2(1,-1);}
   var mini=hudRoot.transform.Find("点击展开地图");mini.GetComponent<ArchiveRoundedImage>().color=ink;mini.localScale=Vector3.one*.83f;mini.GetComponent<RectTransform>().anchoredPosition=new Vector2(-255,-30);
   miniContent.parent.GetComponent<Image>().color=new Color(.10f,.105f,.095f,.75f);
   foreach(var im in miniContent.GetComponentsInChildren<Image>()){im.color=im.name.StartsWith("室内")?new Color(.12f,.13f,.115f):new Color(.48f,.49f,.43f,.8f);}
   var pr=promptCard.GetComponent<RectTransform>();pr.anchoredPosition=new Vector2(-340,115);help.alignment=TextAnchor.MiddleCenter;
   hudRoot.transform.Find("发现记录").GetComponent<ArchiveRoundedImage>().color=ink;
   foreach(var panel in new[]{pauseCard,controlCard,mapPanel})foreach(var im in panel.GetComponentsInChildren<ArchiveRoundedImage>(true)){im.color=ink;im.radius=18;}
   // The bottom band is reserved for actual objective/progress, not a second floating key legend.
  }
 }
}
