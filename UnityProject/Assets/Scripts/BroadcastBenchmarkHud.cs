using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class BroadcastBenchmarkHud:MonoBehaviour {
  ArchiveFrontEnd owner;ChapterExpedition chapter;Font font;RectTransform layout;
  readonly List<Sprite> sprites=new List<Sprite>();
  Text objective,clues,settings,route,health,context,toast,mapFloor,recordText,auditionText,meleeText;
  Text[] phases=new Text[4],timers=new Text[2],skillLabels=new Text[2];ArchiveHudGlyph[] phaseIcons=new ArchiveHudGlyph[4],skills=new ArchiveHudGlyph[2];
  Image hp,meter;CanvasGroup toastGroup;ArchiveCraftWave wave;float toastAt;string previous;
  readonly Color ivory=new Color(.89f,.85f,.75f),gold=new Color(.82f,.68f,.43f),ink=new Color(.17f,.13f,.09f);
  public void Initialize(ArchiveFrontEnd navigation,ChapterExpedition expedition,Font body){
   owner=navigation;chapter=expedition;font=navigation.InterfaceTitleFont?navigation.InterfaceTitleFont:body;
   layout=R(transform,"V35 Broadcast HUD",0,0,1672,941);layout.anchorMin=layout.anchorMax=new Vector2(.5f,.5f);layout.pivot=new Vector2(.5f,.5f);layout.anchoredPosition=Vector2.zero;
   var paper=Resources.Load<Texture2D>("ArchiveUI/V35_GoalPaper");
   Art(layout,"目标札记",new Rect(32,38,337,157),paper,new Rect(0,0,paper?paper.width:1,paper?paper.height:1));
   Label(layout,"当前目标",new Rect(82,60,248,28),21,ink);
   objective=Label(layout,"调查广播设施",new Rect(56,92,284,45),20,ink);
   Box(layout,new Rect(58,138,279,1),new Color(.42f,.34f,.23f));
   clues=Label(layout,"线索 0 / 3",new Rect(65,151,280,28),20,ink);
   string[] names={"调查","配置","录音","撤离"},icons={"search","settings","wave","door"};
   for(int i=0;i<4;i++){float x=560+i*157;phaseIcons[i]=Glyph(layout,"阶段"+i,icons[i],new Rect(x,14,51,51),true);phases[i]=Label(layout,names[i],new Rect(x-10,70,75,25),19,gold);phases[i].alignment=TextAnchor.MiddleCenter;if(i<3)Box(layout,new Rect(x+66,37, 70,2),gold);}
   var routePanel=Box(layout,new Rect(556,112,560,82),new Color(.035f,.045f,.037f,.92f));routePanel.gameObject.AddComponent<BroadcastMiniFrame>();
   Glyph(layout,"入口声纹","cassette",new Rect(589,131,39,39),false);Glyph(layout,"终端","settings",new Rect(806,131,39,39),false);Glyph(layout,"收音","hand",new Rect(1030,131,39,39),false);
   Box(layout,new Rect(644,152,143,2),new Color(.30f,.78f,.68f));Box(layout,new Rect(865,152,143,2),new Color(.30f,.78f,.68f));
   route=Label(layout,"A 主干",new Rect(656,164,340,22),15,gold);route.alignment=TextAnchor.MiddleCenter;
   var map=R(layout,"地图框",1262,31,384,281);map.gameObject.AddComponent<BroadcastMiniFrame>();
   Label(map,"地图",new Rect(20,13,150,28),22,gold);mapFloor=Label(map,"地面",new Rect(223,16,90,24),16,ivory);
   var viewport=R(map,"地图裁切",13,48,358,183);viewport.gameObject.AddComponent<RectMask2D>();var mv=R(viewport,"实时地图",0,0,358,183).gameObject.AddComponent<BroadcastMapView>();mv.Chapter=chapter;mv.Mini=true;
   TextButton(map,"HUD地图","M 展开",new Rect(14,241,97,29),()=>Open("map"));TextButton(map,"HUD背包","I 背包",new Rect(128,241, 90,29),()=>Open("inventory"));TextButton(map,"HUD暂停","Esc 暂停",new Rect(247,241,121,29),()=>Open("pause"));
   int recorderStart=layout.childCount;
   var device=Resources.Load<Texture2D>("ArchiveUI/V35_Recorder");Art(layout,"收音设备美术",new Rect(443,571,791,240),device,new Rect(0,0,device?device.width:1,device?device.height:1));
   settings=Label(layout,"",new Rect(650,616,367,27),18,ivory);settings.alignment=TextAnchor.MiddleCenter;
   wave=R(layout,"真实采样波形",638,651,392,76).gameObject.AddComponent<ArchiveCraftWave>();wave.color=new Color(.30f,.88f,.76f);wave.raycastTarget=false;
   meter=Box(layout,new Rect(639,730,0,2),new Color(.28f,.85f,.75f));
   TextButton(layout,"HUD线路A","",new Rect(490,638,109,104),()=>SetRoute(0));TextButton(layout,"HUD线路B","",new Rect(1069,638,109,104),()=>SetRoute(1));
   Label(layout,"A 路",new Rect(527,618,70,27),21,ivory);Label(layout,"B 路",new Rect(1102,618,70,27),21,ivory);
   var hold=TextButton(layout,"HUD录音","按住 E 录音",new Rect(708,739,248,34),()=>{});hold.gameObject.AddComponent<ArchiveHudHold>();recordText=hold.GetComponentInChildren<Text>();
   auditionText=TextButton(layout,"HUD试听","Q 试听",new Rect(475,783,102,24),()=>chapter.TrySampleNearest()).GetComponentInChildren<Text>();TextButton(layout,"HUD节奏","Z 节奏",new Rect(610,783,107,24),()=>chapter.CycleSound(true));TextButton(layout,"HUD强度","X 强度",new Rect(990,783,113,24),()=>chapter.CycleSound(false));
   int recorderEnd=layout.childCount;
   var recorder=R(layout,"紧凑录音机",266,385,1672,941);
   for(int i=recorderStart;i<recorderEnd;i++)layout.GetChild(recorderStart).SetParent(recorder,false);
   recorder.localScale=Vector3.one*.68f;
   var actions=Box(layout,new Rect(1262,697,384,213),new Color(.025f,.03f,.025f,.82f));
   health=Label(actions.transform,"生命 100",new Rect(18,13,123,29),21,ivory);Box(actions.transform,new Rect(141, 20,219,12),new Color(.20f,.12f,.09f));hp=Box(actions.transform,new Rect(143,22,215,8),new Color(.78f,.28f,.18f));
   Box(actions.transform,new Rect(18,53,344,1),gold);
   skills[0]=IconButton(actions.transform,"HUD隐身","cloak",new Rect(20,76, 70,70),()=>{if(chapter.Survival)chapter.Survival.UseActiveSkill(0);});
   skills[1]=IconButton(actions.transform,"HUD干扰","wave",new Rect(115,76,70,70),()=>{if(chapter.Survival)chapter.Survival.UseActiveSkill(1);});
   IconButton(actions.transform,"HUD物品","bag",new Rect(211,81, 60,60),()=>Open("inventory"));IconButton(actions.transform,"HUD视角","portrait",new Rect(301, 80,60,60),()=>{var view=Camera.main?Camera.main.GetComponent<ArchivePlayerView>():null;if(view)view.Toggle();});
   skillLabels[0]=Label(actions.transform,"主动一 F",new Rect(18,155,94,26),15,ivory);skillLabels[1]=Label(actions.transform,"主动二 R",new Rect(112,155,94,26),15,ivory);Label(actions.transform,"背包 I",new Rect(212,155,80,26),17,ivory);Label(actions.transform,"视角 V",new Rect(302,155,80,26),17,ivory);
   for(int i=0;i<2;i++)timers[i]=Label(actions.transform,"",new Rect(33+i*95,182,68,22),14,gold);
   meleeText=TextButton(layout,"HUD近战","鼠标左键 · 近战",new Rect(1262,915,384,24),()=>{if(chapter.Survival)chapter.Survival.Melee();}).GetComponentInChildren<Text>();
   context=Label(layout,"",new Rect(44,214,313,65),18,ivory);context.alignment=TextAnchor.UpperLeft;
   var notice=R(layout,"短时提示",32,290,337,100);Art(notice,"提示纸面",new Rect(0,0,337,100),paper,new Rect(0,0,paper?paper.width:1,paper?paper.height:1));toast=Label(notice,"",new Rect(28,17,285,70),17,ink);toast.alignment=TextAnchor.MiddleLeft;toastGroup=notice.gameObject.AddComponent<CanvasGroup>();toastGroup.blocksRaycasts=false;
   Glyph(layout,"准星","reticle",new Rect(830,463,12,12),false);ArchiveReferenceHud.SetPointerMode(false);
  }
  void SetRoute(int value){if(chapter.BroadcastRoute!=value)chapter.ToggleBroadcastRoute();}
  void Open(string page){ArchiveReferenceHud.InteractHeld=false;owner.Pause(true);owner.Show(page);}
  RectTransform R(Transform parent,string name,float x,float y,float w,float h){var r=new GameObject(name,typeof(RectTransform)).GetComponent<RectTransform>();r.SetParent(parent,false);r.anchorMin=r.anchorMax=new Vector2(0,1);r.pivot=new Vector2(0,1);r.anchoredPosition=new Vector2(x,-y);r.sizeDelta=new Vector2(w,h);return r;}
  Image Box(Transform p,Rect b,Color c){var im=R(p,"面板",b.x,b.y,b.width,b.height).gameObject.AddComponent<Image>();im.color=c;im.raycastTarget=false;return im;}
  Image Art(Transform p,string name,Rect b,Texture2D texture,Rect crop){var im=Box(p,b,Color.white);im.name=name;if(texture){var s=Sprite.Create(texture,new Rect(crop.x,texture.height-crop.y-crop.height,crop.width,crop.height),new Vector2(.5f,.5f));sprites.Add(s);im.sprite=s;}else im.color=Color.clear;return im;}
  Text Label(Transform p,string value,Rect b,int size,Color c){var t=R(p,value,b.x,b.y,b.width,b.height).gameObject.AddComponent<Text>();t.text=value;t.font=font;t.fontSize=size;t.color=c;t.raycastTarget=false;t.verticalOverflow=VerticalWrapMode.Truncate;return t;}
  ArchiveHudGlyph Glyph(Transform p,string name,string kind,Rect b,bool disc){var g=R(p,name,b.x,b.y,b.width,b.height).gameObject.AddComponent<ArchiveHudGlyph>();g.kind=kind;g.disc=disc;g.color=ivory;g.raycastTarget=false;return g;}
  Button TextButton(Transform p,string id,string caption,Rect b,Action action){var g=Box(p,b,new Color(1,1,1,.001f));g.name=id;g.raycastTarget=true;var button=g.gameObject.AddComponent<Button>();button.targetGraphic=g;button.onClick.AddListener(()=>action());var t=Label(g.transform,caption,new Rect(0,0,b.width,b.height),18,ivory);t.alignment=TextAnchor.MiddleCenter;return button;}
  ArchiveHudGlyph IconButton(Transform p,string id,string kind,Rect b,Action action){var g=Glyph(p,id,kind,b,true);g.raycastTarget=true;var button=g.gameObject.AddComponent<Button>();button.targetGraphic=g;button.onClick.AddListener(()=>action());return g;}
  void Update(){
   if(!chapter||!owner||!layout)return;var rect=((RectTransform)transform).rect;layout.localScale=Vector3.one*Mathf.Min(rect.width/1672,rect.height/941);
   if(owner.Paused)return;if(Input.GetKeyDown(KeyCode.Tab))ArchiveReferenceHud.SetPointerMode(!ArchiveReferenceHud.PointerMode);
   string[] names={"调查","配置","录音","撤离"};for(int i=0;i<4;i++){bool active=chapter.CurrentPhase==names[i];phases[i].color=active?gold:ivory*.65f;phaseIcons[i].color=active?gold:ivory*.65f;phaseIcons[i].selected=active;phaseIcons[i].SetVerticesDirty();}
   int count=0;int mask=chapter.Survey?chapter.Survey.FoundMask:0;for(int i=0;i<3;i++)if((mask&(1<<i))!=0)count++;
   if((mask&8)!=0)count++;
   clues.text="线索 "+count+" / 4   归档 "+chapter.SolvedCountPublic+" / 3";
   objective.text=chapter.SolvedCountPublic==3?"乘升降台回地面 · 准备撤离":chapter.SampleMask==0?"调查记录，寻找广播声纹":"配置线路并复原广播声纹";
   settings.text="频段 "+chapter.SelectedBand+"  /  "+AcousticRecipe.Rhythms[chapter.SelectedRhythm]+"  /  "+AcousticRecipe.Intensities[chapter.SelectedIntensity-1];
   string sampleKey=ArchiveBindings.Label("sample"),interactKey=ArchiveBindings.Label("interact");
   auditionText.text=sampleKey+(chapter.SendingFinale?" 发送":chapter.SendingDiversion?" 分流":" 试听");
   route.text=BroadcastRouting.RouteName(chapter.BroadcastRoute)+" · "+ArchiveBindings.Label("route")+" 切换";
   if(chapter.Diversion){var d=chapter.Diversion.State;if(d.Remaining>0)route.text+=" · 分流 "+Mathf.CeilToInt(d.Remaining)+"s";else if(d.Cooldown>0)route.text+=" · 冷却 "+Mathf.CeilToInt(d.Cooldown)+"s";}
   if(chapter.FinaleRemaining>0)route.text+=" · 接力 "+Mathf.CeilToInt(chapter.FinaleRemaining)+"s";
   mapFloor.text=BroadcastSurvey.Floor(chapter.PlayerPosition)==0?"地面":"中层 12 m";
   wave.enabled=owner.LiveOptions.rhythmAssist;wave.source=chapter.SamplePlayback;wave.SetVerticesDirty();meter.rectTransform.sizeDelta=new Vector2(392*chapter.Calibration01,2);
   context.text=ArchiveBindings.Instruction(chapter.AtExtraction?chapter.RecorderStatus:chapter.Survey&&chapter.Survey.Nearby>=0?chapter.Survey.Prompt:chapter.OptionalDevice&&chapter.OptionalDevice.Near?chapter.OptionalDevice.Prompt:chapter.Investigation&&!string.IsNullOrEmpty(chapter.Investigation.Prompt)?chapter.Investigation.Prompt:chapter.RecorderStatus);
   recordText.text=chapter.AtExtraction?(chapter.Extraction01>0?"撤离准备 "+Mathf.RoundToInt(chapter.Extraction01*100)+"%":interactKey+" 准备撤离"):chapter.Survey&&chapter.Survey.Nearby>=0?"按 "+interactKey+" 阅读记录":chapter.Calibration01>0?"录制 "+Mathf.RoundToInt(chapter.Calibration01*100)+"%":"按住 "+interactKey+" 录音";
   if(chapter.OptionalDevice&&chapter.OptionalDevice.Near)recordText.text=interactKey+" 设备声匣";
   else if(chapter.Investigation&&chapter.Investigation.AtCabinet&&!chapter.Investigation.Opened)recordText.text=interactKey+" 检查柜门";
   if(chapter.Survival){
    health.text="生命 "+chapter.Survival.Health;hp.rectTransform.sizeDelta=new Vector2(215*chapter.Survival.Health/100f,8);
    for(int i=0;i<2;i++){
     string id=chapter.Survival.ActiveSkillId(i);float cd=chapter.Survival.ActiveSkillCooldown(i),maximum=chapter.Survival.ActiveSkillMaximum(i);
     skillLabels[i].text=ArchiveV20Progression.SkillName(id)+" "+ArchiveBindings.Label(i==0?"active1":"active2");
     skills[i].kind=id=="cloak"?"cloak":id=="quiet"?"shoe":id=="parry"?"shield":id=="echo"?"portrait":id=="decoy"?"decoy":"wave";
     skills[i].cooldown=maximum>0?Mathf.Clamp01(cd/maximum):0;skills[i].SetVerticesDirty();
     timers[i].text=cd>0?Mathf.CeilToInt(cd)+" 秒":"就绪";
    }
   }
   if(chapter.Survival)meleeText.text=chapter.Survival.MeleeCooldown>0?"攻击恢复 "+chapter.Survival.MeleeCooldown.ToString("0.0")+"s":ArchiveLoadout.Name(chapter.Survival.CurrentWeapon)+" · "+ArchiveBindings.Label("attack")+"攻击 / "+ArchiveBindings.Label("switch")+"切换";
   string message=chapter.Survival&&!string.IsNullOrEmpty(chapter.Survival.CombatFeedback)?chapter.Survival.CombatFeedback:chapter.ContextFeedback;if(string.IsNullOrEmpty(message)&&chapter.Survival)message=chapter.Survival.Feedback;if(message!=previous){previous=message;toast.text=message;toastAt=Time.unscaledTime;}toastGroup.alpha=!owner.LiveOptions.subtitles||string.IsNullOrEmpty(message)?0:1-Mathf.Clamp01((Time.unscaledTime-toastAt-4)/.5f);
  }
  void OnDisable(){ArchiveReferenceHud.InteractHeld=false;}
  void OnDestroy(){foreach(var s in sprites)if(s)Destroy(s);}
 }
}
