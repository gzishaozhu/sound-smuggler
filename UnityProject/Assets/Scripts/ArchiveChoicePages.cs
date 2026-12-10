using System;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  string selectedArchive="";
  GameObject deleteArchiveOverlay;
  readonly Color choiceMuted=new Color(.30f,.23f,.15f);
  Image ChoicePaper(Transform parent,string id,Rect box,bool hit=false){
   var paper=ApprovedArt(parent,id,ApprovedTexture("Profile",true),box,new Rect(928,586,99,193),hit);
   var edge=ApprovedArt(paper.transform,"雕花铜框",ApprovedTexture("Profile",true),new Rect(0,0,box.width,box.height),new Rect(876,123,760,795),false,true,25);
   edge.pixelsPerUnitMultiplier=2;
   edge.fillCenter=false;
   return paper;
  }

  Transform ChoiceWindow(string title,string subtitle,Rect box){
   CloseApprovedDialog();
   var shade=Rect("选择页遮罩",approvedRoot,0,0,1672,941).gameObject.AddComponent<Image>();
   shade.color=new Color(.025f,.018f,.012f,.86f);approvedModal=shade.transform;
   // Use the approved artwork's empty framed paper, not a stretched screenshot with baked text.
   var frame=ChoicePaper(approvedModal,"独立铜框宣纸",box);
   ApprovedText(frame.transform,"选择页标题",title,new Rect(48,34,box.width-96,65),44,approvedInk,true,TextAnchor.MiddleCenter);
   ApprovedText(frame.transform,"选择页说明",subtitle,new Rect(52,105,box.width-104,42),23,choiceMuted,false,TextAnchor.MiddleCenter);
   ChoiceLine(frame.transform,52,164,box.width-104);
   return frame.transform;
  }
  void ChoiceLine(Transform parent,float x,float y,float width){
   var line=Rect("铜线分隔",parent,x,y,width,1).gameObject.AddComponent<Image>();line.color=new Color(.47f,.34f,.16f,.5f);line.raycastTarget=false;
  }
  Button ChoiceAction(Transform parent,string id,string text,Rect box,Action action,bool primary=false,bool enabled=true){
   var source=primary?new Rect(1039,607,422,99):new Rect(1116,716,263,66);
   var art=ApprovedArt(parent,id,ApprovedTexture("Profile",true),box,source,true,false,24,true);
   ((ArchiveCarvedButtonImage)art).ornate=primary;
   var button=SetupApprovedButton(art,action,enabled);
   ApprovedText(art.transform,"操作文字",text,new Rect(28,4,box.width-56,box.height-8),27,approvedGold,false,TextAnchor.MiddleCenter);
   return button;
  }
  void ShowProfileChooser(){
   var entries=ArchiveProfiles.Entries;
   if(!Array.Exists(entries,e=>e.id==selectedArchive))selectedArchive=Array.Exists(entries,e=>e.id==ArchiveProfiles.ActiveId)?ArchiveProfiles.ActiveId:(entries.Length>0?entries[0].id:"");
   var frame=ChoiceWindow("已有声音档案","选择一份档案继续旅程 · 等级、金币与收藏独立保存",new Rect(201,91,1270,760));
   for(int i=0;i<3;i++){
    float x=62+i*392;var e=i<entries.Length?entries[i]:null;bool selected=e!=null&&e.id==selectedArchive;
    var card=ChoicePaper(frame,"档案卡"+i,new Rect(x,189,362,398),true);
    var b=SetupApprovedButton(card,()=>{if(e==null){CloseApprovedDialog();nameDraft="";Show("profile");}else{selectedArchive=e.id;ShowProfileChooser();}});
    if(selected){var edge=card.GetComponent<Outline>();edge.effectDistance=new Vector2(2,-2);edge.effectColor=new Color(.1f,.5f,.43f,1);edge.enabled=true;Destroy(card.GetComponent<ArchiveApprovedButton>());}
    ApprovedText(card.transform,"档案序号","档案 0"+(i+1),new Rect(35,31,150,29),21,choiceMuted);
    ApprovedText(card.transform,"选中状态",selected?"已选中":e==null?"空位":"可选择",new Rect(205,31,118,29),21,selected?new Color(.07f,.36f,.30f):choiceMuted,false,TextAnchor.MiddleRight);
    if(e!=null){
     int emblem=Mathf.Clamp(e.emblem,0,2);
     ApprovedArt(card.transform,"档案纹章",ApprovedTexture("Profile",true),new Rect(112,70,138,144),new Rect(982+emblem*188,410,160,170));
     var title=ApprovedText(card.transform,"真实档案名",e.name,new Rect(24,214,314,46),32,approvedInk,true,TextAnchor.MiddleCenter);title.resizeTextForBestFit=true;title.resizeTextMinSize=19;title.resizeTextMaxSize=32;
     string scope=e.id=="local"?"local":"local_"+e.id;
     string prefix="archive_v7_"+scope+"_";string scene=PlayerPrefs.GetString(prefix+"scene","");
     ApprovedText(card.transform,"上次章节",scene.Length==0?"尚未开始章节":ApprovedSceneName(scene),new Rect(24,269,314,35),23,choiceMuted,false,TextAnchor.MiddleCenter);
     string status=scene.Length==0?"从教学试玩开始":"已保存校准节点 "+CountMask(PlayerPrefs.GetInt(prefix+"mask"+SceneNumber(scene),0))+" / 3";
     ApprovedText(card.transform,"真实档案进度",status,new Rect(24,317,314,31),20,choiceMuted,false,TextAnchor.MiddleCenter);
     ApprovedText(card.transform,"当前档案说明",e.id==ArchiveProfiles.ActiveId?"上次使用的档案":"点击选中，再进入大厅",new Rect(24,352,314,25),18,choiceMuted,false,TextAnchor.MiddleCenter);
    }else{
     ApprovedText(card.transform,"空档案标题","尚未建立",new Rect(24,119,314,57),33,approvedInk,false,TextAnchor.MiddleCenter);
     ApprovedText(card.transform,"空档案说明","保留一个新的旅程\n\n点击这里创建声音档案",new Rect(30,209,302,104),23,choiceMuted,false,TextAnchor.MiddleCenter);
    }
   }
   ChoiceLine(frame,62,613,1146);
   ApprovedText(frame,"档案容量",entries.Length+" / 3 份本机档案 · 切换不会删除原有进度",new Rect(65,630,650,32),21,choiceMuted);
   var cancel=ChoiceAction(frame,"关闭确认","返回",new Rect(65,676,242,62),CloseApprovedDialog);
   if(ArchiveProfiles.Healthy&&entries.Length>0){
    var target=Array.Find(entries,e=>e.id==selectedArchive);
    if(target!=null){
     var delete=ChoiceAction(frame,"删除档案","删除档案",new Rect(332,676,222,62),()=>ConfirmDeleteArchive(target));
     delete.image.color=new Color(.84f,.69f,.63f);
    }
   }
   ChoiceAction(frame,"进入所选档案","进入所选档案",new Rect(866,663,342,75),()=>{
    if(!ArchiveProfiles.Select(selectedArchive)){ApprovedDialog("无法切换","档案索引写入失败，原有进度没有改变。");return;}
    guest=false;profile=ArchiveProfiles.Current.name;ApplyV20Options();Show("lobby");
   },true,entries.Length>0&&ArchiveProfiles.Healthy);
   if(EventSystem.current)EventSystem.current.SetSelectedGameObject(cancel.gameObject);
  }
  bool CancelDeleteArchive(){
   if(!deleteArchiveOverlay||!deleteArchiveOverlay.activeInHierarchy)return false;
   deleteArchiveOverlay.SetActive(false);Destroy(deleteArchiveOverlay);deleteArchiveOverlay=null;
   var back=approvedModal?approvedModal.GetComponentInChildren<Button>():null;
   if(back&&EventSystem.current)EventSystem.current.SetSelectedGameObject(back.gameObject);
   return true;
  }
  void ConfirmDeleteArchive(ArchiveProfiles.Entry target){
   var overlay=Rect("删除档案遮罩",approvedModal,0,0,1672,941).gameObject.AddComponent<Image>();
   deleteArchiveOverlay=overlay.gameObject;
   overlay.color=new Color(.03f,.02f,.01f,.61f);
   var card=ChoicePaper(overlay.transform,"删除确认纸框",new Rect(484,290,704,360)).transform;
   ApprovedText(card,"删除标题","删除档案？",new Rect(35,34,634,62),38,approvedInk,true,TextAnchor.MiddleCenter);
   ChoiceLine(card,59,105,586);
   ApprovedText(card,"档案名",target.name,new Rect(48,123,608,52),29,approvedInk,true,TextAnchor.MiddleCenter);
   var status=ApprovedText(card,"删除范围","从列表移除并腾出槽位；本机备份保留。",new Rect(34,182,636,42),21,choiceMuted,false,TextAnchor.MiddleCenter);
   var cancel=ChoiceAction(card,"取消删除","取消",new Rect(83,261,230,60),()=>CancelDeleteArchive());
   var confirm=ChoiceAction(card,"确认删除","确认删除",new Rect(391,261,230,60),()=>{
    if(!ArchiveProfiles.Delete(target.id,out var error)){status.text=error;return;}
    if(!guest){
     var remaining=ArchiveProfiles.Current;
     profile=remaining?.name??"";guest=remaining==null;
     if(guest){sessionScene="";ArchiveV20Progression.ResetGuest();}
     ApplyV20Options();
    }
    selectedArchive="";ShowProfileChooser();
   });
   confirm.transition=Selectable.Transition.None;confirm.image.color=new Color(.9f,.53f,.45f);
   if(EventSystem.current)EventSystem.current.SetSelectedGameObject(cancel.gameObject);
  }
  void ShowExitChooser(){
   bool noProfile=!guest&&ArchiveProfiles.Current==null;
   bool ephemeral=guest||noProfile;
   var frame=ChoiceWindow("退出游戏",ephemeral?"结束本次旅程前，请确认进度保留方式":"确认保存范围后，安全退出游戏",new Rect(346,159,980,623));
   ApprovedText(frame,"退出档案标签","当前档案",new Rect(65,185,190,37),22,choiceMuted);
   ApprovedText(frame,"退出真实身份",guest?"访客试玩":noProfile?"尚未建立档案":profile,new Rect(282,179,621,49),32,approvedInk,true);
   ChoiceLine(frame,65,244,850);
   ApprovedText(frame,"退出保存标题",guest?"访客进度不会保存":noProfile?"没有需要保存的游戏进度":"已完成进度将保存",new Rect(65,271,850,43),29,approvedInk,true);
   string note=guest?"退出后，本次访客试玩的进度会丢失。\n已建立的本机档案不受影响。":noProfile?"返回后可以先创建声音档案，或选择访客试玩。\n未提交的档案名称不会保存。":"保留已完成的校准节点和采样记录，不发放通关奖励。\n未完成录音不保存；下次从章节入口继续，并非原地恢复。";
   ApprovedText(frame,"退出保存说明",note,new Rect(65,328,850,99),25,choiceMuted);
   ChoiceLine(frame,65,459,850);
   var cancel=ChoiceAction(frame,"关闭确认","取消，继续游戏",new Rect(63,489,369,83),CloseApprovedDialog,true);
   ChoiceAction(frame,"确认操作",ephemeral?"确认退出":"保存并退出",new Rect(548,497,365,70),()=>{
    try{if(!SaveProgress()){ShowSaveFailure();return;}PlayerPrefs.Save();Application.Quit();}
    catch(Exception ex){ApprovedDialog("保存失败","游戏尚未退出，原有档案保留。\n请检查磁盘后重试。\n"+ex.Message);}
   });
   if(EventSystem.current)EventSystem.current.SetSelectedGameObject(cancel.gameObject);
  }
 }
}
