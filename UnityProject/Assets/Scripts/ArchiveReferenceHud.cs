using System;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace SoundSmuggler
{
    public sealed class ArchiveReferenceHud:MonoBehaviour
    {
        public static Vector2 MoveInput,LookInput;
        public static bool InteractHeld;
        public static bool PointerMode=false;
        ArchiveFrontEnd owner;Font font;ChapterExpedition chapter;ArchiveTutorial tutorial;
        Color ivory=new Color(.87f,.85f,.75f),gold=new Color(.77f,.65f,.40f),dark=new Color(.035f,.055f,.044f,.73f);
        Text health,goal,toast;Image hp;CanvasGroup toastGroup;string lastToast;float toastAt;
        ArchiveHudGlyph[] skills=new ArchiveHudGlyph[3],tracks=new ArchiveHudGlyph[3];Text[] timers=new Text[3];
        RectTransform mapPlayer;RectTransform[] mapNodes=new RectTransform[3];
        BroadcastMapView broadcastMini;
        ArchiveHudGlyph noise,reticle;
        Text interaction,modulation,pulseTimer,routingStatus;ArchiveHudGlyph pulse;
        Text[] phaseLabels=new Text[4];
        readonly string[] phaseNames={"调查","配置","录音","撤离"};
        public void Initialize(ArchiveFrontEnd navigation,Font body)
        {
            owner=navigation;font=body;chapter=FindObjectOfType<ChapterExpedition>();tutorial=FindObjectOfType<ArchiveTutorial>();
            if(chapter&&chapter.chapter==2){gameObject.AddComponent<BroadcastBenchmarkHud>().Initialize(navigation,chapter,body);enabled=false;return;}
            BuildPhaseBar(new Vector2(.5f,1),new Vector2(0,-30),new Vector2(600,58));
            var tl=Group("Desktop vitals",new Vector2(0,1),new Vector2(36,-30),new Vector2(610,140));
            health=Text(tl,"生命 100 / 100",0,0,240,26,18);
            Box(tl,0,34,264,4,new Color(.24f,.29f,.24f,.8f),2);hp=Box(tl,0,34,264,4,new Color(.67f,.76f,.57f),2);
            Text(tl,"声响",0,49,48,23,13);noise=Glyph(tl,"wave",50,49,138,18,false);
            goal=Text(tl,"",0,88,600,58,20);
            var tr=Group("Desktop map",Vector2.one,new Vector2(-30,-26),new Vector2(248,241));tr.localScale=Vector3.one*.78f;
            Box(tr,0,0,248,158,new Color(.67f,.66f,.56f,.3f),12);var map=Box(tr,1,1,246,156,new Color(.025f,.04f,.032f,.85f),11).rectTransform;
            Text(map,"声源定位",12,8,145,22,14);
            for(int i=0;i<3;i++)mapNodes[i]=Glyph(map,"cassette",20+i*60,60,18,18,false).rectTransform;
            mapPlayer=Glyph(map,"player",113,85,17,22,false).rectTransform;
            Nav(tr,"M 地图","map","M 地图",20,177,()=>Open("map"));Nav(tr,"I 背包","bag","I 背包",99,177,()=>Open("inventory"));Nav(tr,"Esc  暂停","pause","Esc 暂停",178,177,()=>Open("pause"));
            var sound=Group("Desktop sound slots",Vector2.zero,new Vector2(36,112),new Vector2(500,90));
            Box(sound,-12,-7,500,102,dark,8);
            Text(sound,"声音档案",0,0,150,23,14);
            for(int i=0;i<3;i++){int n=i;Box(sound,i*67,28,57,51,dark,5);tracks[i]=Glyph(sound,"cassette",i*67+10,35,36,26,false);var b=tracks[i].gameObject.AddComponent<Button>();b.targetGraphic=tracks[i];tracks[i].raycastTarget=true;b.onClick.AddListener(()=>Select(n+1));Text(sound,(i+1).ToString(),i*67+25,64,23,19,12);}
            modulation=Text(sound,"",218,33,280,31,15);routingStatus=Text(sound,"滚轮切换声轨",218,67,270,22,12);
            var action=Group("Desktop skill shortcuts",new Vector2(1,0),new Vector2(-36,114),new Vector2(528,90));
            string[] names={"C  隐身","R  诱饵","G  静步"},icons={"cloak","decoy","shoe"};
            for(int i=0;i<3;i++){int n=i;float x=132+i*132;Box(action,x,24,120,59,dark,6);skills[i]=CircleButton(action,icons[i],x+8,35,34,()=>Skill(n));Text(action,names[i],x+48,32,80,25,14);timers[i]=Text(action,"",x+48,57,78,22,12);}
            Box(action,0,24,120,59,dark,6);pulse=CircleButton(action,"wave",8,35,34,()=>{if(chapter&&chapter.Survival)chapter.Survival.Pulse();});Text(action,"左键 干扰",48,32,80,25,14);pulseTimer=Text(action,"",48,57,78,22,12);
            Text(action,"Space 跳跃    V 视角    Tab 鼠标",94,0,430,22,12);
            if(tutorial){var availability=action.gameObject.AddComponent<CanvasGroup>();availability.alpha=.4f;availability.interactable=false;availability.blocksRaycasts=false;}
            var notice=Group("Transient notice",new Vector2(.5f,0),new Vector2(0,198),new Vector2(480,55));
            Box(notice,0,0,480,45,dark,7);toast=Text(notice,"",15,9,450,34,17);toastGroup=notice.gameObject.AddComponent<CanvasGroup>();toastGroup.blocksRaycasts=false;
            var context=Group("Context interaction",new Vector2(.5f,.5f),new Vector2(0,-52),new Vector2(460,40));interaction=Text(context,"",0,0,460,40,17);interaction.alignment=TextAnchor.MiddleCenter;
            var aim=Group("Reticle",new Vector2(.5f,.5f),new Vector2(0,7),new Vector2(14,14));reticle=Glyph(aim,"reticle",0,0,14,14,false);
            SetPointerMode(false);
        }
        public void InitializeTouch(ArchiveFrontEnd navigation,Font body)
        {
            owner=navigation;font=body;chapter=FindObjectOfType<ChapterExpedition>();tutorial=FindObjectOfType<ArchiveTutorial>();
            BuildPhaseBar(new Vector2(.5f,1),new Vector2(0,-30),new Vector2(600,58));
            var tl=Group("Vitals",new Vector2(0,1),new Vector2(24,-24),new Vector2(620,145));
            Glyph(tl,"portrait",0,0,86,86,true);
            health=Text(tl,"生命 100 / 100",102,7,310,28,20);
            Box(tl,102,38,270,13,ivory,6);Box(tl,105,41,264,7,dark,3);hp=Box(tl,105,41,264,7,new Color(.67f,.76f,.57f),3);
            Text(tl,"声响",102,72,52,25,16);noise=Glyph(tl,"wave",156,73,155,20,false);
            goal=Text(tl,"",14,111,602,34,20);
            var tr=Group("Map and navigation",Vector2.one,new Vector2(-28,-24),new Vector2(248,241));
            Box(tr,0,0,248,158,new Color(.67f,.66f,.56f,.4f),16);var map=Box(tr,1,1,246,156,new Color(.025f,.04f,.032f,.95f),15).rectTransform;
            Text(map,"声源定位",12,8,145,22,13);
            for(int i=0;i<3;i++){mapNodes[i]=Glyph(map,"cassette",20+i*60,60,18,18,false).rectTransform;}
            mapPlayer=Glyph(map,"player",113,85,17,22,false).rectTransform;
            Nav(tr,"M 地图","map","地图",20,177,()=>Open("map"));Nav(tr,"I 背包","bag","背包",99,177,()=>Open("inventory"));Nav(tr,"Esc  暂停","pause","暂停",178,177,()=>Open("pause"));
            var wheel=Group("Sound wheel",new Vector2(0,.5f),new Vector2(42,170),new Vector2(105,280));
            for(int i=0;i<3;i++){int n=i;tracks[i]=Glyph(wheel,"cassette",8,8+i*73,73,67,false);var b=tracks[i].gameObject.AddComponent<Button>();b.targetGraphic=tracks[i];tracks[i].raycastTarget=true;b.onClick.AddListener(()=>Select(n+1));}
            Text(wheel,"声音轮盘",0,242,108,28,17);
            var joy=Group("Movement",Vector2.zero,new Vector2(30,290),new Vector2(236,236));
            var pad=Glyph(joy,"joystick",0,0,224,224,true);pad.raycastTarget=true;
            var knob=Glyph(joy,"knob",84,84,56,56,true);pad.gameObject.AddComponent<ArchiveHudDrag>().Initialize(knob.rectTransform,false);
            Text(joy,"移动",83,231,80,28,17);
            var action=Group("Actions",new Vector2(1,0),new Vector2(-35,415),new Vector2(345,385));
            string[] names={"隐身","诱饵","静步"},icons={"cloak","decoy","shoe"};
            for(int i=0;i<3;i++){int n=i;Text(action,names[i],i*116,0,91,28,18).alignment=TextAnchor.MiddleCenter;skills[i]=CircleButton(action,icons[i],i*116,30,88,()=>Skill(n));timers[i]=Text(action,"",i*116,88,88,22,15);timers[i].alignment=TextAnchor.MiddleCenter;}
            CircleButton(action,"wave",89,156,122,()=>{if(chapter&&chapter.Survival)chapter.Survival.Pulse();});Text(action,"干扰攻击",89,290,130,32,21);
            CircleButton(action,"jump",240,213,80,()=>{if(chapter)chapter.TryJump();if(tutorial)tutorial.TryJump();});Text(action,"跳跃",250,303,78,28,18);
            var interact=CircleButton(action,"hand",0,240,76,()=>{if(tutorial)tutorial.HudCommand("interact");});interact.gameObject.AddComponent<ArchiveHudHold>();Text(action,"交互",14,323,72,27,17);
            var bottom=Group("Recorder controls",new Vector2(.5f,0),new Vector2(24,132),new Vector2(350,110));
            CircleButton(bottom,"record",0,0,59,()=>{if(chapter)chapter.TrySampleNearest();if(tutorial)tutorial.HudCommand("record");});Text(bottom,"录音",9,66,67,26,17);
            for(int i=0;i<3;i++){int n=i;var g=Glyph(bottom,"cassette",90+i*74,16,55,38,false);g.raycastTarget=true;var b=g.gameObject.AddComponent<Button>();b.targetGraphic=g;b.onClick.AddListener(()=>Select(n+1));Text(bottom,(i+1).ToString(),108+i*74,66,30,24,16);}
            var modulation=Group("Sound modulation",new Vector2(.5f,0),new Vector2(24,40),new Vector2(280,30));
            SmallButton(modulation,"节奏 Z",0,()=>{if(chapter)chapter.CycleSound(true);if(tutorial)tutorial.HudCommand("rhythm");});SmallButton(modulation,"强度 X",134,()=>{if(chapter)chapter.CycleSound(false);if(tutorial)tutorial.HudCommand("strength");});
            var notice=Group("Transient notice",new Vector2(.5f,0),new Vector2(40,246),new Vector2(500,55));
            Box(notice,0,0,500,48,dark,10);toast=Text(notice,"",16,10,470,32,18);toastGroup=notice.gameObject.AddComponent<CanvasGroup>();toastGroup.blocksRaycasts=false;
            var aim=Group("Reticle",new Vector2(.5f,.5f),new Vector2(0,14),new Vector2(28,28));reticle=Glyph(aim,"reticle",0,0,28,28,false);
            var look=Group("Look input",new Vector2(.5f,.5f),new Vector2(-200,240),new Vector2(650,430));look.SetAsFirstSibling();var surface=Box(look,0,0,650,430,Color.clear,0);surface.raycastTarget=true;surface.gameObject.AddComponent<ArchiveHudDrag>().Initialize(null,true);
            SetPointerMode(true);
        }
        public static void SetPointerMode(bool value){PointerMode=value;Cursor.lockState=value?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=value;MoveInput=LookInput=Vector2.zero;InteractHeld=false;}
        void Open(string page){owner.Pause(true);owner.Show(page);}
        void BuildPhaseBar(Vector2 anchor,Vector2 offset,Vector2 size){
            var g=Group("调查配置录音撤离",anchor,offset,size);
            for(int i=0;i<4;i++){float x=10+i*145;phaseLabels[i]=Text(g,phaseNames[i],x,18,110,27,18);phaseLabels[i].alignment=TextAnchor.MiddleCenter;if(i<3)Box(g,x+112,29,31,2,new Color(.72f,.62f,.39f,.45f),0);}
        }
        void Select(int n){if(chapter)chapter.SelectSound(n);if(tutorial)tutorial.HudCommand(n==2?"select":"");}
        void Skill(int n){if(!chapter||!chapter.Survival)return;if(n==0)chapter.Survival.Cloak();else if(n==1)chapter.Survival.Decoy();else chapter.Survival.QuietStep();}
        void SmallButton(Transform parent,string label,float x,Action call){var b=Box(parent,x,0,122,27,dark,6);b.raycastTarget=true;var button=b.gameObject.AddComponent<Button>();button.targetGraphic=b;button.onClick.AddListener(()=>call());Text(parent,label,x+12,2,104,25,14);}
        void Nav(Transform parent,string id,string icon,string caption,float x,float y,Action call){var g=Glyph(parent,icon,x,y,34,34,false);g.name=id;g.raycastTarget=true;var button=g.gameObject.AddComponent<Button>();button.targetGraphic=g;button.onClick.AddListener(()=>call());Text(parent,caption,x-6,y+41,62,25,16);}
        ArchiveHudGlyph CircleButton(Transform parent,string icon,float x,float y,float size,Action call){var g=Glyph(parent,icon,x,y,size,size,true);g.raycastTarget=true;var b=g.gameObject.AddComponent<Button>();b.targetGraphic=g;var c=b.colors;c.highlightedColor=new Color(1,.88f,.63f);c.pressedColor=new Color(.74f,.64f,.40f);b.colors=c;b.onClick.AddListener(()=>call());return g;}
        RectTransform Group(string name,Vector2 anchor,Vector2 offset,Vector2 size){var r=new GameObject(name,typeof(RectTransform)).GetComponent<RectTransform>();r.SetParent(transform,false);r.anchorMin=r.anchorMax=anchor;r.pivot=new Vector2(anchor.x,1);r.anchoredPosition=offset;r.sizeDelta=size;return r;}
        RectTransform Rect(Transform p,float x,float y,float w,float h){var r=new GameObject("HUD",typeof(RectTransform)).GetComponent<RectTransform>();r.SetParent(p,false);r.anchorMin=r.anchorMax=new Vector2(0,1);r.pivot=new Vector2(0,1);r.anchoredPosition=new Vector2(x,-y);r.sizeDelta=new Vector2(w,h);return r;}
        Image Box(Transform p,float x,float y,float w,float h,Color c,float radius){var g=Rect(p,x,y,w,h).gameObject.AddComponent<ArchiveRoundedImage>();g.radius=radius;g.color=c;g.raycastTarget=false;return g;}
        Text Text(Transform p,string s,float x,float y,float w,float h,int size){var t=Rect(p,x,y,w,h).gameObject.AddComponent<Text>();t.font=font;t.text=s;t.fontSize=size;t.color=ivory;t.raycastTarget=false;t.horizontalOverflow=HorizontalWrapMode.Wrap;var shadow=t.gameObject.AddComponent<Shadow>();shadow.effectColor=new Color(0,0,0,.6f);shadow.effectDistance=new Vector2(0,-1);return t;}
        ArchiveHudGlyph Glyph(Transform p,string kind,float x,float y,float w,float h,bool disc){var g=Rect(p,x,y,w,h).gameObject.AddComponent<ArchiveHudGlyph>();g.kind=kind;g.disc=disc;g.color=ivory;g.raycastTarget=false;return g;}
        void Update()
        {
            if(owner.Paused)return;
            Cursor.lockState=PointerMode?CursorLockMode.None:CursorLockMode.Locked;Cursor.visible=PointerMode;
            if(!chapter)chapter=FindObjectOfType<ChapterExpedition>();if(!tutorial)tutorial=FindObjectOfType<ArchiveTutorial>();
            string current=chapter?chapter.CurrentPhase:"调查";int active=Array.IndexOf(phaseNames,current);if(active<0)active=0;
            for(int i=0;i<4;i++)if(phaseLabels[i]){phaseLabels[i].color=i<active?new Color(.35f,.82f,.73f):i==active?gold:new Color(.65f,.63f,.56f);phaseLabels[i].fontStyle=i==active?FontStyle.Bold:FontStyle.Normal;}
            if(Input.GetKeyDown(KeyCode.Tab))SetPointerMode(!PointerMode);
            if(routingStatus)routingStatus.text=chapter&&chapter.chapter==2?"B 切线路："+BroadcastRouting.RouteName(chapter.BroadcastRoute)+"  · 滚轮选频":"滚轮切换声轨";
            if(interaction)interaction.text=chapter?(chapter.Survey&&chapter.Survey.Nearby>=0?chapter.Survey.Prompt:chapter.InteractionPrompt):"";
            if(modulation){int rhythm=chapter?chapter.SelectedRhythm:tutorial?tutorial.SelectedRhythm:0;int strength=chapter?chapter.SelectedIntensity:tutorial?tutorial.SelectedIntensity:2;modulation.text="Z "+AcousticRecipe.Rhythms[rhythm]+"  /  X "+AcousticRecipe.Intensities[strength-1];}
            if(pulse&&chapter&&chapter.Survival){pulse.cooldown=chapter.Survival.PulseCooldown/10;pulse.SetVerticesDirty();pulseTimer.text=chapter.SampleMask==0?"需采集声音":chapter.Survival.PulseCooldown>0?Mathf.CeilToInt(chapter.Survival.PulseCooldown)+"s":"就绪";}
            noise.amplitude=chapter?chapter.Noise01:MoveInput.magnitude;noise.SetVerticesDirty();
            reticle.color=chapter&&chapter.Calibration01>0?gold:ivory;
            if(chapter&&chapter.Survival){health.text="生命 "+chapter.Survival.Health+" / 100";hp.rectTransform.sizeDelta=new Vector2(264*chapter.Survival.Health/100f,7);goal.text=chapter.ArchiveGoal;}
            else if(tutorial)goal.text=tutorial.Goal;
            for(int i=0;i<3;i++){if(tracks[i]){tracks[i].selected=(chapter?chapter.SelectedBand:tutorial?tutorial.SelectedBand:1)==i+1;tracks[i].SetVerticesDirty();}if(chapter&&chapter.Survival&&skills[i]&&timers[i]){float remaining=i==0?chapter.Survival.CloakCooldown:i==1?chapter.Survival.DecoyCooldown:chapter.Survival.QuietCooldown;skills[i].cooldown=remaining/(i==0?20:i==1?8:16);skills[i].selected=remaining<=0;timers[i].text=remaining>0?Mathf.CeilToInt(remaining)+"s":"";skills[i].SetVerticesDirty();}}
            string message=chapter&&chapter.Survival?(chapter.ContextFeedback.Length>0?chapter.ContextFeedback:chapter.Survival.Feedback):tutorial?tutorial.Hint:"";
            if(message!=lastToast){lastToast=message;toast.text=message;toastAt=Time.time;}
            toastGroup.alpha=1-Mathf.Clamp01((Time.time-toastAt-4)/.6f);
            if(chapter&&chapter.chapter==2&&mapPlayer){
                if(!broadcastMini){var parent=mapPlayer.parent;foreach(Transform child in parent)child.gameObject.SetActive(false);parent.gameObject.AddComponent<BroadcastMiniFrame>();var frame=Rect(parent,8,8,230,140);frame.gameObject.AddComponent<RectMask2D>();broadcastMini=Rect(frame,0,0,230,140).gameObject.AddComponent<BroadcastMapView>();broadcastMini.Mini=true;broadcastMini.Chapter=chapter;}
            }
            else if(chapter&&chapter.MapNodes!=null){for(int i=0;i<3;i++){Vector3 delta=chapter.MapNodes[i]-chapter.PlayerPosition;mapNodes[i].anchoredPosition=new Vector2(120+Mathf.Clamp(delta.x*2.2f,-97,97),-83+Mathf.Clamp(delta.z*2.2f,-51,51));mapNodes[i].gameObject.SetActive(((chapter.SampleMask|chapter.ArchiveMask)&(1<<i))!=0);}if(Camera.main)mapPlayer.localRotation=Quaternion.Euler(0,0,-Camera.main.transform.eulerAngles.y);}
        }
        void OnDisable(){MoveInput=LookInput=Vector2.zero;InteractHeld=false;}
    }
    public sealed class ArchiveHudDrag:MonoBehaviour,IPointerDownHandler,IDragHandler,IPointerUpHandler
    {
        RectTransform knob;bool look;int pointer=int.MinValue;
        public void Initialize(RectTransform thumb,bool isLook){knob=thumb;look=isLook;}
        public void OnPointerDown(PointerEventData e){if(pointer!=int.MinValue)return;pointer=e.pointerId;OnDrag(e);}
        public void OnDrag(PointerEventData e){if(pointer!=e.pointerId)return;if(look){ArchiveReferenceHud.LookInput+=e.delta*.12f;return;}RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)transform,e.position,e.pressEventCamera,out var point);var r=((RectTransform)transform).rect;Vector2 value=Vector2.ClampMagnitude((point-r.center)/(r.width*.35f),1);ArchiveReferenceHud.MoveInput=value;if(knob)knob.anchoredPosition=new Vector2(84,-84)+value*60;}
        public void OnPointerUp(PointerEventData e){if(pointer!=e.pointerId)return;pointer=int.MinValue;if(look)ArchiveReferenceHud.LookInput=Vector2.zero;else{ArchiveReferenceHud.MoveInput=Vector2.zero;if(knob)knob.anchoredPosition=new Vector2(84,-84);}}
        void OnDisable(){pointer=int.MinValue;ArchiveReferenceHud.MoveInput=ArchiveReferenceHud.LookInput=Vector2.zero;}
    }
    public sealed class ArchiveHudHold:MonoBehaviour,IPointerDownHandler,IPointerUpHandler
    {public void OnPointerDown(PointerEventData e){ArchiveReferenceHud.InteractHeld=true;}public void OnPointerUp(PointerEventData e){ArchiveReferenceHud.InteractHeld=false;}void OnDisable(){ArchiveReferenceHud.InteractHeld=false;}}
}
