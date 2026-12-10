using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 ArchiveV20Progression.Settings settingsDraft;int settingsTab;
 AudioSource settingsAudio;AudioClip settingsClick,settingsTone;int previewGroup;
 bool resolutionPending;float resolutionDeadline;int previousWidth,previousHeight;bool previousFullscreen;
 Text settingsStatus,settingsCountdown;
 public ArchiveV20Progression.Settings LiveOptions {get{return Page=="settings"&&settingsDraft!=null?settingsDraft:Ledger.Options;}}
 void SettingsSound(){
  if(!settingsAudio){settingsAudio=gameObject.AddComponent<AudioSource>();settingsAudio.ignoreListenerPause=true;settingsClick=ProceduralAudio.CreateSweep("UI brass click",800,480,.045f);settingsTone=ProceduralAudio.CreateSweep("Settings calibration tone",220,880,2f);}
  settingsAudio.PlayOneShot(settingsClick,LiveOptions.uiVolume*.35f);
 }
 Image SettingsPaper(Transform parent,string name,Rect r){return CraftArt(parent,name,r,CR(780,226,85,22));}
 void SettingsText(string text,Rect r,int size=23){var t=CraftText(craftRoot,text,r.x+4,r.y+2,r.width-8,r.height-4,size);t.font=titleFont;}
 void SettingsPreview(){AudioListener.volume=settingsDraft.masterVolume;RenderSettings.ambientIntensity=settingsDraft.brightness;if(collectionPlayer)collectionPlayer.volume=settingsDraft.soundVolume*.6f;}
 void SettingsNotice(string text){if(settingsStatus)settingsStatus.text=text;}
 void BuildCraftSettings(){
  if(settingsDraft==null){settingsDraft=Ledger.CopyOptions();settingsTab=0;}
  foreach(var s in craftSprites)Destroy(s);craftSprites.Clear();craftModal=null;
  craftAtlas=Resources.Load<Texture2D>("ArchiveUI/V31_Settings");
  craftRoot=Rect("设置 · 分层组件",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672,900f/941,1);
  var parts=new List<CraftPart>();Action<string,Rect,Action> add=(n,r,a)=>parts.Add(new CraftPart(n,r,a));
  for(int i=0;i<4;i++){int n=i;add("设置分类"+i,CR(111,128+i*140,246,137),()=>{SettingsSound();settingsTab=n;Show("settings");});}
  add("恢复默认",CR(415,773,330,73),()=>{SettingsSound();settingsDraft=new ArchiveV20Progression.Settings();SettingsPreview();Show("settings");SettingsNotice("默认值已载入 · 点击应用后保存");});
  add("取消设置",CR(779,773,320,73),()=>{SettingsSound();Show(returnPage);});
  add("应用设置",CR(1127,773,322,73),ApplyCraftSettings);
  add("试听设置",CR(1220,562,215,64),()=>{SettingsSound();settingsAudio.Stop();int group=previewGroup++%4;float volume=new[]{1f,settingsDraft.ambienceVolume,settingsDraft.soundVolume,settingsDraft.uiVolume}[group];settingsAudio.PlayOneShot(settingsTone,volume*.6f);SettingsNotice("正在试听："+new[]{"主音量","环境音量","声音线索","界面音效"}[group]+"\n再点击试听下一组");});
  var remain=new List<Rect>{CR(0,0,1672,941)};foreach(var part in parts)remain=CraftSubtract(remain,part.box);
  var originalAtlas=craftAtlas;craftAtlas=Resources.Load<Texture2D>("ArchiveUI/V31_SettingsClean");
  foreach(var r in remain)CraftArt(craftRoot,"设置装饰层",r,r);
  craftAtlas=originalAtlas;
  foreach(var part in parts){var im=CraftArt(craftRoot,part.id,part.box,part.box,true);var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.onClick.AddListener(()=>part.action());var c=b.colors;c.highlightedColor=new Color(1.1f,1.05f,.88f);c.pressedColor=new Color(.7f,.65f,.53f);b.colors=c;}
  // Reset only data wells; carved borders, decoration and paper margins stay original.
  SettingsText(new[]{"声音设置","画面设置","操作设置","辅助设置"}[settingsTab],CR(466,164,320,45),36);
  if(settingsTab==0){
   SettingsSlider("主音量",0,settingsDraft.masterVolume,0,1,v=>settingsDraft.masterVolume=v,true);
   SettingsSlider("环境音量",1,settingsDraft.ambienceVolume,0,1,v=>settingsDraft.ambienceVolume=v,true);
   SettingsSlider("声音线索",2,settingsDraft.soundVolume,0,1,v=>settingsDraft.soundVolume=v,true);
   SettingsSlider("界面音效",3,settingsDraft.uiVolume,0,1,v=>settingsDraft.uiVolume=v,true);
   SettingsSwitch("单声道辅助",settingsDraft.monoAssist,()=>settingsDraft.monoAssist=!settingsDraft.monoAssist,603);
  }else if(settingsTab==1){
   SettingsSlider("环境亮度",0,settingsDraft.brightness,.7f,1.4f,v=>settingsDraft.brightness=v,false);
   SettingsChoice("分辨率",1,settingsDraft.width+" × "+settingsDraft.height,()=>{if(settingsDraft.width==1280){settingsDraft.width=1600;settingsDraft.height=900;}else if(settingsDraft.width==1600){settingsDraft.width=1920;settingsDraft.height=1080;}else {settingsDraft.width=1280;settingsDraft.height=720;}});
   SettingsChoice("显示模式",2,settingsDraft.fullScreen?"全屏":"窗口",()=>settingsDraft.fullScreen=!settingsDraft.fullScreen);
   SettingsChoice("帧率上限",3,settingsDraft.frameLimit+" FPS",()=>settingsDraft.frameLimit=settingsDraft.frameLimit==30?60:settingsDraft.frameLimit==60?120:30);
   SettingsText("显示设置应用后需确认，15 秒未确认自动恢复。",CR(463,597,598,52),19);
  }else if(settingsTab==2){
   SettingsSlider("视角灵敏度",0,settingsDraft.mouseSensitivity,.5f,2,v=>settingsDraft.mouseSensitivity=v,false);
   SettingsSlider("视野范围",1,settingsDraft.fieldOfView,60,100,v=>settingsDraft.fieldOfView=v,false);
   SettingsChoice("按键绑定",2,"查看 / 修改",OpenBindingPanel);
   CraftText(craftRoot,"滚轮 / 1–3 选择频段 · Tab 显示鼠标\nEsc 暂停 / 返回（保留键）\n技能使用已装备的两个主动槽。",465,503,609,87,20);
   SettingsSwitch("反转垂直视角",settingsDraft.invertY,()=>settingsDraft.invertY=!settingsDraft.invertY,603);
  }else{
   SettingsSwitch("单声道辅助",settingsDraft.monoAssist,()=>settingsDraft.monoAssist=!settingsDraft.monoAssist,262);
   SettingsSwitch("反馈字幕",settingsDraft.subtitles,()=>settingsDraft.subtitles=!settingsDraft.subtitles,350);
   SettingsSwitch("可视声纹",settingsDraft.rhythmAssist,()=>settingsDraft.rhythmAssist=!settingsDraft.rhythmAssist,438);
   CraftText(craftRoot,"关键交互与声音配方始终保留。\n辅助开关不改变守卫难度、奖励或评级。",465,530,610,57,20);
   SettingsText("辅助选项随档案保存；访客仅本次会话有效。",CR(463,597,598,52),19);
  }
  SettingsText("",CR(1181,454,304,83));
  if(settingsAudio){var wave=Rect("试听实时声纹",craftRoot,1181,454,304,83).gameObject.AddComponent<ArchiveCraftWave>();wave.source=settingsAudio;wave.color=new Color(.1f,.39f,.36f);wave.raycastTarget=false;}
  settingsStatus=CraftText(craftRoot,guest?"访客设置仅本次会话有效\n应用后生效，取消可撤销":"应用后保存至本机档案\n取消可撤销未应用更改",1195,649,284,54,18);
  var selected=craftRoot.Find("设置分类"+settingsTab);if(selected){var o=selected.gameObject.AddComponent<Outline>();o.effectColor=new Color(.78f,.58f,.23f,.75f);o.effectDistance=new Vector2(2,1);}
 }
 void SettingsSlider(string name,int row,float value,float min,float max,Action<float> set,bool percent){
  float y=261+81*row;CraftText(craftRoot,name,467,y,171,41,26).font=titleFont;
  var track=CraftArt(craftRoot,name,CR(611,y,386,35),CR(720,260,70,35),true);
  CraftArt(track.transform,"左铜框",CR(0,0,33,35),CR(611,260,33,35));CraftArt(track.transform,"右铜框",CR(352,0,34,35),CR(963,260,34,35));
  var dark=Panel(track.transform,27,9,334,15,new Color(.055f,.042f,.025f));dark.raycastTarget=false;
  var area=Rect("滑动范围",track.transform,28,10,330,14);var fill=CraftArt(area,"声纹刻度",CR(0,0,0,0),CR(645,269,236,13));fill.raycastTarget=false;fill.rectTransform.pivot=new Vector2(.5f,.5f);fill.rectTransform.anchoredPosition=Vector2.zero;
  var handle=CraftArt(area,"铜质旋钮",CR(0,0,38,24),CR(881,255,38,39),true);handle.rectTransform.pivot=new Vector2(.5f,.5f);handle.rectTransform.anchoredPosition=Vector2.zero;
  var slider=track.gameObject.AddComponent<Slider>();slider.minValue=min;slider.maxValue=max;slider.fillRect=fill.rectTransform;slider.handleRect=handle.rectTransform;slider.targetGraphic=handle;slider.SetValueWithoutNotify(value);
  var number=CraftText(craftRoot,"",1012,y-1,86,42,24);Action<float> label=v=>number.text=percent?Mathf.RoundToInt(v*100)+"%":name=="视野范围"?Mathf.RoundToInt(v)+"°":v.ToString("0.00")+"×";label(value);
  slider.onValueChanged.AddListener(v=>{set(v);label(v);SettingsPreview();SettingsNotice("存在未应用更改");});
 }
 void SettingsChoice(string name,int row,string value,Action change){
  float y=261+81*row;CraftText(craftRoot,name,467,y,200,40,26).font=titleFont;
  var image=CraftArt(craftRoot,name,CR(678,y-4,317,53),CR(778,774,321,71),true);
  // Blank dark interior hides the fixed Cancel caption, retaining the original brass rim.
  var field=Panel(image.transform,27,8,262,36,new Color(.10f,.064f,.034f));field.raycastTarget=false;
  var t=CraftText(image.transform,value+"  ›",30,9,252,34,24,craftGold);t.alignment=TextAnchor.MiddleCenter;
  var b=image.gameObject.AddComponent<Button>();b.targetGraphic=image;b.onClick.AddListener(()=>{if(name=="按键绑定"){SettingsSound();change();return;}change();SettingsSound();Show("settings");SettingsNotice("存在未应用更改");});
 }
 void SettingsSwitch(string name,bool value,Action change,float y){
  CraftText(craftRoot,name,467,y,216,42,26).font=titleFont;
  var skin=CraftArt(craftRoot,name,CR(670,y-9,244,55),CR(670,593,244,55),true);
  var well=Panel(skin.transform,13,9,218,38,new Color(.05f,.065f,.052f));well.raycastTarget=false;
  var text=CraftText(skin.transform,value?"开启":"关闭",64,8,123,38,25,value?craftJade:craftGold);text.alignment=TextAnchor.MiddleCenter;
  CraftArt(skin.transform,"开关旋钮",CR(value?17:185,5,43,43),CR(752,598,43,43));
  var b=skin.gameObject.AddComponent<Button>();b.targetGraphic=skin;b.onClick.AddListener(()=>{change();SettingsSound();Show("settings");SettingsNotice("存在未应用更改");});
 }
 void ApplyCraftSettings(){
  SettingsSound();var old=Ledger.Options;
  if(old.width!=settingsDraft.width||old.height!=settingsDraft.height||old.fullScreen!=settingsDraft.fullScreen){
   previousWidth=Screen.width;previousHeight=Screen.height;previousFullscreen=Screen.fullScreen;
   Screen.SetResolution(settingsDraft.width,settingsDraft.height,settingsDraft.fullScreen);resolutionPending=true;resolutionDeadline=Time.realtimeSinceStartup+15;
   var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.8f));craftModal=shade.transform;
   SettingsPaper(craftModal,"显示确认纸卷",CR(450,330,780,280));settingsCountdown=CraftText(craftModal,"",485,363,708,100,28);
   SettingsModalButton("保留显示设置",CR(490,506,310,65),()=>{resolutionPending=false;if(craftModal)Destroy(craftModal.gameObject);CommitCraftSettings();});
   SettingsModalButton("恢复原显示",CR(860,506,310,65),RevertCraftResolution);
  }else CommitCraftSettings();
 }
 void SettingsModalButton(string name,Rect r,Action a){var image=SettingsPaper(craftModal,name,r);image.raycastTarget=true;var b=image.gameObject.AddComponent<Button>();b.targetGraphic=image;b.onClick.AddListener(()=>a());var t=CraftText(image.transform,name,8,12,r.width-16,40,24);t.alignment=TextAnchor.MiddleCenter;}
 void CommitCraftSettings(){
  if(Ledger.SetOptions(settingsDraft)){ApplyV20Options();SettingsNotice(guest?"已应用 · 仅本次会话":"设置已保存");}else {ApplyV20Options();SettingsNotice("保存失败 · 已恢复原设置");settingsDraft=Ledger.CopyOptions();}
 }
 void RevertCraftResolution(){resolutionPending=false;Screen.SetResolution(previousWidth,previousHeight,previousFullscreen);settingsDraft.width=Ledger.Options.width;settingsDraft.height=Ledger.Options.height;settingsDraft.fullScreen=Ledger.Options.fullScreen;if(craftModal)Destroy(craftModal.gameObject);craftModal=null;SettingsNotice("显示设置已恢复 · 其他更改尚未保存");}
 void LeaveCraftSettings(){bindingCapture=null;if(resolutionPending)RevertCraftResolution();settingsDraft=null;if(settingsAudio)settingsAudio.Stop();ApplyV20Options();}
 void UpdateCraftSettings(){if(Page!="settings")return;if(UpdateBindingPanel())return;if(resolutionPending){if(settingsCountdown)settingsCountdown.text="保留新的显示设置？\n"+Mathf.CeilToInt(resolutionDeadline-Time.realtimeSinceStartup)+" 秒后自动恢复";if(Time.realtimeSinceStartup>=resolutionDeadline||Input.GetKeyDown(KeyCode.Escape))RevertCraftResolution();}else if(Input.GetKeyDown(KeyCode.Escape))Show(returnPage);}
}
}
