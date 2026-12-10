using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
namespace SoundSmuggler {
 public sealed class ArchiveApprovedButton : MonoBehaviour,IPointerEnterHandler,IPointerExitHandler,ISelectHandler,IDeselectHandler {
  public Outline frame;
  bool hovered,focused;
  void Refresh(){var button=GetComponent<Button>();if(frame)frame.enabled=button&&button.IsInteractable()&&(hovered||focused);}
  public void OnPointerEnter(PointerEventData e){hovered=true;Refresh();}
  public void OnPointerExit(PointerEventData e){hovered=false;Refresh();}
  public void OnSelect(BaseEventData e){focused=true;Refresh();}
  public void OnDeselect(BaseEventData e){focused=false;Refresh();}
  void OnDisable(){hovered=focused=false;if(frame)frame.enabled=false;}
  void LateUpdate(){Refresh();}
 }
 public sealed partial class ArchiveFrontEnd {
  readonly List<Sprite> approvedSprites=new List<Sprite>();
  Transform approvedRoot,approvedModal;Texture2D approvedArt,approvedClean;Font approvedFont;
  Text approvedError,loadingStageLabel,loadingPercentLabel;Image loadingFill;
  readonly Image[] loadingMarkers=new Image[3];
  InputField approvedName;int approvedEmblem;string nameDraft="";
  readonly Color approvedInk=new Color(.12f,.085f,.042f),approvedGold=new Color(.90f,.78f,.54f);
  public float LoadingProgress {get;private set;}
  public string LoadingStage {get;private set;}="";
  string loadingTarget="",loadingError="";AsyncOperation loadOperation;
  public bool IsLoading=>loading;
  public bool ApprovedModalOpen=>approvedModal;
  void ClearApproved(){
   foreach(var s in approvedSprites)if(s)Destroy(s);approvedSprites.Clear();
   approvedRoot=null;approvedModal=null;approvedName=null;approvedError=null;loadingStageLabel=null;loadingPercentLabel=null;loadingFill=null;
  }
  Texture2D ApprovedTexture(string name,bool clean=false)=>Resources.Load<Texture2D>("ArchiveUI/V45_"+name+(clean?"Clean":""));
  Image ApprovedArt(Transform parent,string id,Texture2D tex,Rect dst,Rect src,bool hit=false,bool sliced=false,float border=24,bool carved=false){
   var go=Rect(id,parent,dst.x,dst.y,dst.width,dst.height).gameObject;
   Image image=carved?go.AddComponent<ArchiveCarvedButtonImage>():go.AddComponent<Image>();
   if(tex){
    var scale=new Vector2(tex.width/1672f,tex.height/941f);
    var crop=new Rect(src.x*scale.x,tex.height-src.yMax*scale.y,src.width*scale.x,src.height*scale.y);
    var sprite=Sprite.Create(tex,crop,new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect,sliced?new Vector4(border,border,border,border):Vector4.zero);
    image.sprite=sprite;approvedSprites.Add(sprite);if(sliced)image.type=Image.Type.Sliced;
   }
   image.raycastTarget=hit;return image;
  }
  Text ApprovedText(Transform parent,string id,string value,Rect box,int size,Color color,bool bold=false,TextAnchor alignment=TextAnchor.MiddleLeft){
   if(!approvedFont)approvedFont=Font.CreateDynamicFontFromOSFont(new[]{"KaiTi","STKaiti","SimSun","Microsoft YaHei"},28);
   var t=Label(parent,value,box.x,box.y,box.width,box.height,size,false,color);t.name=id;t.font=approvedFont;t.fontStyle=bold?FontStyle.Bold:FontStyle.Normal;t.alignment=alignment;
   return t;
  }
  Button ApprovedButton(string id,string label,Rect box,Action action,int size=28,float inset=0,bool enabled=true,Color? color=null){
   var image=ApprovedArt(approvedRoot,id,approvedClean,box,box,true);
   var b=SetupApprovedButton(image,action,enabled);
   ApprovedText(image.transform,"按钮文字",label,new Rect(inset,0,box.width-inset-8,box.height),size,color??approvedGold,false,TextAnchor.MiddleCenter);
   return b;
  }
  Button SetupApprovedButton(Image image,Action action,bool enabled=true){
   var b=image.gameObject.AddComponent<Button>();b.targetGraphic=image;b.interactable=enabled;
   var c=b.colors;c.normalColor=Color.white;c.highlightedColor=new Color(1.14f,1.1f,1.02f);c.pressedColor=new Color(.65f,.73f,.71f);c.selectedColor=c.highlightedColor;c.disabledColor=new Color(.48f,.48f,.48f);c.fadeDuration=.12f;b.colors=c;
   var outline=image.gameObject.AddComponent<Outline>();outline.effectColor=new Color(.25f,.88f,.80f,.65f);outline.effectDistance=new Vector2(1,-1);outline.enabled=false;
   image.gameObject.AddComponent<ArchiveApprovedButton>().frame=outline;
   b.onClick.AddListener(()=>{SettingsSound();action();});return b;
  }
  void ApprovedPatch(Rect r){ApprovedArt(approvedRoot,"连续清洁底纸",approvedClean,r,r);}
  void BuildPolishedPage(string page){
   string name=page=="profile"?"Profile":page=="lobby"?"Lobby":page=="pause"?"Pause":"Loading";
   approvedArt=ApprovedTexture(name);approvedClean=ApprovedTexture(name,true);
   approvedRoot=Rect("V45_"+name,root,0,0,1672,941);approvedRoot.localScale=new Vector3(1600f/1672,900f/941,1);
   if(!approvedArt||!approvedClean){Label(root,"界面资源缺失，请检查游戏包",180,180,1100,100);return;}
   var canvasRect=canvas.GetComponent<RectTransform>().rect;
   float w=canvasRect.width*1672/1600,h=canvasRect.height*941/900;
   var outer=Rect("全屏环境延展",approvedRoot,(1672-w)/2,(941-h)/2,w,h).gameObject.AddComponent<RawImage>();
   outer.texture=approvedArt;outer.raycastTarget=false;
   float ratio=w/h,source=1672f/941;outer.uvRect=ratio>source?new Rect(0,(1-source/ratio)/2,1,source/ratio):new Rect((1-ratio/source)/2,0,ratio/source,1);
   ApprovedArt(approvedRoot,"原稿装饰层",approvedArt,new Rect(0,0,1672,941),new Rect(0,0,1672,941));
   if(page=="profile")ApprovedProfile();else if(page=="lobby")ApprovedLobby();else if(page=="pause")ApprovedPause();else ApprovedLoading();
  }
  void ApprovedProfile(){
   ApprovedPatch(new Rect(905,158,690,728));
   ApprovedText(approvedRoot,"档案名称","档案名称",new Rect(947,194,440,48),34,approvedInk,true);
   ApprovedText(approvedRoot,"纹章标题","档案纹章",new Rect(947,357,430,48),34,approvedInk,true);
   var field=Rect("档案名输入",approvedRoot,952,258,605,57).gameObject.AddComponent<Image>();field.color=new Color(1,1,1,.001f);
   approvedName=field.gameObject.AddComponent<InputField>();approvedName.lineType=InputField.LineType.SingleLine;
   approvedName.textComponent=ApprovedText(field.transform,"输入文字","",new Rect(18,2,568,51),27,approvedInk);
   approvedName.placeholder=ApprovedText(field.transform,"输入提示","请输入称呼",new Rect(18,2,560,51),27,new Color(.46f,.40f,.31f));
   approvedName.caretColor=new Color(.10f,.56f,.58f);approvedName.customCaretColor=true;
   approvedName.SetTextWithoutNotify(nameDraft);approvedName.onValueChanged.AddListener(v=>{nameDraft=v;if(approvedError)approvedError.text=ArchiveProfiles.ValidateName(v,out var e)?"1—12个字符 · 本机独立保存":e;});
   approvedName.onEndEdit.AddListener(v=>{if(approvedError)approvedError.text=ArchiveProfiles.ValidateName(v,out var e)?"1—12个字符 · 本机独立保存":e;});
   approvedError=ApprovedText(approvedRoot,"档案输入反馈","1—12个字符 · 本机独立保存",new Rect(950,316,610,27),18,new Color(.43f,.28f,.15f));
   for(int i=0;i<3;i++){
    int n=i;var r=new Rect(982+i*188,410,160,170);
    var im=ApprovedArt(approvedRoot,"纹章"+i,approvedClean,r,r,true);SetupApprovedButton(im,()=>{approvedEmblem=n;Show("profile");});
    ApprovedText(im.transform,"纹章名",new[]{"云鹤","山兽","青竹"}[i],new Rect(10,139,140,29),23,approvedInk,false,TextAnchor.MiddleCenter);
    if(i==approvedEmblem){var edge=im.GetComponent<Outline>();edge.effectDistance=new Vector2(2,-2);edge.enabled=true;Destroy(im.GetComponent<ArchiveApprovedButton>());}
   }
   ApprovedButton("建立档案","建立档案",new Rect(1039,607,422,99),()=>{
    if(!ArchiveProfiles.Create(approvedName.text,approvedEmblem,out var error)){approvedError.text=error;return;}
    profile=ArchiveProfiles.Current.name;guest=false;nameDraft="";ApplyV20Options();BeginOpeningCinematic();
   },40,0,true,new Color(.96f,.93f,.83f));
   ApprovedButton("访客试玩","访客试玩",new Rect(1116,716,263,66),StartApprovedGuest,30);
   ApprovedButton("已有档案","已有档案",new Rect(921,808,195,61),ApprovedProfiles,25,40);
   ApprovedButton("设置","设置",new Rect(1388,808,198,61),()=>Settings("profile"),27,52);
   ApprovedText(approvedRoot,"本机说明","本机保存 · 无需联网",new Rect(1128,795,274,31),22,approvedInk,false,TextAnchor.MiddleCenter);
   ApprovedText(approvedRoot,"访客说明","访客进度不保存",new Rect(1128,829,274,28),19,new Color(.45f,.39f,.29f),false,TextAnchor.MiddleCenter);
  }
  void StartApprovedGuest(){
   guest=true;sessionScene="";Array.Clear(sessionMasks,0,sessionMasks.Length);Array.Clear(sessionSamples,0,sessionSamples.Length);ArchiveV20Progression.ResetGuest();ApplyV20Options();Show("lobby");
  }
  void ApprovedProfiles(){
   ShowProfileChooser();
  }
  string ResumeScene=>guest?sessionScene:PlayerPrefs.GetString(Key("scene"),"");
  static string ApprovedSceneName(string scene)=>scene=="ZhouChapter01"?"周代 · 庭前初声":scene=="BroadcastSpine"?"现代 · 广播脊柱":scene=="SilentTenement"?"现代 · 寂静公寓":scene=="UnheardMuseum"?"现代 · 无声博物馆":scene=="ArchiveTutorial"?"教学 · 初次采样":"声音档案馆";
  int SceneNumber(string scene)=>scene=="SilentTenement"?1:scene=="BroadcastSpine"?2:scene=="UnheardMuseum"?3:4;
  void ApprovedLobby(){
   ApprovedPatch(new Rect(1065,143,540,270));
   ApprovedPatch(new Rect(1250,23,214,60));ApprovedPatch(new Rect(1547,24,71,46));
   ApprovedText(approvedRoot,"档案状态",(guest?"访客":profile)+" · 等级 "+Ledger.Level,new Rect(1255,25,233,37),23,approvedGold);
   ApprovedText(approvedRoot,"真实金币",Ledger.Coins.ToString(),new Rect(1547,27,70,33),25,approvedGold,false,TextAnchor.MiddleCenter);
   var xp=Rect("真实等级进度",approvedRoot,1261,65,225*Mathf.Clamp01((float)Ledger.LevelXP/Ledger.NextLevelXP),8).gameObject.AddComponent<Image>();xp.color=new Color(.22f,.64f,.60f);xp.raycastTarget=false;
   string scene=ResumeScene;bool saved=HasResume,settled=ResumeSettled;
   ApprovedText(approvedRoot,"大厅主标题",saved?"继续调查":settled?"调查已完成":"开始旅程",new Rect(1090,169,380,80),60,approvedInk,true);
   ApprovedText(approvedRoot,"大厅章节",saved||settled?ApprovedSceneName(scene):"建立你的声音收藏",new Rect(1090,268,495,44),32,approvedInk,true);
   string task=scene=="BroadcastSpine"?"任务：采样、分流、校准广播总线":scene=="SilentTenement"?"任务：调查公寓，复原三处声纹":scene=="UnheardMuseum"?"任务：复原藏品声纹并撤离":"建议先试玩，学习采样与校准";
   ApprovedText(approvedRoot,"大厅任务",settled?"本局已结算，可选择章节再次挑战":task,new Rect(1090,327,490,39),23,approvedInk);
   ApprovedText(approvedRoot,"大厅存档范围",saved?"已保存节点 "+CountMask(ReadMask(SceneNumber(scene)))+" / 3 · 从入口继续":settled?"奖励已入档 · 重玩不会重复结算本局":"教学不消耗金币，随时可以退出",new Rect(1090,368,490,33),23,approvedInk);
   var names=new[]{"角色档案","声音收藏","档案与等级","武器库","技能系统","守卫图谱","商城"};
   var pages=new[]{"characters","collection","progress","armory","skills","bestiary","shop"};
   var nav=Resources.Load<Texture2D>("CharacterArchive/LobbyNavigation");
   if(nav){
    var crop=new Rect(0,184,222,650);ApprovedArt(approvedRoot,"角色档案与大厅导航",nav,crop,crop);
    for(int i=0;i<names.Length;i++){int n=i;CharacterHotspot(approvedRoot,names[i],new Rect(16,207+i*87,184,79),()=>Show(pages[n]));}
    var shop=approvedRoot.Find("商城");
    if(shop){
     ApprovedArt(approvedRoot,"商城原木纹净字",nav,new Rect(82,734,103,39),new Rect(94,767,86,11));
     ApprovedText(approvedRoot,"商城入口题字","商城",new Rect(85,731,98,44),25,approvedGold,false,TextAnchor.MiddleCenter);
    }
   }else{
    for(int i=0;i<names.Length;i++){int n=i;ApprovedButton(names[i],names[i],new Rect(12,187+i*91,189,88),()=>Show(pages[n]),23,47);}
   }
   ApprovedButton("继续任务",saved?"继续任务":settled?"选择章节":"开始旅程",new Rect(1071,559,325,94),()=>{if(saved)Continue();else if(settled)Show("chapters");else Launch("ArchiveTutorial");},35,0,true,new Color(.97f,.94f,.85f));
   ApprovedButton("时代与章节","时代与章节",new Rect(1073,660,300,76),()=>Show("chapters"),29,71);
   ApprovedButton("教学试玩","教学试玩",new Rect(1390,660,208,76),()=>Launch("ArchiveTutorial"),25,55,true,approvedInk);
   ApprovedButton("设置","设置",new Rect(1101,810,150,66),()=>Settings("lobby"),23,47);
   ApprovedButton("切换档案","切换档案",new Rect(1266,810,169,66),()=>{nameDraft="";Show("profile");},23,45);
   ApprovedButton("退出游戏","退出游戏",new Rect(1450,810,177,66),ApprovedQuit,23,42);
  }
  static int CountMask(int mask){int n=0;for(int i=0;i<3;i++)if((mask&(1<<i))!=0)n++;return n;}
  void ApprovedPause(){
   ApprovedPatch(new Rect(242,191,763,606));
   var c=FindObjectOfType<ChapterExpedition>();
   ApprovedText(approvedRoot,"暂停章节",ApprovedSceneName(SceneManager.GetActiveScene().name),new Rect(284,215,687,60),40,approvedInk,true);
   ApprovedText(approvedRoot,"暂停说明","声音依旧流动，\n只是换了一种方式穿过这个时代。",new Rect(303,292,623,75),24,approvedInk);
   string[] lines={"当前阶段："+(c?c.CurrentPhase:"教学"),c?"主目标：复原现场声纹后撤离":"主目标：学习采样与校准",c?"已完成节点："+c.SolvedCountPublic+" / 3":"教学完成后开启时代探索","本局未结算 · 保存不会发放通关奖励","继续位置：章节入口（保留完成节点）"};
   for(int i=0;i<5;i++)ApprovedText(approvedRoot,"暂停状态"+i,lines[i],new Rect(356,394+i*50,618,40),i==3?21:23,approvedInk);
   var labels=new[]{ArchiveLoadout.Name(Ledger.Weapon),ArchiveV20Progression.SkillName(Ledger.ActiveSkill(0)),ArchiveV20Progression.SkillName(Ledger.ActiveSkill(1)),Ledger.IsEquipped("recorder_head")?"拾音头":"标准拾音",Ledger.IsEquipped("quiet_boots")?"隔振靴":"标准靴","医疗包\n"+Ledger.Medkits};
   for(int i=0;i<6;i++)ApprovedText(approvedRoot,"真实配装"+i,labels[i],new Rect(280+i*83,701,76,69),17,approvedInk,false,TextAnchor.MiddleCenter);
   string[] captions={"继续游戏","设置","操作说明","返回检查点","保存并返回大厅","退出游戏"};
   Action[] actions={Resume,()=>Settings("pause"),ApprovedHelp,()=>ApprovedDialog("返回章节入口？","保留已完成的校准节点与已采样声纹。\n未完成的录音会重置，角色从入口重新开始。\n当前不保存任意站立位置。",()=>{if(!SaveProgress()){ShowSaveFailure();return;}Launch(SceneManager.GetActiveScene().name);}),()=>ApprovedDialog("保存并返回大厅？","保存已完成节点和采样记录，不结算通关奖励。\n再次进入从章节入口继续，不是原地恢复。",ApprovedSaveHome),ApprovedQuit};
   float[] y={216,331,424,516,609,704};
   for(int i=0;i<6;i++)ApprovedButton(captions[i],captions[i],new Rect(1042,y[i],400,i==0?107:85),actions[i],i==4?29:34,86,true,i==0?new Color(.96f,.94f,.85f):approvedGold);
  }
  void ApprovedHelp(){var chapter=FindObjectOfType<ChapterExpedition>();bool benchmark=chapter&&chapter.chapter==2;ApprovedDialog("操作说明","WASD 移动 · 鼠标观察 · V 切换视角\nQ 采样/试听 · 按住 E 校准或现场交互\n1/2/3 或滚轮选频段 · Z 节奏 · X 强度 · B 线路\nF "+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(0))+" · R "+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(1))+"\n左键攻击 · T 切换近战/远程 · M 地图 · I 背包\n"+(benchmark?"本关仅使用已配置技能，C/G 额外快捷键已关闭。":"旧章节额外快捷键：C 隐身 · G 静步。")+"\nEsc 暂停；根据线索配置声纹后录音并撤离。");}
  void ApprovedQuit(){ShowExitChooser();}
  void ApprovedSaveHome(){try{if(!SaveProgress()){ShowSaveFailure();return;}StartCoroutine(ApprovedHome());}catch(Exception e){ApprovedDialog("保存失败","未离开当前任务。\n"+e.Message);}}
  System.Collections.IEnumerator ApprovedHome(){
   loading=true;loadingTarget="ArchiveMenu";LoadingProgress=0;LoadingStage="正在返回档案大厅";Show("loading");yield return null;
   var op=SceneManager.LoadSceneAsync("ArchiveMenu");
   while(!op.isDone){SetApprovedLoad(Mathf.Clamp01(op.progress/.9f),"正在返回档案大厅");yield return null;}
   loading=false;Pause(false);Show("lobby");
  }
  void ApprovedDialog(string title,string message,Action confirm=null){
   if(approvedModal){approvedModal.gameObject.SetActive(false);Destroy(approvedModal.gameObject);}
   var shade=Rect("V45确认弹窗",approvedRoot,0,0,1672,941).gameObject.AddComponent<Image>();shade.color=new Color(0,0,0,.72f);approvedModal=shade.transform;
   var frame=ApprovedArt(approvedModal,"连续弹窗纸框",ApprovedTexture("Pause",true),new Rect(390,177,900,620),new Rect(230,178,790,638),false,true);
   ApprovedArt(frame.transform,"纯纸正文层",ApprovedTexture("Pause",true),new Rect(25,25,850,570),new Rect(260,198,320,73));
   ApprovedText(frame.transform,"弹窗标题",title,new Rect(55,35,790,65),38,approvedInk,true);
   ApprovedText(frame.transform,"弹窗正文",message,new Rect(55,120,790,355),25,approvedInk,false,TextAnchor.UpperLeft);
   DialogButton("关闭确认",loadingError.Length>0?"返回大厅":"取消 / 返回",new Rect(466,694,275,64),CancelApprovedDialog);
   if(confirm!=null)DialogButton("确认操作","确认",new Rect(937,694,270,64),()=>{CloseApprovedDialog();confirm();});
   var close=GameObject.Find("关闭确认");if(close)EventSystem.current.SetSelectedGameObject(close);
  }
  void DialogButton(string id,string label,Rect r,Action action){
   var im=ApprovedArt(approvedModal,id,ApprovedTexture("Profile",true),r,new Rect(1116,716,263,66),true,true,24,true);
   SetupApprovedButton(im,action);ApprovedText(im.transform,"按钮文字",label,new Rect(15,0,r.width-30,r.height),25,approvedGold,false,TextAnchor.MiddleCenter);
  }
  void CloseApprovedDialog(){if(approvedModal){approvedModal.gameObject.SetActive(false);Destroy(approvedModal.gameObject);approvedModal=null;}}
  internal void CancelApprovedDialog(){if(CancelDeleteArchive())return;if(Page=="loading"&&loadingError.Length>0){ReturnFromLoadFailure();return;}CloseApprovedDialog();}
  void ReturnFromLoadFailure(){loadingError="";loading=false;CloseApprovedDialog();Pause(false);SceneManager.LoadScene("ArchiveMenu");}
  void ApprovedLoading(){
   ApprovedPatch(new Rect(410,583,815,249));
   ApprovedText(approvedRoot,"载入章节",ApprovedSceneName(loadingTarget),new Rect(492,586,718,78),50,approvedInk,true,TextAnchor.MiddleCenter);
   loadingStageLabel=ApprovedText(approvedRoot,"载入阶段",LoadingStage,new Rect(557,664,661,37),25,approvedInk,false,TextAnchor.MiddleCenter);
   loadingPercentLabel=ApprovedText(approvedRoot,"真实载入进度","资源载入 0%",new Rect(421,710,170,38),23,approvedInk);
   loadingFill=ApprovedArt(approvedRoot,"真实载入条",approvedArt,new Rect(629,718,523,20),new Rect(629,718,350,20));
   loadingFill.type=Image.Type.Filled;loadingFill.fillMethod=Image.FillMethod.Horizontal;loadingFill.fillAmount=LoadingProgress;
   string[] labels={"场景资源","存档与配装","即将进入"};
   for(int i=0;i<3;i++){
    ApprovedText(approvedRoot,"载入步骤"+i,labels[i],new Rect(574+i*219,789,165,33),22,approvedInk,false,TextAnchor.MiddleCenter);
    var node=Rect("载入阶段标记"+i,approvedRoot,640+i*219,769,14,14).gameObject.AddComponent<Image>();loadingMarkers[i]=node;node.raycastTarget=false;
   }
   SetApprovedLoad(LoadingProgress,LoadingStage);
   if(loadingError.Length>0)ApprovedDialog("加载未完成",loadingError,()=>Launch(loadingTarget));
  }
  void SetApprovedLoad(float value,string stage){
   LoadingProgress=Mathf.Clamp01(value);LoadingStage=stage;
   if(loadingFill)loadingFill.fillAmount=LoadingProgress;
   if(loadingStageLabel)loadingStageLabel.text=stage;
   if(loadingPercentLabel)loadingPercentLabel.text=(LoadingProgress<.9f?"资源载入 ":"准备进度 ")+Mathf.RoundToInt(LoadingProgress*100)+"%";
   float[] thresholds={.82f,.94f,1f};
   for(int i=0;i<loadingMarkers.Length;i++)if(loadingMarkers[i])loadingMarkers[i].color=LoadingProgress>=thresholds[i]?new Color(.20f,.53f,.48f):new Color(.38f,.32f,.24f);
  }
  void ApprovedLoadFailure(string message){
   loading=false;loadingError=message;Pause(true);Show("loading");
   var retry=GameObject.Find("确认操作");if(retry){var label=retry.GetComponentInChildren<Text>();if(label)label.text="重试加载";}
  }
 }
}
