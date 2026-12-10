using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;

namespace SoundSmuggler
{
    // One persistent navigation owner. Scene geometry and UI lifetimes are independent.
    public sealed partial class ArchiveFrontEnd : MonoBehaviour
    {
        public static ArchiveFrontEnd Instance;
        public static bool Active => Instance != null;
        public bool Paused { get; private set; }
        int resumedFrame=-10;
        public bool GameplayInputReady=>!Paused&&Time.frameCount>resumedFrame+1;
        internal string LoadFaultForTest="";
        public string Page { get; private set; }
        public string CurrentChapterId {get;private set;}="";
        public string CurrentRulesetId {get;private set;}="";
        public bool IsGuest { get { return guest; } }
        Canvas canvas;
        RectTransform root;
        Font bodyFont, titleFont;
        public Font InterfaceTitleFont=>titleFont;
        Material photoMaterial;
        Text goalText, detailText;
        Text tuningText;
        Text survivalText,skillsText;
        Text[] trackLabels, skillLabels;
        Image[] trackTabs;
        Image healthFill;
        ArchiveTrackIcon[] trackIcons;
        ArchiveFocusRing focusRing;
        string profile, notice = "", returnPage = "lobby";
        bool guest, loading, resultShown;
        int[] sessionMasks=new int[5],sessionSamples=new int[5];
        string sessionScene="";
        string settlementRunId="";
        AudioSource collectionPlayer;
        AudioClip collectionClip;
        readonly Color paper = new Color(.925f,.907f,.865f);
        readonly Color ink = new Color(.17f,.21f,.19f);
        readonly Color green = new Color(.31f,.39f,.34f);
        readonly Color red = new Color(.56f,.31f,.25f);
        string Key(string suffix) => "archive_v7_" + (guest ? "guest_session" : ArchiveProfiles.KeyScope) + "_" + suffix;
        public static void Ensure()
        {
            if (!Active) new GameObject("Archive navigation").AddComponent<ArchiveFrontEnd>();
        }
        void Awake()
        {
            if (Instance && Instance != this) { Destroy(gameObject); return; }
            Instance = this; DontDestroyOnLoad(gameObject);
            bodyFont = Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei UI","Microsoft YaHei","Arial"},24);
            titleFont = Font.CreateDynamicFontFromOSFont(new[]{"Source Han Serif SC","SimSun","Microsoft YaHei"},54);
            photoMaterial=new Material(Resources.Load<Shader>("ArchivePhoto"));
            collectionPlayer=gameObject.AddComponent<AudioSource>();collectionPlayer.volume=.6f;collectionPlayer.ignoreListenerPause=true;
            bool approvedUiTest=Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-approveduitest");
            if(approvedUiTest||Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-milestonetest"||a=="-sixpagesreview"||a=="-shopreview"))
                ArchiveProfiles.ConfigureForTests(System.IO.Path.Combine(System.IO.Path.GetTempPath(),"SS_UI_"+Guid.NewGuid().ToString("N")));
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-milestonereload")){
                string reloadRoot=System.IO.File.ReadAllText(System.IO.Path.Combine(Application.dataPath,"..","ChapterValidation","MilestoneProfileRoot.txt"));
                if(!reloadRoot.StartsWith(System.IO.Path.Combine(System.IO.Path.GetTempPath(),"SS_UI_"),StringComparison.OrdinalIgnoreCase))throw new InvalidOperationException("Not an isolated milestone profile");
                ArchiveProfiles.ConfigureForTests(reloadRoot);
                gameObject.AddComponent<ArchiveMilestoneReloadTest>();
            }
            ArchiveProfiles.Ensure();
            profile = ArchiveProfiles.Current!=null?ArchiveProfiles.Current.name:PlayerPrefs.GetString("archive_v7_profile","");
            ApplyV20Options();
            Application.runInBackground=true;
            SceneManager.sceneLoaded += Loaded;
            BuildCanvas(); Show("profile");
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivetest"))gameObject.AddComponent<ArchiveFlowTest>();
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-craftuitest"))gameObject.AddComponent<ArchiveCraftTest>();
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-catalogtest"))gameObject.AddComponent<ArchiveCatalogTest>();
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-settingstest"))gameObject.AddComponent<ArchiveSettingsTest>();
            if(approvedUiTest)gameObject.AddComponent<ArchiveApprovedTest>();
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivechapter1"||a=="-archivechapter2"||a=="-archivechapter3"||a=="-archivechapter9"||a=="-archivetutorialtest"||a=="-survivaltest"))StartCoroutine(StartChapterTest());
        }
        void OnDestroy() { SceneManager.sceneLoaded -= Loaded; ClearFaithfulPatches(); if(photoMaterial)Destroy(photoMaterial);if(collectionClip)Destroy(collectionClip);if(Instance==this)Instance=null; }
        IEnumerator StartChapterTest()
        {
            yield return null;guest=true;
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-milestonetest")){ArchiveProfiles.Create("公共系统里程碑",0,out var testError);guest=false;}
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-survivaltest")&&!Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivechapter2"||a=="-archivechapter3")){Launch("SilentTenement");yield break;}
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivetutorialtest")){Launch("ArchiveTutorial");yield break;}
            Launch(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivechapter1")?"SilentTenement":Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivechapter2")?"BroadcastSpine":Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivechapter9")?"BroadcastSpineFinale":"UnheardMuseum");
        }
        void BuildCanvas()
        {
            var go = new GameObject("Archive Canvas",typeof(Canvas),typeof(CanvasScaler),typeof(GraphicRaycaster));
            go.transform.SetParent(transform,false); canvas=go.GetComponent<Canvas>();
            canvas.renderMode=RenderMode.ScreenSpaceOverlay;canvas.sortingOrder=200;
            var sc=go.GetComponent<CanvasScaler>();sc.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
            sc.referenceResolution=new Vector2(1600,900);sc.screenMatchMode=CanvasScaler.ScreenMatchMode.Expand;
            root=new GameObject("Safe layout",typeof(RectTransform)).GetComponent<RectTransform>();root.SetParent(go.transform,false);
            root.anchorMin=root.anchorMax=new Vector2(.5f,.5f);root.sizeDelta=new Vector2(1600,900);
            EnsureEvents();
        }
        void EnsureEvents()
        {
            if(!FindObjectOfType<EventSystem>()){var es=new GameObject("Archive input",typeof(EventSystem),typeof(StandaloneInputModule));es.transform.SetParent(transform);}
        }
        void Loaded(Scene s, LoadSceneMode mode)
        {
            EnsureEvents();resultShown=false;
            ApplyV20Options();
            if(s.name=="ZhouChapter01")
            {
                if(!loading){Pause(false);if(canvas)canvas.gameObject.SetActive(false);}
                return;
            }
            if(s.name=="ArchiveMenu"){if(zhouPanelReturn!=null)CloseZhouPanel();if(canvas)canvas.gameObject.SetActive(true);Pause(false);Show("lobby");}
            else if(s.name=="ArchiveTutorial"||s.name=="SilentTenement"||s.name=="BroadcastSpine"||s.name=="BroadcastSpineFinale"||s.name=="UnheardMuseum")
            {
                if(loading)return;
                Pause(false);Show("hud");
            }
        }
        RectTransform Rect(string name,Transform parent,float x,float y,float w,float h)
        {
            var rt=new GameObject(name,typeof(RectTransform)).GetComponent<RectTransform>();rt.SetParent(parent,false);
            rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(0,1);rt.anchoredPosition=new Vector2(x,-y);rt.sizeDelta=new Vector2(w,h);return rt;
        }
        Image Panel(Transform parent,float x,float y,float w,float h,Color color)
        {var rt=Rect("Paper panel",parent,x,y,w,h);var im=rt.gameObject.AddComponent<ArchiveRoundedImage>();im.color=color;return im;}
        Text Label(Transform parent,string text,float x,float y,float w,float h,int size=24,bool title=false,Color? color=null)
        {
            var rt=Rect(text,parent,x,y,w,h);var t=rt.gameObject.AddComponent<Text>();t.font=title?titleFont:bodyFont;
            t.fontSize=size;t.color=color??ink;t.text=text;t.raycastTarget=false;t.horizontalOverflow=HorizontalWrapMode.Wrap;t.verticalOverflow=VerticalWrapMode.Truncate;return t;
        }
        Button Button(Transform parent,string name,float x,float y,float w,Action action,bool enabled=true)
        {
            var im=Rect(name,parent,x,y,w,54).gameObject.AddComponent<ArchiveButtonImage>();
            im.secondary=name.StartsWith("返回")||name.StartsWith("取消")||name=="切换档案";
            im.danger=name.Contains("退出")||name.Contains("清除");im.color=Color.white;
            var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.interactable=enabled;
            var colors=b.colors;colors.normalColor=Color.white;colors.highlightedColor=new Color(1.13f,1.11f,1.04f);
            colors.selectedColor=colors.highlightedColor;colors.pressedColor=new Color(.75f,.80f,.72f);colors.disabledColor=new Color(.53f,.55f,.51f,.65f);colors.fadeDuration=.12f;b.colors=colors;
            var caption=Label(im.transform,name,18,10,w-36,34,20,false,im.secondary?ink:paper);caption.alignment=TextAnchor.MiddleCenter;b.onClick.AddListener(()=>{SettingsSound();action();});
            return b;
        }
        void Backdrop()
        {
            var bg=Panel(root,-2400,-1400,6400,3700,paper);bg.raycastTarget=false;
              var tex=Resources.Load<Texture2D>("ArchiveUI/"+(Page=="profile"?"ProfileV9":Page=="chapters"?"ChapterDeskV9":"DeskV8"));
            if(tex)
            {
                var ri=Rect("Archival desk",root,0,0,1600,900).gameObject.AddComponent<RawImage>();ri.texture=tex;ri.raycastTarget=false;
                float target=1600f/900,ratio=(float)tex.width/tex.height;
                ri.uvRect=ratio>target?new UnityEngine.Rect((1-target/ratio)/2,0,target/ratio,1):new UnityEngine.Rect(0,(1-ratio/target)/2,1,ratio/target);
            }
        }
        public void Show(string page)
        {
            if(Page=="settings"&&page!="settings")LeaveCraftSettings();
            if(collectionPlayer&&page!="inventory"&&page!="collection")collectionPlayer.Stop();
            Page=page;
            ClearApproved();
            foreach(Transform c in root){c.gameObject.SetActive(false);Destroy(c.gameObject);}
            ClearFaithfulPatches();
            goalText=null;detailText=null;tuningText=null;trackIcons=null;focusRing=null;survivalText=null;skillsText=null;
            bool gameplay=page=="hud";
            root.anchorMin=gameplay?Vector2.zero:new Vector2(.5f,.5f);root.anchorMax=gameplay?Vector2.one:new Vector2(.5f,.5f);root.sizeDelta=gameplay?Vector2.zero:new Vector2(1600,900);root.anchoredPosition=Vector2.zero;
            Cursor.lockState=gameplay?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!gameplay;
            if(gameplay){BuildHud();return;}
            if(page=="opening-cg"){BuildOpeningCinematic();return;}
            if(page=="map"){var expedition=FindObjectOfType<ChapterExpedition>();if(expedition&&expedition.chapter==2){BuildCraftMap(expedition);return;}}
            if(page=="chapters"||page=="worlds"||page=="worldchapters"){BuildEraNavigationV19(page);return;}
            if(page=="profile"||page=="lobby"||page=="pause"||page=="loading"){BuildPolishedPage(page);return;}
            if(page=="characters"){BuildCharacterArchive();return;}
            if(BuildFaithfulSixPage(page))return;
            Backdrop();
            if(page=="bestiary"||page=="armory"||page=="skills"){BuildCatalogPage(page);return;}
            if(page=="settings"){BuildCraftSettings();return;}
            if(page=="collection"||page=="shop"||page=="progress") { BuildCraftPage(page);return; }
            if(page=="inventory"||page=="settings") { BuildV20Page(page);return; }
            if(page=="lobby")
            {
                var title=Label(root,"声音走私者",54,110,435,115,68,true);title.fontStyle=FontStyle.Bold;
                Label(root,"S O U N D   S M U G G L E R",67,211,400,36,15);
                string[] names={"继续游戏","教学试玩","时代与章节","声音收藏","档案与等级","商城","设置","退出游戏"};
                Action[] acts={Continue,()=>Launch("ArchiveTutorial"),()=>Show("chapters"),()=>Show("collection"),()=>Show("progress"),()=>Show("shop"),()=>Settings("lobby"),()=>Show("quit")};
                for(int i=0;i<names.Length;i++)
                {
                    var b=Button(root,names[i],58,267+i*55,345,acts[i],i!=0||HasResume);
                    var label=b.GetComponentInChildren<Text>();label.font=bodyFont;label.fontSize=23;label.alignment=TextAnchor.MiddleCenter;label.fontStyle=FontStyle.Normal;
                    if(i>0&&i<7){var skin=(ArchiveButtonImage)b.image;skin.secondary=true;label.color=ink;}
                    if(!b.interactable)label.color=new Color(.60f,.60f,.55f);
                }
                Panel(root,65,742,360,1,new Color(.36f,.34f,.28f,.35f)).raycastTarget=false;
                Label(root,(guest?"访客试玩":profile+" · 本地档案")+"\n"+(guest?"退出后不保留进度":"进度保存在这台电脑"),65,760,450,80,19);
                var p=ArchiveV20Progression.ForSession(guest);
                Panel(root,975,310,500,210,new Color(.12f,.17f,.14f,.77f)).raycastTarget=false;
                Label(root,"声音档案进度",1004,334,450,47,29,true,paper);
                Label(root,"等级 "+p.Level+"    经验 "+p.XP+"    金币 "+p.Coins+"\n周代歌曲 "+p.SongFragments("ZH",0)+" / 3  ·  后续章节制作中",1004,396,460,104,23,false,paper);
                // 现代篇旧版三章保留为可直接试玩入口，避免藏在多级章节页后找不到。
                Label(root,"现代篇 · 旧三章 + 第九章终局",1004,548,500,30,21,true,paper);
                Button(root,"第 1 章",975,590,125,()=>Launch("SilentTenement"));
                Button(root,"第 2 章",1110,590,125,()=>Launch("BroadcastSpine"));
                Button(root,"第 3 章",1245,590,125,()=>Launch("UnheardMuseum"));
                Button(root,"第九章终局",1380,590,130,()=>Launch("BroadcastSpineFinale"));
                Button(root,"守卫图谱",1004,665,142,()=>Show("bestiary"));
                Button(root,"武器库",1160,665,142,()=>Show("armory"));
                Button(root,"技能系统",1316,665,142,()=>Show("skills"));
                Button(root,"切换档案",1270,44,245,()=>Show("profile"));
                Label(root,notice,760,800,700,60,19,false,paper);return;
            }
            if(page=="chapters"){}
            else Panel(root,91,65,1416,770,new Color(.08f,.11f,.09f,.09f)).raycastTarget=false;
            var sheet=Panel(root,95,60,1410,770,page=="chapters"||page=="profile"?Color.clear:new Color(paper.r,paper.g,paper.b,.98f)).transform;
            Panel(sheet,45,98,95,3,red);
            if(page=="map"||page=="inventory")
            {
                var chapter=FindObjectOfType<ChapterExpedition>();
                Label(sheet,page=="map"?"章节地图":"声音背包",45,25,1000,65,43,true);
                if(!chapter)Label(sheet,"教学区暂不需要地图和声音背包。",65,170,1150,90,25);
                else if(page=="inventory")
                {
                    Label(sheet,"当前章节已采集的声音，可试听并用于干扰与诱饵。",65,130,1180,70,24);
                    for(int n=0;n<3;n++)
                    {
                        int index=n;bool found=(chapter.SampleMask&(1<<n))!=0;
                        Label(sheet,"声纹 0"+(n+1),65+n*420,240,365,65,35,true);
                        Label(sheet,found?AcousticRecipe.For(chapter.chapter,n).Description:"尚未采集",65+n*420,330,365,90,24);
                        Button(sheet,"试听声纹 "+(n+1),65+n*420,450,365,()=>PlayCollection(chapter.chapter,index),found);
                    }
                }
                else
                {
                    BuildBroadcastMap(sheet,chapter);
                }
                Button(sheet,"返回游戏",65,675,380,Resume);return;
            }
            if(page=="defeat")
            {
                Label(sheet,"声迹被截获",65,45,1100,75,43,true);
                Label(sheet,"生命已耗尽。重试会清除本章校准进度，保留声音收藏。\n利用静默隐身避开攻击，或先用回声诱饵引开巡听者。",65,210,1180,160,27);
                Button(sheet,"重新开始",65,475,560,RestartChapter);Button(sheet,"返回大厅",675,475,560,GoHome);return;
            }
            if(page=="profile")
            {
                Label(sheet,"建立声音档案",65,128,640,65,43,true);
                Label(sheet,"保存在这台电脑，无需联网或密码",65,213,600,40,21);
                Label(sheet,"玩家代号",65,310,560,40,23);
                var field=Panel(sheet,65,358,550,65,new Color(.97f,.95f,.90f,.76f));
                var input=field.gameObject.AddComponent<InputField>();input.textComponent=Label(field.transform,"",18,14,514,45,26);input.characterLimit=16;input.text=profile;
                var error=Label(sheet,"最多 16 字",65,438,580,48,19,false,red);
                Button(sheet,"保存档案并进入",65,506,550,()=>{
                    string value=input.text.Trim();if(value.Length==0){error.text="请输入代号，或者选择访客试玩。";return;}
                    profile=value;guest=false;PlayerPrefs.SetString("archive_v7_profile",profile);PlayerPrefs.Save();ApplyV20Options();Show("lobby");});
                Button(sheet,"访客试玩",65,578,264,()=>{guest=true;ApplyV20Options();Show("lobby");});
                Button(sheet,"退出游戏",351,578,264,()=>Show("quit"));
                Label(sheet,"一个本地存档槽；修改代号不删除进度。\n访客退出后不保留进度。",65,660,640,65,18);return;
            }
            if(page=="chapters")
            {
                Label(sheet,"章节选择",45,25,950,65,45,true,paper);
                string[] titles={"寂静公寓","广播脊柱","无声博物馆"};
                for(int i=0;i<3;i++)
                {
                    int n=i;var card=Panel(sheet,40+i*345,165+(i==1?8:0),305,450,Color.clear).transform;
                    card.localRotation=Quaternion.Euler(0,0,i==0?1.2f:i==1?-.6f:-1.3f);
                    var folder=Resources.Load<Texture2D>("ArchiveUI/Folder");
                    if(folder){var f=Rect("Layered archival folder",card,-10,-30,325,510).gameObject.AddComponent<RawImage>();f.texture=folder;f.raycastTarget=false;f.color=new Color(.99f,1,1);}
                    else Panel(card,0,0,420,450,new Color(.85f,.82f,.74f));
                    Label(card,"0"+(i+1),30,20,130,70,56,true,red);
                    var tex=Resources.Load<Texture2D>("ArchiveUI/ChapterPhotosV8");
                    if(tex){var pic=Rect("Chapter artwork",card,24,91,260,225).gameObject.AddComponent<RawImage>();pic.texture=tex;pic.uvRect=new UnityEngine.Rect(i/3f,0,1/3f,1);pic.raycastTarget=false;}
                    var ct=Label(card,titles[i],24,339,280,50,32,true);ct.fontStyle=FontStyle.Bold;
                    Label(card,SavedDone(i+1)?"已完成 · 可重新探索":"进入声音档案",24,396,280,42,17);
                    var book=card.gameObject.AddComponent<Button>();book.targetGraphic=card.GetComponent<Image>();book.onClick.AddListener(()=>Launch(n==0?"SilentTenement":n==1?"BroadcastSpine":"UnheardMuseum"));card.gameObject.name="打开章节书本 "+(i+1);
                    var bookHover=card.gameObject.AddComponent<ArchiveCardHover>();bookHover.card=(RectTransform)card;
                    var enter=Button(sheet,"进入第"+(i+1)+"章",45+i*345,650,295,()=>Launch(n==0?"SilentTenement":n==1?"BroadcastSpine":"UnheardMuseum"));
                    var enterText=enter.GetComponentInChildren<Text>();enterText.alignment=TextAnchor.MiddleCenter;enterText.rectTransform.anchoredPosition=new Vector2(15,-8);
                    var hover=enter.gameObject.AddComponent<ArchiveCardHover>();hover.card=card as RectTransform;
                }
                var teaching=Panel(sheet,1110,220,230,345,Color.clear).transform;
                var tf=Resources.Load<Texture2D>("ArchiveUI/Folder");if(tf){var im=Rect("Practice note",teaching,0,0,230,345).gameObject.AddComponent<RawImage>();im.texture=tf;im.raycastTarget=false;}
                Label(teaching,"教学",28,42,180,60,34,true);
                Label(teaching,"捕获与试听\n节奏与强度\n完成第一次校准",28,145,180,120,21,true);
                Button(sheet,"先玩教学",1110,585,230,()=>Launch("ArchiveTutorial"));
                Button(sheet,"返回大厅",45,710,235,()=>Show("lobby"));
                Label(sheet,"章节封面为美术插画",1040,720,325,40,16,false,paper);return;
            }
            string heading=page=="pause"?"暂停":page=="settings"?"设置":page=="quit"?"退出游戏？":page=="result"?"档案已归位":page=="loading"?"正在打开档案":page=="collection"?"声音收藏":"操作帮助";
            Label(sheet,heading,45,25,1250,65,45,true);
            if(page=="loading"){detailText=Label(sheet,"加载场景资源，请稍候…",65,165,1180,160,27);return;}
            if(page=="pause")
            {
                string[] ns={"继续游戏","重试本章","操作帮助","设置","保存并返回大厅","退出游戏"};
                Action[] ac={Resume,()=>Show("retry"),()=>Show("help"),()=>Settings("pause"),GoHome,()=>Show("quit")};
                for(int i=0;i<ns.Length;i++)Button(sheet,ns[i],65,140+i*88,620,ac[i]);
                Label(sheet,"存档范围\n\n章节进度与已完成节点。\n继续时从章节入口恢复，\n不保存任意站立位置。",790,165,540,310,24);
            }
            else if(page=="settings")
            {
                Label(sheet,"主音量",65,145,400,45);
                var val=Label(sheet,Mathf.RoundToInt(AudioListener.volume*100)+"%",1100,145,150,45);
                var track=Panel(sheet,65,215,1100,28,new Color(.72f,.69f,.61f));
                var slider=track.gameObject.AddComponent<Slider>();slider.minValue=0;slider.maxValue=1;
                var handle=Panel(track.transform,0,-8,28,44,green);slider.handleRect=handle.rectTransform;slider.targetGraphic=handle;
                slider.value=AudioListener.volume;slider.onValueChanged.AddListener(v=>{AudioListener.volume=v;val.text=Mathf.RoundToInt(v*100)+"%";PlayerPrefs.SetFloat("archive_v7_volume",v);});
                Button(sheet,Screen.fullScreen?"切换为窗口模式":"切换为全屏模式",65,320,620,()=>{Screen.fullScreen=!Screen.fullScreen;});
                Label(sheet,"界面随窗口缩放。Esc 暂停；WASD 移动；鼠标观察。\n声音规则同步以文字提示，不依赖颜色独自传达。",65,430,1200,130,24);
                Button(sheet,"保存并返回",65,655,620,()=>{PlayerPrefs.Save();Show(returnPage);});
            }
            else if(page=="quit")
            {
                Label(sheet,guest?"访客进度不会保存。确定退出？":"退出前将保存章节进度。",65,160,1180,85,29);
                Label(sheet,"保存范围：已完成节点和章节入口；不是任意位置快照。",65,260,1180,65,22);
                Button(sheet,"取消",65,460,520,()=>Show(Paused?"pause":profile.Length>0||guest?"lobby":"profile"));
                Button(sheet,"确认退出游戏",640,460,620,()=>{if(!SaveProgress()){ShowSaveFailure();return;}PlayerPrefs.Save();Application.Quit();});
            }
            else if(page=="collection")
            {
                for(int c=1;c<=3;c++)
                {
                    Label(sheet,c==1?"寂静公寓":c==2?"广播脊柱":"无声博物馆",65,120+(c-1)*165,1180,50,30,true);
                    for(int n=0;n<3;n++)
                    {
                        int ch=c,index=n;bool found=(ReadSamples(c)&(1<<n))!=0;
                        Button(sheet,found?"试听声纹 0"+(n+1):"尚未采集",65+n*425,175+(c-1)*165,385,()=>PlayCollection(ch,index),found);
                        Label(sheet,found?AcousticRecipe.For(c,n).Description:"在章节终端按 Q 采样后解锁",65+n*425,236+(c-1)*165,395,46,18);
                    }
                }
                Button(sheet,"返回大厅",65,655,620,()=>Show("lobby"));
            }
            else if(page=="retry")
            {
                Label(sheet,"重新开始本章？",65,150,1200,90,38,true);
                Label(sheet,"将清除本章的校准进度；已采集的声音收藏保留。",65,270,1200,90,26);
                Button(sheet,"取消",65,475,520,()=>Show("pause"));
                Button(sheet,"重新开始",640,475,620,RestartChapter);
            }
            else if(page=="result")
            {
                Label(sheet,notice,65,160,1200,140,30,true);
                Button(sheet,"返回大厅",65,465,620,GoHome);
                Button(sheet,"再玩一次",65,555,620,RestartChapter);
            }
            else
            {
                Label(sheet,"WASD  移动     鼠标  观察\n1 / 2 / 3  切换声轨频段\nQ  采样试听     Z  切换节奏     X  切换强度\nE  靠近后捕获或按住校准     Esc  暂停\n\n先按 Q 听取并记录目标，再匹配频段、节奏与强度。\n错误配置会增加干扰，松开按键即可冷却。\n广播脊柱：在升降台按 E；全部完成后返回出口。",65,150,1240,440,25);
                Button(sheet,"返回暂停菜单",65,655,620,()=>Show("pause"));
            }
        }
        void Stamp(Transform parent,float x,float y,float size,string text)
        {
            var rt=Rect("Archive seal",parent,x,y,size,size);rt.localRotation=Quaternion.Euler(0,0,-13);
            var graphic=rt.gameObject.AddComponent<ArchiveDecoration>();graphic.stamp=true;graphic.color=new Color(.55f,.22f,.17f,.74f);graphic.raycastTarget=false;
            var t=Label(rt,text,0,size*.17f,size,size*.7f,(int)(size*.23f),true,red);t.alignment=TextAnchor.MiddleCenter;t.fontStyle=FontStyle.Bold;
        }
        void BuildHud()
        {
            trackTabs=null;trackLabels=null;skillLabels=null;healthFill=null;
            var hud=new GameObject("Reference HUD V11",typeof(RectTransform)).GetComponent<RectTransform>();
            hud.SetParent(root,false);hud.anchorMin=Vector2.zero;hud.anchorMax=Vector2.one;hud.offsetMin=hud.offsetMax=Vector2.zero;
            hud.gameObject.AddComponent<ArchiveReferenceHud>().Initialize(this,bodyFont);
        }
        void BuildLegacyHud()
        {
            focusRing=Rect("Calibration focus",root,766,416,68,68).gameObject.AddComponent<ArchiveFocusRing>();
            focusRing.color=paper;focusRing.raycastTarget=false;
            var focusShadow=focusRing.gameObject.AddComponent<Shadow>();focusShadow.effectColor=new Color(0,0,0,.8f);focusShadow.effectDistance=new Vector2(1,-1);
            Label(root,"当前目标",48,32,700,25,15,false,new Color(.72f,.76f,.68f));
            goalText=Label(root,"正在整理档案…",48,64,970,62,25,true,paper);
            goalText.gameObject.AddComponent<Shadow>().effectColor=new Color(0,0,0,.8f);
            var dock=Panel(root,40,698,958,164,new Color(.055f,.075f,.065f,.90f));
            ((ArchiveRoundedImage)dock).radius=14;dock.raycastTarget=false;
            Panel(root,62,715,3,44,new Color(.68f,.59f,.39f)).raycastTarget=false;
            detailText=Label(root,"",80,712,890,54,17,false,paper);
            detailText.gameObject.AddComponent<ArchiveTransientHint>();
            detailText.gameObject.AddComponent<Shadow>().effectColor=new Color(0,0,0,.9f);
            tuningText=Label(root,"",333,808,205,48,17,false,paper);
            tuningText.gameObject.AddComponent<Shadow>().effectColor=Color.black;
            survivalText=Label(root,"",1190,107,362,55,18,false,paper);survivalText.alignment=TextAnchor.UpperRight;survivalText.gameObject.AddComponent<Shadow>();
            Panel(root,1302,172,250,3,new Color(.22f,.26f,.22f,.8f)).raycastTarget=false;
            healthFill=Panel(root,1302,172,250,3,new Color(.70f,.77f,.62f));healthFill.raycastTarget=false;
            Label(root,"声轨选择",64,776,220,22,14,false,new Color(.64f,.69f,.60f));
            Label(root,"声音调制",333,776,200,22,14,false,new Color(.64f,.69f,.60f));
            Label(root,"声音技能",567,776,390,22,14,false,new Color(.64f,.69f,.60f));
            Panel(root,311,781,1,57,new Color(.6f,.65f,.56f,.23f)).raycastTarget=false;
            Panel(root,547,781,1,57,new Color(.6f,.65f,.56f,.23f)).raycastTarget=false;
            trackTabs=new Image[3];trackLabels=new Text[3];skillLabels=new Text[3];
            for(int i=0;i<3;i++)
            {
                trackTabs[i]=Panel(root,64+i*78,808,68,34,Color.clear);((ArchiveRoundedImage)trackTabs[i]).radius=5;trackTabs[i].raycastTarget=false;
                trackLabels[i]=Label(root,(i+1)+"  "+new[]{"低","中","高"}[i],64+i*78,813,68,25,17,false,paper);trackLabels[i].alignment=TextAnchor.MiddleCenter;
                var cap=Panel(root,567+i*138,809,28,29,new Color(.29f,.35f,.30f));((ArchiveRoundedImage)cap).radius=5;cap.raycastTarget=false;
                var key=Label(root,new[]{"C","F","R"}[i],567+i*138,811,28,25,16,false,paper);key.alignment=TextAnchor.MiddleCenter;
                skillLabels[i]=Label(root,"",603+i*138,804,97,47,15,false,paper);
            }
            HudNavigation("M 地图",1160,112,()=>{Pause(true);Show("map");});
            HudNavigation("I 背包",1284,112,()=>{Pause(true);Show("inventory");});
            HudNavigation("Esc  暂停",1408,144,()=>{Pause(true);Show("pause");});
        }
        void HudNavigation(string text,float x,float width,Action action)
        {
            var b=Button(root,text,x,32,width,action);b.image.color=new Color(.06f,.08f,.07f,.78f);
            b.GetComponent<RectTransform>().sizeDelta=new Vector2(width,42);
            var t=b.GetComponentInChildren<Text>();t.fontSize=16;t.rectTransform.anchoredPosition=new Vector2(8,-7);t.rectTransform.sizeDelta=new Vector2(width-16,28);
        }
        void Settings(string back){returnPage=back;Show("settings");}
        bool ResumeSettled => !string.IsNullOrEmpty(ResumeScene)&&Ledger.HasSettlement(guest?settlementRunId:PlayerPrefs.GetString(Key("run_"+ResumeScene),""));
        bool HasResume => !string.IsNullOrEmpty(ResumeScene)&&!ResumeSettled;
        bool SavedDone(int n)=>!guest&&PlayerPrefs.GetInt(Key("done"+n),0)==1;
        void Continue(){if(HasResume)Launch(guest?sessionScene:PlayerPrefs.GetString(Key("scene"),"ArchiveTutorial"));}
        public void Launch(string scene)
        {
            if(loading)return;
            if(inquiryReading)return;
            if(SceneManager.GetActiveScene().name=="ZhouChapter01")
            {
                var run=FindObjectOfType<ZH01ChapterSession>();
                if(run&&run.IsReady&&!run.Save()){notice="第一章保存失败，未切换场景。";return;}
                if(zhouPanelReturn!=null)CloseZhouPanel();
            }
            if(scene!="ZhouChapter01"&&scene!="ArchiveTutorial"&&scene!="SilentTenement"&&scene!="BroadcastSpine"&&scene!="BroadcastSpineFinale"&&scene!="UnheardMuseum"){notice="该章节尚未开放。";Show("lobby");return;}
            StartCoroutine(Load(scene));
        }
        public void LaunchModern09Roam()
        {
            if(loading)return;
            if(canvas)canvas.gameObject.SetActive(true);
            ApprovedDialog("第九章尚未开放","场景正在重新制作，原有三章与周代首章不受影响。");
        }
        IEnumerator Load(string scene)
        {
            // C# forbids yielding inside a try/catch. Advance the loading iterator
            // inside the guard, then yield outside it so failures still reach the UI.
            var steps=LoadSteps(scene);
            while(true)
            {
                bool next=false;object current=null;Exception failure=null;
                try {next=steps.MoveNext();if(next)current=steps.Current;}
                catch(Exception ex){failure=ex;}
                if(failure!=null)
                {
                    loading=false;loadOperation=null;LoadingStage="加载失败";
                    Debug.LogException(failure);
                    ApprovedLoadFailure("无法进入该章节："+failure.Message);
                    yield break;
                }
                if(!next)yield break;
                yield return current;
            }
        }
        IEnumerator LoadSteps(string scene)
        {
            bool missingForTest=ArchiveProfiles.IsTest&&LoadFaultForTest=="missing-scene";
            if(missingForTest)LoadFaultForTest="";
            if(missingForTest||!Application.CanStreamedLevelBeLoaded(scene)){
                loadingTarget=scene;
                throw new InvalidOperationException("该场景未包含在当前游戏包中："+scene);
            }
            var definition=ArchiveContentCatalog.ForScene(scene);
            CurrentChapterId=scene=="ZhouChapter01"?"ZH-01":definition==null?"TUTORIAL":definition.id;
            CurrentRulesetId=scene=="ZhouChapter01"?"zhou01":definition==null?"tutorial":definition.ruleset;
            Debug.Log("CONTENT_SESSION scene="+scene+" chapter="+(definition==null?"TUTORIAL":definition.id)+" ruleset="+(definition==null?"tutorial":definition.ruleset));
            loading=true;loadingTarget=scene;loadingError="";LoadingProgress=0;LoadingStage="准备声场";Pause(true);Show("loading");yield return null;
                sessionScene=scene;collectionPlayer.Stop();
                if(scene=="ZhouChapter01")
                {
                    // New chapter owns its profile-scoped run identity and snapshot.
                    // Do not demand the old ChapterExpedition component or reuse its PlayerPrefs masks.
                    if(!guest){PlayerPrefs.SetString(Key("scene"),scene);PlayerPrefs.Save();}
                    var zhouOperation=SceneManager.LoadSceneAsync(scene);loadOperation=zhouOperation;
                    if(zhouOperation==null)throw new InvalidOperationException("第一章场景没有加入游戏包");
                    while(!zhouOperation.isDone){SetApprovedLoad(.12f+.68f*Mathf.Clamp01(zhouOperation.progress/.9f),"载入礼乐院");yield return null;}
                    float zhouDeadline=Time.realtimeSinceStartup+180;
                    while(true)
                    {
                        var installer=FindObjectOfType<ZH01ChapterInstaller>();
                        if(installer&&!string.IsNullOrEmpty(installer.Error))throw new InvalidOperationException(installer.Error);
                        if(installer&&installer.Ready)break;
                        if(Time.realtimeSinceStartup>zhouDeadline)throw new TimeoutException("第一章环境、角色或导航初始化超时");
                        SetApprovedLoad(.94f,"核对地图、角色与活动档案");yield return null;
                    }
                    SetApprovedLoad(1,"可以开始");yield return null;
                    loading=false;loadOperation=null;Pause(false);if(canvas)canvas.gameObject.SetActive(false);yield break;
                }
                string runKey=Key("run_"+scene);
                try { settlementRunId=guest?settlementRunId:PlayerPrefs.GetString(runKey,""); }
                catch (PlayerPrefsException) { settlementRunId=""; Debug.LogWarning("ARCHIVE_PREFS_UNAVAILABLE read; using transient run"); }
                if(string.IsNullOrEmpty(settlementRunId)||Ledger.HasSettlement(settlementRunId))settlementRunId=Guid.NewGuid().ToString("N");
                if(!guest){
                    try { PlayerPrefs.SetString(runKey,settlementRunId); PlayerPrefs.SetString(Key("scene"),scene); PlayerPrefs.Save(); }
                    catch (PlayerPrefsException) { Debug.LogWarning("ARCHIVE_PREFS_UNAVAILABLE write; continuing without persistent resume"); }
                }
                LoadingStage="载入场景";SetApprovedLoad(0.12f,LoadingStage);
                var op=SceneManager.LoadSceneAsync(scene);loadOperation=op;
                if(op==null)throw new InvalidOperationException("场景没有加入 Build Settings");
                op.allowSceneActivation=true;
                while(!op.isDone){LoadingProgress=.12f+.68f*Mathf.Clamp01(op.progress/.9f);SetApprovedLoad(LoadingProgress,"载入场景");yield return null;}
                LoadingStage="校准声道";SetApprovedLoad(.82f,LoadingStage);
                for(int i=0;i<3;i++)yield return null;
                LoadingStage="准备可探索区域";SetApprovedLoad(.94f,LoadingStage);
                if(!guest&&!Ledger.HasSettlement(settlementRunId)){
                    string restoreError;var saved=ArchiveRunSnapshots.Load(ArchiveProfiles.ActiveId,settlementRunId,out restoreError);
                    var expedition=FindObjectOfType<ChapterExpedition>();
                    if(expedition&&saved!=null&&saved.sceneId==scene&&saved.chapterId==CurrentChapterId)expedition.RestoreRunSnapshot(saved);
                }
                var readyChapter=FindObjectOfType<ChapterExpedition>();
                if(scene!="ArchiveTutorial"&&!readyChapter)throw new InvalidOperationException("章节逻辑组件缺失，请返回大厅。");
                bool stallForTest=ArchiveProfiles.IsTest&&LoadFaultForTest=="initialization-timeout";
                if(stallForTest)LoadFaultForTest="";
                float readyDeadline=Time.realtimeSinceStartup+(stallForTest?.25f:30);
                while(stallForTest||(readyChapter&&(!readyChapter.SupportingActors||!readyChapter.SupportingActors.Ready||(readyChapter.chapter==2&&(!readyChapter.Survey||!readyChapter.Survey.Ready))))){
                    if(Time.realtimeSinceStartup>readyDeadline)throw new TimeoutException("角色或地图初始化未完成，请重试或返回大厅。");
                    SetApprovedLoad(.94f,"正在生成地图与角色");yield return null;
                }
                SetApprovedLoad(1f,"可以开始");yield return null;
                loading=false;loadOperation=null;Pause(false);Show("hud");
        }
        public void Pause(bool value)
        {
            if(Paused&&!value)resumedFrame=Time.frameCount;
            Paused=value;Time.timeScale=value?0:1;AudioListener.pause=value;
            var chapter=FindObjectOfType<ChapterExpedition>();if(chapter)chapter.SetArchivePaused(value);
            Cursor.lockState=value?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value;
        }
        void Resume(){if(zhouPanelReturn!=null){CloseZhouPanel();return;}Pause(false);Show("hud");}
        public void GoHome(){if(!SaveProgress()){ShowSaveFailure();return;}Pause(false);SceneManager.LoadScene("ArchiveMenu");}
        public int ReadMask(int n)=>guest?sessionMasks[n]:PlayerPrefs.GetInt(Key("mask"+n),0);
        public int ReadSamples(int n)=>guest?sessionSamples[n]:PlayerPrefs.GetInt(Key("samples"+n),0);
        public void RecordSample(int chapter,int node)
        {
            int mask=ReadSamples(chapter)|(1<<node);
            if(guest)sessionSamples[chapter]=mask;else {
                try { PlayerPrefs.SetInt(Key("samples"+chapter),mask); PlayerPrefs.Save(); }
                catch (PlayerPrefsException) { Debug.LogWarning("ARCHIVE_PREFS_UNAVAILABLE sample; keeping transient sample"); }
            }
        }
        void PlayCollection(int chapter,int node)
        {
            collectionPlayer.Stop();if(collectionClip)Destroy(collectionClip);
            collectionClip=AcousticRecipe.For(chapter,node).Clip();collectionPlayer.clip=collectionClip;collectionPlayer.Play();
        }
        void RestartChapter()
        {
            string scene=SceneManager.GetActiveScene().name;int n=scene=="SilentTenement"?1:scene=="BroadcastSpine"?2:scene=="UnheardMuseum"?3:4;
            if(guest)sessionMasks[n]=0;else{PlayerPrefs.SetInt(Key("mask"+n),0);PlayerPrefs.Save();}
            Launch(scene);
        }
        public void CommitProgress(){if(!SaveProgress())Debug.LogWarning("Checkpoint save failed: "+lastSaveError);}
        string lastSaveError="";
        void ShowSaveFailure(){Pause(true);Show("pause");ApprovedDialog("保存失败","未离开当前任务，原有存档保留。\n请检查磁盘后重试。\n"+lastSaveError);}
        bool SaveProgress()
        {
            lastSaveError="";
            try {
            var zhou=FindObjectOfType<ZH01ChapterSession>();
            if(zhou&&zhou.IsReady){if(!zhou.Save()){lastSaveError="第一章存档写入失败";return false;}return true;}
            var c=FindObjectOfType<ChapterExpedition>();
            if(c){
                for(int i=0;i<3;i++)if((c.ArchiveMask&(1<<i))!=0)c.RunEvidence.RecordCompleted("MOD-LEGACY-"+c.chapter.ToString("00")+"-REC-"+i);
                if(guest){sessionMasks[c.chapter]=c.ArchiveMask;sessionSamples[c.chapter]=c.SampleMask;}
                if(!string.IsNullOrEmpty(settlementRunId)){
                    var snap=new ArchiveRunSnapshot{profileId=guest?"guest":ArchiveProfiles.ActiveId,runId=settlementRunId,chapterId=CurrentChapterId,sceneId=SceneManager.GetActiveScene().name,phase=c.CurrentPhase,completedMask=c.ArchiveMask,sampleMask=c.SampleMask,selectedBand=c.SelectedBand,selectedRhythm=c.SelectedRhythm,selectedIntensity=c.SelectedIntensity,guest=guest,savedUtcTicks=DateTime.UtcNow.Ticks};
                    snap.evidence=c.RunEvidence;
                    if(!guest&&!ArchiveRunSnapshots.Save(snap,out lastSaveError))return false;
                }
                if(!guest){PlayerPrefs.SetInt(Key("mask"+c.chapter),c.ArchiveMask);PlayerPrefs.SetInt(Key("samples"+c.chapter),c.SampleMask);}
            }
            if(guest)return true;
            PlayerPrefs.Save();
            return true;
            }catch(Exception e){lastSaveError=e.Message;Debug.LogWarning("Save failed: "+lastSaveError);return false;}
        }
        public void Result(string text,int chapter)
        {
            if(resultShown)return;resultShown=true;notice=text;SaveProgress();
            if(chapter>=1&&chapter<=3)
            {
                if(string.IsNullOrEmpty(settlementRunId))settlementRunId=Guid.NewGuid().ToString("N");
                var expedition=FindObjectOfType<ChapterExpedition>();
                var evidence=expedition?expedition.RunEvidence:null;
                if(evidence!=null)for(int i=0;i<3;i++)if((expedition.ArchiveMask&(1<<i))!=0)evidence.RecordCompleted("MOD-LEGACY-"+chapter.ToString("00")+"-REC-"+i);
                var optionalList=new List<string>();
                if(evidence!=null&&evidence.environmentRecorded)optionalList.Add(BroadcastInquiryRules.OptionalId);
                if(evidence!=null&&evidence.deviceRecorded)optionalList.Add(BroadcastDeviceRules.Id);
                string[] optional=optionalList.ToArray();int stars=chapter==2?BroadcastDeviceRules.Stars(evidence):1;
                string mainFragment=chapter==2?"FRAGMENT-MOD-03-MAIN":null;
                var reward=ArchiveV20Progression.ForSession(guest).CompleteRun(settlementRunId,"MOD-LEGACY-"+chapter.ToString("00"),mainFragment,optional,stars,evidence);
                if(!reward.saved)resultShown=false;
                notice+=reward.saved?"\n广播主声片段已归档 · "+stars+" 星 · +"+reward.xp+" 经验 / +"+reward.coins+" 金币。1星：主线；2星：额外声音；3星：两声音与四调查。":"\n公共进度保存失败；旧章节结算未丢失。";
                if(!guest&&reward.saved){PlayerPrefs.SetInt(Key("done"+chapter),1);PlayerPrefs.Save();}
            }
            Pause(true);Show("result");
        }
        void Update()
        {
            if(Page=="opening-cg")return;
            if(loading)return;
            if(SceneManager.GetActiveScene().name=="ZhouChapter01"){UpdateZhouPanel();return;} // New HUD owns gameplay input.
            if(inquiryReading){if(Input.GetKeyDown(KeyCode.Escape))CloseInquiryReading();return;}
            if(ApprovedModalOpen){if(Input.GetKeyDown(KeyCode.Escape))CancelApprovedDialog();return;}
            CraftKeyboard();
            UpdateCraftSettings();
            if(Page=="hud")
            {
                var c=FindObjectOfType<ChapterExpedition>();var t=FindObjectOfType<ArchiveTutorial>();
                if(goalText)goalText.text=c?c.ArchiveGoal:t?t.Goal:"加载中";
                if(detailText)detailText.text=c?c.ArchiveHint+(c.Survival?"\n"+c.Survival.Feedback:""):t?t.Hint:"";
                int selected=c?c.SelectedBand:t?t.SelectedBand:1;
                int rhythm=c?c.SelectedRhythm:t?t.SelectedRhythm:0;
                int strength=c?c.SelectedIntensity:t?t.SelectedIntensity:2;
                if(tuningText)tuningText.text="Z  "+AcousticRecipe.Rhythms[rhythm]+"   X  "+AcousticRecipe.Intensities[strength-1];
                if(trackTabs!=null)for(int i=0;i<3;i++){trackTabs[i].color=i+1==selected?new Color(.74f,.68f,.52f):new Color(.17f,.22f,.18f);trackLabels[i].color=i+1==selected?ink:paper;}
                if(trackIcons!=null)for(int i=0;i<3;i++)trackIcons[i].Selected=i+1==selected;
                if(focusRing)focusRing.Progress=c?c.Calibration01:0;
                if(survivalText)survivalText.text=c&&c.Survival?"生命 "+c.Survival.Health+" / 100\n巡听者 · "+c.Survival.State:"安全教学区";
                if(skillsText)skillsText.text=c&&c.Survival?"C 隐身 "+Cooldown(c.Survival.CloakCooldown)+"    F 干扰 "+Cooldown(c.Survival.PulseCooldown)+"    R 诱饵 "+Cooldown(c.Survival.DecoyCooldown):"完成教学后解锁声音对抗";
                if(healthFill)healthFill.rectTransform.sizeDelta=new Vector2(c&&c.Survival?250*c.Survival.Health/100f:250,3);
                if(skillLabels!=null)for(int i=0;i<3;i++)skillLabels[i].text=new[]{"隐身","干扰","诱饵"}[i]+"\n"+(c&&c.Survival?Cooldown(i==0?c.Survival.CloakCooldown:i==1?c.Survival.PulseCooldown:c.Survival.DecoyCooldown):"未解锁");
                if(ArchiveBindings.Down("map")){Pause(true);Show("map");}
                if(ArchiveBindings.Down("inventory")){Pause(true);Show("inventory");}
                if(Input.GetKeyDown(KeyCode.Escape)){Pause(true);Show("pause");}
            }
            else if(Paused&&Page=="pause"&&Input.GetKeyDown(KeyCode.Escape))Resume();
            else if(Paused&&(Page=="map"||Page=="inventory")&&(Input.GetKeyDown(KeyCode.Escape)||(Page=="map"&&ArchiveBindings.Down("map"))))Resume();
        }
        string Cooldown(float time)=>time>0?Mathf.CeilToInt(time)+"秒":"就绪";
        void OnApplicationQuit(){SaveProgress();}
    }
}
