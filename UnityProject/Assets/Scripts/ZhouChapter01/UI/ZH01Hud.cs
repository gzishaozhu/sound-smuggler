using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SoundSmuggler
{
    // Explicitly installed by the ZH01 gameplay scene; never overrides legacy chapters.
    public sealed class ZH01Hud : MonoBehaviour
    {
        public const string ArtworkRevision = "ZH01-map-v02";
        public ZH01MapProjection mapProjection;
        public Texture2D navigationMap;
        public Bounds navigationBounds;
        public bool navigationVerified;
        public AudioSource monitoredAudio;
        public bool manageTimeScale = true;
        public bool autoPauseOnFocusLost = true;
        public bool ExternalInputBlocked;
        public bool IsGuestSession { get; set; }
        public bool DepartureConfirmationOpen { get { return modal == Modal.LeaveConfirm || modal == Modal.QuitConfirm; } }
        public bool QuitConfirmationOpen { get { return modal == Modal.QuitConfirm; } }
        public ZH01HudState State { get; private set; } = new ZH01HudState();
        public Action<int> ToneRequested;
        public Action<bool> RecordingRequested;
        public Action LureRequested, JamRequested, InventoryRequested, SaveAndLeaveRequested, QuitRequested;
        public Action<bool> ModalChanged;
        public Func<string, KeyCode> KeyResolver;
        public bool MapOpen { get { return modal == Modal.Map; } }
        public bool Paused { get { return modal != Modal.None; } }
        public bool IsTracking { get; private set; }
        enum Modal { None, Map, Pause, LeaveConfirm, Archivist, QuitConfirm }
        Modal modal;
        Modal mapReturn;
        Canvas canvas;
        GameObject hud, map, pause, confirm, notice;
        GameObject support;
        Text supportMessage;
        Text pauseReturnText, departureMessage, departureActionText;
        Button supportHealButton;
        Action supportHint, supportSample, supportHeal;
        Text chapter, objective, headline, clueProgress, mainProgress, healthText, status, interaction, lureText, jamText, noticeText, regionText, mapStatus, clueDetail;
        Text[] clueTitles = new Text[2];
        GameObject[] clueIllustrations = new GameObject[2];
        Button[] clueButtons = new Button[2], toneButtons = new Button[3];
        Image[] toneSelection = new Image[3];
        Button lureButton, jamButton;
        Image healthFill, recordFill, lureFill, jamFill;
        Image skillOneArt, skillTwoArt;
        Text skillOneLabel, skillTwoLabel;
        Text minimapKeyLabel, bagKeyLabel, mapHelpLabel;
        Text skillOneKey,skillTwoKey,attackKeyLabel,jumpKeyLabel;
        const float MiniWidth=244,MiniHeight=161,HealthWidth=223;
        string shownSkillOne = "decoy", shownSkillTwo = "pulse";
        ZH01HudGraphic wave, playerDot, miniDot;
        RectTransform mapContent;
        RawImage miniArt;
        ZH01MapGesture gesture;
        RectTransform mapFrame;
        Font body, display;
        float noticeUntil, savedTimeScale;
        bool ownsModal, heldRecording;
        CursorLockMode savedLock;
        bool savedCursor;
        bool savedAudioPause;
        string selectedClue;
        readonly float[] audioSamples = new float[128];
        readonly List<Sprite> ownedSprites = new List<Sprite>();
        static readonly Color Ink = new Color(.16f, .12f, .07f), Gold = new Color(.89f, .79f, .55f), Jade = new Color(.63f, .88f, .72f), Paper = new Color(.94f, .89f, .75f);

        void Awake() { Build(); Refresh(); }
        public void Apply(ZH01HudState value) { if (value == null) throw new ArgumentNullException("value"); State = value; if (canvas) Refresh(); }
        public void Notify(string message, float seconds = 3.5f)
        {
            if (!canvas) Build(); noticeText.text = message;
            noticeUntil = Time.unscaledTime + Mathf.Clamp(seconds, 1, 8); notice.SetActive(true);
        }
        public void NotifyDepartureFailure(string message)
        {
            Notify(message,8);
            if(!DepartureConfirmationOpen)return;
            departureMessage.fontSize=21;
            departureMessage.text="未离开当前章节\n"+(message.Length>54?message.Substring(0,54)+"…":message);
        }
        RectTransform Box(string name, Transform parent, float x, float y, float w, float h, Vector2? anchor = null)
        {
            var r = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(parent, false);
            r.anchorMin = r.anchorMax = anchor ?? new Vector2(0, 1); r.pivot = new Vector2(0, 1);
            r.anchoredPosition = new Vector2(x, -y); r.sizeDelta = new Vector2(w, h); return r;
        }
        void Stretch(RectTransform r) { r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; }
        Image Flat(string name, Transform p, float x, float y, float w, float h, Color c)
        {
            var im = Box(name, p, x, y, w, h).gameObject.AddComponent<Image>(); im.color = c; im.raycastTarget = false; return im;
        }
        Sprite LoadSprite(string name)
        {
            var tex = Resources.Load<Texture2D>("ZH01UI/" + name);
            if (!tex) { Debug.LogError("ZH01 UI asset missing: " + name); return null; }
            var border = name == "button" || name == "tag" ? new Vector4(17, 17, 17, 17) : name=="v03_chapter"?new Vector4(65,20,65,20):name=="v03_health"?new Vector4(38,15,38,15):name=="v03_tones"?new Vector4(34,20,34,20):name=="v03_keycap"?new Vector4(22,22,22,22):Vector4.zero;
            var s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(.5f, .5f), 100, 0, SpriteMeshType.FullRect, border);
            ownedSprites.Add(s); return s;
        }
        Image Art(string name, Transform p, string asset, float x, float y, float w, float h)
        {
            var im = Flat(name, p, x, y, w, h, Color.white); im.sprite = LoadSprite(asset);
            if (asset == "button" || asset == "tag") im.type = Image.Type.Sliced;
            if(asset=="v03_chapter"||asset=="v03_health"||asset=="v03_tones"||asset=="v03_keycap"){im.type=Image.Type.Sliced;im.pixelsPerUnitMultiplier=1.8f;}
            return im;
        }
        Text Label(Transform p, string name, string value, float x, float y, float w, float h, int size, Color color, bool title = false)
        {
            var t = Box(name, p, x, y, w, h).gameObject.AddComponent<Text>(); t.font = title ? display : body;
            t.fontSize = size; t.color = color; t.text = value; t.raycastTarget = false;
            t.fontStyle = title ? FontStyle.Bold : FontStyle.Normal;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Truncate; t.lineSpacing = 1.15f; return t;
        }
        Button Hit(Transform p, string name, float x, float y, float w, float h, Action action)
        {
            var im = Flat(name, p, x, y, w, h, new Color(1, 1, 1, .001f)); im.raycastTarget = true;
            var b = im.gameObject.AddComponent<Button>(); b.targetGraphic = im;
            var colors = b.colors; colors.normalColor = Color.clear; colors.highlightedColor = new Color(.7f, 1, .8f, .18f); colors.pressedColor = new Color(.3f, .65f, .5f, .25f); colors.disabledColor = Color.clear; b.colors = colors;
            // Use color on a separate glow graphic so a nearly transparent hit target is still visible on hover.
            im.color = Color.clear; var glow = Flat("悬停反馈", im.transform, 0, 0, w, h, Color.white); b.targetGraphic = glow; glow.canvasRenderer.SetColor(Color.clear);
            b.onClick.AddListener(() => action()); return b;
        }
        Button PaperButton(Transform p, string text, float x, float y, float w, Action action)
        {
            var skin = Art(text, p, "button", x, y, w, 52); var t = Label(skin.transform, "文字", text, 9, 10, w - 18, 34, 23, Gold, true); t.alignment = TextAnchor.MiddleCenter;
            return Hit(skin.transform, text + " 点击", 0, 0, w, 52, action);
        }
        ZH01HudGraphic Icon(Transform p, string name, ZH01HudGraphic.Shape shape, float x, float y, float w, float h, Color color)
        {
            var g = Box(name, p, x, y, w, h).gameObject.AddComponent<ZH01HudGraphic>(); g.shape = shape; g.color = color; g.raycastTarget = false; return g;
        }
        Image Radial(Transform p,string asset)
        {
            var im = Flat("冷却遮罩", p, 0, 0, 84, 84, new Color(.01f, .06f, .05f, .82f)); im.sprite = LoadSprite(asset);
            im.type = Image.Type.Filled; im.fillMethod = Image.FillMethod.Radial360; im.fillOrigin = 2; return im;
        }
        public void Build()
        {
            if (canvas) return;
            // Windows desktop font resolution avoids redistributing proprietary system fonts.
            body = Resources.Load<Font>("Fonts/ZH01Body") ?? Font.CreateDynamicFontFromOSFont(new[] { "SimSun", "STSong", "Microsoft YaHei", "Arial" }, 24);
            display = Resources.Load<Font>("Fonts/ZH01Display") ?? Font.CreateDynamicFontFromOSFont(new[] { "KaiTi", "STKaiti", "SimSun", "Arial" }, 32);
            var root = new GameObject("ZH01 可交互 HUD v03", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster)); root.transform.SetParent(transform, false);
            canvas = root.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceOverlay; canvas.sortingOrder = 70;
            var scaler = root.GetComponent<CanvasScaler>(); scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; scaler.referenceResolution = new Vector2(1672, 941); scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight; scaler.matchWidthOrHeight = .5f;
            if (!FindObjectOfType<EventSystem>()) new GameObject("ZH01 UI input", typeof(EventSystem), typeof(StandaloneInputModule)).transform.SetParent(transform, false);
            hud = Box("游戏 HUD", root.transform, 0, 0, 1672, 941).gameObject; Stretch(hud.GetComponent<RectTransform>());
            var task=Box("精简任务",hud.transform,20,23,480,158);
            var taskWash=Art("任务墨雾",task,"v03_ink",-27,42,440,113);taskWash.color=new Color(.55f,.65f,.63f,.38f);
            Art("章节玉签",task,"v03_chapter",0,0,270,48);
            chapter=Label(task,"章节","",58,9,193,31,20,Paper);chapter.alignment=TextAnchor.MiddleCenter;
            Icon(task,"任务菱形",ZH01HudGraphic.Shape.Diamond,15,68,23,23,Gold);Flat("任务引线",task,26,93,1,45,new Color(.89f,.79f,.55f,.5f));
            headline=Label(task,"任务标题","",57,61,365,40,29,Paper,true);objective=Label(task,"任务内容","",57,105,400,48,21,Paper);
            chapter.color=Paper;
            notice=Box("短时消息",hud.transform,39,182,505,50).gameObject;Art("提示墨雾",notice.transform,"v03_ink",-12,-12,510,75);
            noticeText=Label(notice.transform,"短时提示","",17,4,459,43,19,Paper);notice.SetActive(false);
            var mini=Box("小地图",hud.transform,-302,24,278,230,new Vector2(1,1));
            Flat("小地图墨底",mini,17,18,MiniWidth,197,new Color(.04f,.09f,.075f,.96f));
            var clip=Box("定位裁切",mini,17,18,MiniWidth,MiniHeight);clip.gameObject.AddComponent<RectMask2D>();
            miniArt=Box("建筑简图",clip,0,0,MiniWidth,MiniHeight).gameObject.AddComponent<RawImage>();miniArt.texture=Resources.Load<Texture2D>("ZH01UI/map_art");miniArt.uvRect=new Rect(.26f,.03f,.48f,.48f);miniArt.raycastTarget=false;
            miniDot=Icon(clip,"实测玩家朝向",ZH01HudGraphic.Shape.Player,112,70,18,24,Jade);miniDot.gameObject.SetActive(false);
            Art("小地图细铜框",mini,"v03_mini_frame",0,0,278,230);
            Label(mini,"北向","北",126,-2,26,27,15,Gold).alignment=TextAnchor.MiddleCenter;
            regionText=Label(mini,"地区","",24,191,150,29,19,Paper);
            Icon(mini,"地图键帽",ZH01HudGraphic.Shape.Keycap,180,191,23,23,Gold);
            minimapKeyLabel=Label(mini,"地图快捷键","M 地图",185,191,82,29,18,Paper);Hit(mini,"展开地图",0,0,278,230,OpenMap);
            var life=Box("生命玉符",hud.transform,20,-171,449,142,new Vector2(0,0));Art("声纹玉符",life,"v03_seal",0,0,120,120);
            Art("生命细框",life,"v03_health",101,54,258,32);healthFill=Flat("实时生命值",life,129,63,HealthWidth,12,Jade);
            healthText=Label(life,"生命数值","",365,57,100,29,20,Paper);status=Label(life,"状态","",143,101,278,30,19,Paper);
            var deck=Box("音调条",hud.transform,-205,-102,410,58,new Vector2(.5f,0));Art("音调细框",deck,"v03_tones",0,0,410,58);
            for (int i = 0; i < 3; i++)
            {
                int tone = i;
                var slot=Box("音调槽"+i,deck,17+i*86,10,82,37);
                Flat("音调上沿",slot,3,0,76,1,new Color(.67f,.51f,.25f,.7f));
                Flat("音调下沿",slot,3,36,76,1,new Color(.67f,.51f,.25f,.7f));
                Flat("音调左沿",slot,0,3,1,31,new Color(.67f,.51f,.25f,.7f));
                Flat("音调右沿",slot,81,3,1,31,new Color(.67f,.51f,.25f,.7f));
                toneSelection[i]=Flat("选中音调",slot,1,1,80,35,Color.clear);
                var t=Label(slot,"音调文字",(i+1)+"  "+new[]{"低","中","高"}[i],0,1,82,35,20,Paper);t.alignment=TextAnchor.MiddleCenter;
                toneButtons[i]=Hit(slot,"音调"+i,0,0,82,37,()=>{StopRecording();if(ToneRequested!=null)ToneRequested(tone);});
            }
            wave=Icon(deck,"实时声波",ZH01HudGraphic.Shape.Wave,273,13,109,31,Jade);
            interaction=Label(deck,"交互提示","",-30,-42,470,34,20,Paper);interaction.alignment=TextAnchor.MiddleCenter;
            recordFill=Flat("录音进度条",deck,273,47,109,3,Jade);
            var skills=Box("主动技能",hud.transform,-254,-219,230,146,new Vector2(1,0));
            var lure=Art("技能一",skills,"v03_lure",10,0,84,84);lureFill=Radial(lure.transform,"v03_lure");
            skillOneArt = lure;
            lureText=Label(lure.transform,"冷却秒数","",12,27,60,34,25,Paper);lureText.alignment=TextAnchor.MiddleCenter;
            lureButton=Hit(lure.transform,"释放技能一",0,0,84,84,RequestLure);
            var jam=Art("技能二",skills,"v03_pulse",132,0,84,84);jamFill=Radial(jam.transform,"v03_pulse");
            skillTwoArt = jam;
            jamText=Label(jam.transform,"冷却秒数","",12,27,60,34,25,Paper);jamText.alignment=TextAnchor.MiddleCenter;
            jamButton=Hit(jam.transform,"释放技能二",0,0,84,84,RequestJam);
            Icon(skills,"技能一键帽",ZH01HudGraphic.Shape.Keycap,10,94,29,28,Gold);Icon(skills,"技能二键帽",ZH01HudGraphic.Shape.Keycap,132,94,29,28,Gold);
            skillOneKey=Label(skills,"技能一按键","F",11,94,27,28,19,Paper);skillOneKey.alignment=TextAnchor.MiddleCenter;
            skillTwoKey=Label(skills,"技能二按键","R",133,94,27,28,19,Paper);skillTwoKey.alignment=TextAnchor.MiddleCenter;
            skillOneLabel=Label(skills,"技能一名称","诱声",47,95,78,29,20,Paper);skillTwoLabel=Label(skills,"技能二名称","扰频",169,95,78,29,20,Paper);
            var actions=Box("PC快捷操作",hud.transform,-460,-48,436,33,new Vector2(1,0));Flat("快捷底雾",actions,0,0,436,33,new Color(.02f,.04f,.035f,.32f));
            attackKeyLabel=Label(actions,"攻击快捷键","",7,4,125,27,17,Paper);jumpKeyLabel=Label(actions,"跳跃快捷键","",135,4,119,27,17,Paper);
            bagKeyLabel=Label(actions,"背包快捷键","",257,4,83,27,17,Paper);Label(actions,"暂停快捷键","Esc 暂停",344,4,88,27,17,Paper);
            Hit(actions,"打开背包",251,0,88,33,RequestInventory);Hit(actions,"打开暂停",340,0,96,33,OpenPause);
            foreach(var text in hud.GetComponentsInChildren<Text>(true)){var shadow=text.gameObject.AddComponent<Shadow>();shadow.effectColor=new Color(0,0,0,.65f);shadow.effectDistance=new Vector2(0,-1);}
            BuildMap(root.transform); BuildPause(root.transform); BuildSupport(root.transform);
        }

        void BuildSupport(Transform parent)
        {
            support=Box("音律档案师交互",parent,0,0,1672,941).gameObject;Stretch(support.GetComponent<RectTransform>());
            var dim=Flat("对话遮罩",support.transform,0,0,1672,941,new Color(.02f,.06f,.05f,.88f));Stretch(dim.rectTransform);dim.raycastTarget=true;
            var panel=Box("档案师卷页",support.transform,-265,-320,530,640,new Vector2(.5f,.5f));Art("卷页",panel,"task",0,0,530,640);
            Label(panel,"档案师身份","音律档案师",72,46,390,60,36,Gold,true);
            supportMessage=Label(panel,"档案师回应","",78,170,385,105,23,Ink);
            PaperButton(panel,"询问线索",82,294,365,()=>{if(supportHint!=null)supportHint();});
            PaperButton(panel,"试听中音样本",82,365,365,()=>{if(supportSample!=null)supportSample();});
            supportHealButton=PaperButton(panel,"修复设备 · 本局一次",82,436,365,()=>{if(supportHeal!=null)supportHeal();});
            PaperButton(panel,"告辞",82,507,365,CloseModal);
            support.SetActive(false);
        }
        public void OpenArchivist(string message,Action hint,Action sample,Action heal,bool canHeal)
        {
            supportHint=hint;supportSample=sample;supportHeal=heal;SetSupportMessage(message,canHeal);SetModal(Modal.Archivist);
        }
        public void SetSupportMessage(string message,bool canHeal){supportMessage.text=message;supportHealButton.interactable=canHeal;}

        void BuildMap(Transform parent)
        {
            map = Box("礼乐院舆图", parent, 0, 0, 1672, 941).gameObject; Stretch(map.GetComponent<RectTransform>());
            var veil = Flat("墨色全屏", map.transform, 0, 0, 1672, 941, new Color(.035f, .08f, .07f)); Stretch(veil.rectTransform); veil.raycastTarget = true;
            var frame = Box("舆图版心", map.transform, -836, -470.5f, 1672, 941, new Vector2(.5f, .5f)); mapFrame = frame; Art("舆图底纸", frame, "map_frame", 0, 0, 1672, 941);
            var viewport = Box("地图可拖动区域", frame, 216, 0, 1240, 888); viewport.gameObject.AddComponent<RectMask2D>();
            var hit = viewport.gameObject.AddComponent<Image>(); hit.color = Color.clear; hit.raycastTarget = true;
            mapContent = Box("建筑与区域图层", viewport, 0, 0, 1240, 888); mapContent.anchorMin = mapContent.anchorMax = mapContent.pivot = new Vector2(.5f, .5f); mapContent.anchoredPosition = Vector2.zero;
            Art("无字建筑底图", mapContent, "map_art", 0, 0, 1240, 888);
            // Art's local children use a top-left layout container.
            var labels = Box("建筑标注", mapContent, 0, 0, 1240, 888);
            string[] names = { "南侧门楼", "外庭水渠", "中央礼乐堂", "东侧档案翼", "西侧器物廊", "后院", "临水高台" };
            Vector2[] positions = { new Vector2(.50f,.81f), new Vector2(.50f,.65f), new Vector2(.50f,.40f), new Vector2(.77f,.48f), new Vector2(.24f,.52f), new Vector2(.50f,.23f), new Vector2(.50f,.09f) };
            for (int i = 0; i < names.Length; i++)
            {
                string n = names[i]; var p = positions[i];
                var tag = Art(n, labels, "tag", p.x * 1240 - 63, p.y * 888 - 15, 126, 32);
                var t = Label(tag.transform, "区域名称", n, 3, 3, 120, 26, 20, Ink, true); t.alignment = TextAnchor.MiddleCenter;
                Hit(tag.transform, "查看区域", 0, 0, 126, 32, () => { clueDetail.text = n + "\n" + (State.exploredRegions.Contains(n) ? "已探索区域" : "待探索区域") + "\n区域名称不代表音频位置"; });
            }
            playerDot = Icon(labels, "实测玩家位置", ZH01HudGraphic.Shape.Player, 0, 0, 22, 30, Jade); playerDot.rectTransform.pivot = new Vector2(.5f, .5f);
            playerDot.gameObject.SetActive(false);
            gesture = viewport.gameObject.AddComponent<ZH01MapGesture>(); gesture.viewport = viewport; gesture.content = mapContent;
            Label(frame, "章节", "周代 · 庭前初声", 245, 18, 480, 30, 23, Ink);
            Label(frame, "地图名称", "礼乐院舆图", 240, 53, 500, 79, 58, Ink, true);
            Label(frame, "任务页标题", "循声寻迹", 36, 112, 155, 66, 35, Ink, true);
            Label(frame, "线索标题", "已发现线索", 40, 204, 150, 34, 23, Ink);
            for (int i = 0; i < 2; i++)
            {
                int index = i;
                Art("线索纸卡", frame, "tag", 38, 257 + i * 158, 151, 139);
                clueIllustrations[i] = Art("线索插画", frame, i == 0 ? "clue_transfer" : "clue_vessel", 52, 266 + i * 158, 122, 91).gameObject;
                clueTitles[i] = Label(frame, "线索内容", "尚未发现", 49, 358 + i * 158, 130, 34, 22, Ink, true);
                clueButtons[i] = Hit(frame, "选择线索" + i, 38, 257 + i * 158, 151, 139, () => SelectClue(index));
            }
            clueDetail = Label(frame, "线索详情", "在探索中收录调查记录", 40, 576, 151, 105, 21, Ink);
            PaperButton(frame, "追踪线索", 31, 697, 167, TrackSelected);
            Label(frame, "图例标题", "舆图图例", 1495, 104, 157, 44, 32, Gold, true);
            string[] legends = { "当前位置", "已发现线索", "已探索区域", "待探索区域", "撤离点", "楼层通道" };
            var kinds = new[] { ZH01HudGraphic.Shape.Player, ZH01HudGraphic.Shape.Ring, ZH01HudGraphic.Shape.Ring, ZH01HudGraphic.Shape.Ring, ZH01HudGraphic.Shape.Gate, ZH01HudGraphic.Shape.Stairs };
            for (int i = 0; i < legends.Length; i++) { Icon(frame, legends[i], kinds[i], 1501, 188 + i * 49, 25, 28, i < 2 ? Jade : Gold); Label(frame, "图例字", legends[i], 1537, 193 + i * 49, 120, 30, 20, Paper); }
            Label(frame, "楼层标题", "楼层切换", 1494, 523, 154, 38, 24, Gold);
            PaperButton(frame, "地面", 1494, 575, 154, () => { gesture.ResetView(); Notify("已返回地面舆图"); });
            PaperButton(frame, "上层", 1494, 644, 154, () => { mapStatus.text = "上层地图尚未完成实测，不显示推测定位"; });
            mapHelpLabel=Label(frame, "操作提示", "滚轮 缩放    |    按住左键 拖动    |    M 收起地图", 482, 891, 820, 36, 23, Gold);
            Flat("地图状态底", frame, 230, 849, 1197, 32, new Color(.07f,.16f,.13f,.91f));
            mapStatus = Label(frame, "定位状态", "", 241, 853, 1170, 26, 18, Paper);
            Label(frame, "返回文字", "Esc 返回", 1537, 14, 128, 35, 22, Paper); Hit(frame, "返回游戏", 1520, 0, 152, 52, Back);
            map.SetActive(false);
        }
        void BuildPause(Transform parent)
        {
            pause = Box("暂停", parent, 0, 0, 1672, 941).gameObject; Stretch(pause.GetComponent<RectTransform>());
            var veil = Flat("暂停遮罩", pause.transform, 0, 0, 1672, 941, new Color(.02f,.06f,.05f,.86f)); Stretch(veil.rectTransform); veil.raycastTarget = true;
            var panel = Box("暂停卷页", pause.transform, -250, -260, 500, 520, new Vector2(.5f,.5f)); Art("卷页底", panel, "task", 0, 0, 500, 520);
            Label(panel, "标题", "暂停探索", 75, 116, 370, 51, 37, Ink, true);
            PaperButton(panel, "继续探索", 82, 182, 340, CloseModal);
            PaperButton(panel, "查看舆图", 82, 251, 340, OpenMap);
            var pauseReturn = PaperButton(panel, "保存并返回大厅", 82, 320, 340, () => SetModal(Modal.LeaveConfirm));
            pauseReturnText = pauseReturn.transform.parent.GetComponentInChildren<Text>();
            PaperButton(panel, "退出游戏", 82, 389, 340, () => SetModal(Modal.QuitConfirm));
            confirm = Box("离开确认", parent, 0, 0, 1672, 941).gameObject; Stretch(confirm.GetComponent<RectTransform>());
            var backdrop = Flat("确认遮罩", confirm.transform, 0, 0, 1672, 941, new Color(.02f,.06f,.05f,.94f)); Stretch(backdrop.rectTransform); backdrop.raycastTarget = true;
            var c = Box("确认卷页", confirm.transform, -250, -190, 500, 380, new Vector2(.5f,.5f)); Art("底纸", c, "task", 0, 0, 500, 380);
            departureMessage=Label(c, "确认说明", "", 74, 91, 360, 105, 24, Ink, true);
            var departureAction=PaperButton(c, "确认保存并离开", 82, 207, 340, ConfirmDeparture);
            departureActionText=departureAction.transform.parent.GetComponentInChildren<Text>();
            PaperButton(c, "返回暂停", 82, 276, 340, OpenPause);
            pause.SetActive(false); confirm.SetActive(false);
        }
        void SelectClue(int index)
        {
            if (index >= State.clues.Count) return;
            var c = State.clues[index]; selectedClue = c.id; clueDetail.text = c.title + "\n" + c.detail;
        }
        void TrackSelected()
        {
            if (State.clues.Count == 0) { mapStatus.text = "尚未发现线索，请先调查门楼记录"; return; }
            if (string.IsNullOrEmpty(selectedClue)) SelectClue(0);
            IsTracking = true;
            mapStatus.text = "已追踪调查记录；区域提示不直接揭示隐藏音频位置";
        }
        public void OpenMap() { SetModal(Modal.Map); }
        public void OpenPause() { SetModal(Modal.Pause); }
        public void CloseModal() { SetModal(Modal.None); }
        public void Back()
        {
            if(modal==Modal.Map)SetModal(mapReturn);
            else if(DepartureConfirmationOpen)OpenPause();
            else CloseModal();
        }
        void ConfirmDeparture()
        {
            if(!DepartureConfirmationOpen)return;
            var action=QuitConfirmationOpen?QuitRequested:SaveAndLeaveRequested;
            if(action!=null)action();
            else { OpenPause();Notify("存档控制器尚未接入，未丢弃当前进度"); }
        }
        void SetModal(Modal value)
        {
            if (!canvas) Build();
            if(value==Modal.Map&&modal!=Modal.Map)mapReturn=modal==Modal.Pause?Modal.Pause:Modal.None;
            StopRecording();
            if (!ownsModal && value != Modal.None)
            {
                savedTimeScale = Time.timeScale; savedLock = Cursor.lockState; savedCursor = Cursor.visible; savedAudioPause=AudioListener.pause; ownsModal = true;
                if (manageTimeScale) Time.timeScale = 0;
                AudioListener.pause=true;
                Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
            }
            modal = value; map.SetActive(value == Modal.Map); pause.SetActive(value == Modal.Pause); confirm.SetActive(DepartureConfirmationOpen); hud.SetActive(value == Modal.None);
            if (value == Modal.Pause && pauseReturnText)
                pauseReturnText.text = IsGuestSession ? "返回大厅" : "保存并返回大厅";
            if(DepartureConfirmationOpen)
            {
                departureMessage.fontSize=24;
                departureMessage.text=IsGuestSession?(QuitConfirmationOpen?"退出游戏？\n本次访客进度不会保留。":"返回大厅？\n本次访客进度不会保留。"):(QuitConfirmationOpen?"保存当前进度并退出游戏？":"保存当前进度并返回大厅？");
                if(departureActionText)departureActionText.text=IsGuestSession?(QuitConfirmationOpen?"确认退出游戏":"确认返回大厅"):(QuitConfirmationOpen?"保存并退出游戏":"保存并返回大厅");
            }
            if(support)support.SetActive(value==Modal.Archivist);
            if (value == Modal.None) ReleaseModal();
            if (ModalChanged != null) ModalChanged(value != Modal.None);
        }
        void ReleaseModal()
        {
            if (!ownsModal) return;
            if (manageTimeScale) Time.timeScale = savedTimeScale;
            AudioListener.pause=savedAudioPause;
            Cursor.lockState = savedLock; Cursor.visible = savedCursor; ownsModal = false;
        }
        void StopRecording() { if (!heldRecording) return; heldRecording = false; if (RecordingRequested != null) RecordingRequested(false); }
        void RequestLure() { if (!Paused && State.health > 0 && State.lureCooldown <= 0) { if (LureRequested != null) LureRequested(); else Notify("诱声技能尚未绑定到角色"); } }
        void RequestJam() { if (!Paused && State.health > 0 && State.jamCooldown <= 0) { if (JamRequested != null) JamRequested(); else Notify("扰频技能尚未绑定到角色"); } }
        void RequestInventory() { if (InventoryRequested != null) InventoryRequested(); else Notify("行囊控制器尚未接入"); }
        KeyCode Key(string action,KeyCode fallback){return KeyResolver!=null?KeyResolver(action):fallback;}
        string KeyText(string action,KeyCode fallback)
        {
            var key=Key(action,fallback);
            return key==KeyCode.Mouse0?"左键":key==KeyCode.Mouse1?"右键":key==KeyCode.Mouse2?"中键":key==KeyCode.Space?"空格":key==KeyCode.LeftShift||key==KeyCode.RightShift?"Shift":key==KeyCode.LeftControl||key==KeyCode.RightControl?"Ctrl":key.ToString();
        }
        void Update()
        {
            if(ExternalInputBlocked)return;
            if (Input.GetKeyDown(KeyCode.Escape)) { if (modal == Modal.None) OpenPause(); else Back(); }
            else if (Input.GetKeyDown(Key("map",KeyCode.M))) { if (MapOpen) Back(); else if(modal==Modal.None||modal==Modal.Pause)OpenMap(); }
            if (!Paused)
            {
                if (Input.GetKeyDown(Key("active1",KeyCode.F))) RequestLure(); if (Input.GetKeyDown(Key("active2",KeyCode.R))) RequestJam(); if (Input.GetKeyDown(Key("inventory",KeyCode.I))) RequestInventory();
                for (int i = 0; i < 3; i++) if (Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha1 + i))) { StopRecording(); if (ToneRequested != null) ToneRequested(i); }
                if (Input.GetKeyDown(Key("interact",KeyCode.E)) && State.canRecord && State.health > 0 && RecordingRequested != null) { heldRecording = true; RecordingRequested(true); }
            }
            if (Input.GetKeyUp(Key("interact",KeyCode.E)) || !State.canRecord || State.health <= 0) StopRecording();
            if (notice.activeSelf && Time.unscaledTime >= noticeUntil) notice.SetActive(false);
            Refresh();
        }
        public void Refresh()
        {
            if (!canvas) return;
            chapter.text = State.chapter; headline.text = State.objectiveTitle; objective.text = State.objective;
            if(clueProgress)clueProgress.text = State.clueCount + "/" + State.clueRequired;
            if(mainProgress)mainProgress.text = State.mainRecorded ? "1/1" : "0/1";
            float health = State.maxHealth > 0 ? Mathf.Clamp01(State.health / State.maxHealth) : 0;
            healthFill.rectTransform.sizeDelta = new Vector2(HealthWidth * health, 12); healthText.text = Mathf.CeilToInt(State.health) + "/" + Mathf.CeilToInt(State.maxHealth); status.text = State.status;
            regionText.text = State.region; interaction.text = State.recording ? "正在录音" : State.canRecord ? KeyText("interact",KeyCode.E)+" 按住录音" : State.interaction;
            bool contextual=State.recording||State.canRecord||(!string.IsNullOrEmpty(State.interaction)&&State.interaction!="靠近声源后录音"&&(!State.interaction.Contains("归档")||State.mainRecorded));
            interaction.gameObject.SetActive(contextual);
            recordFill.gameObject.SetActive(State.recording);recordFill.rectTransform.sizeDelta = new Vector2(109 * Mathf.Clamp01(State.recordingProgress), 3);
            for (int i = 0; i < 3; i++) toneSelection[i].color = State.tone == i ? new Color(.22f,.75f,.56f,.62f) : Color.clear;
            lureText.text = State.lureCooldown > 0 ? Mathf.CeilToInt(State.lureCooldown) + "s" : ""; jamText.text = State.jamCooldown > 0 ? Mathf.CeilToInt(State.jamCooldown) + "s" : "";
            if (shownSkillOne != State.skillOneId) { shownSkillOne = State.skillOneId; skillOneArt.sprite = LoadSprite(State.skillOneId == "pulse" ? "v03_pulse" : "v03_lure");lureFill.sprite=skillOneArt.sprite; }
            if (shownSkillTwo != State.skillTwoId) { shownSkillTwo = State.skillTwoId; skillTwoArt.sprite = LoadSprite(State.skillTwoId == "pulse" ? "v03_pulse" : "v03_lure");jamFill.sprite=skillTwoArt.sprite; }
            skillOneKey.text=KeyText("active1",KeyCode.F);skillTwoKey.text=KeyText("active2",KeyCode.R);
            skillOneLabel.text = State.skillOneId == "pulse" ? "扰频" : "诱声";
            skillTwoLabel.text = State.skillTwoId == "pulse" ? "扰频" : "诱声";
            minimapKeyLabel.text=KeyText("map",KeyCode.M)+" 地图";bagKeyLabel.text=KeyText("inventory",KeyCode.I)+" 背包";
            attackKeyLabel.text=KeyText("attack",KeyCode.Mouse0)+" 攻击";jumpKeyLabel.text=KeyText("jump",KeyCode.Space)+" 跳跃";
            mapHelpLabel.text="滚轮 缩放    |    按住左键 拖动    |    "+KeyText("map",KeyCode.M)+" 收起地图";
            lureFill.fillAmount = State.lureDuration > 0 ? Mathf.Clamp01(State.lureCooldown / State.lureDuration) : 0; jamFill.fillAmount = State.jamDuration > 0 ? Mathf.Clamp01(State.jamCooldown / State.jamDuration) : 0;
            lureButton.interactable = State.health > 0 && State.lureCooldown <= 0; jamButton.interactable = State.health > 0 && State.jamCooldown <= 0;
            if (monitoredAudio && monitoredAudio.isPlaying) { monitoredAudio.GetOutputData(audioSamples, 0); wave.samples = audioSamples; } else wave.samples = null; wave.Refresh();
            for (int i = 0; i < 2; i++) { clueTitles[i].text = i < State.clues.Count ? State.clues[i].title : "尚未发现"; clueButtons[i].interactable = i < State.clues.Count; clueIllustrations[i].SetActive(i < State.clues.Count); }
            Vector2 uv = default(Vector2);
            bool ready = State.hasPlayerPosition && mapProjection && mapProjection.TryProject(State.playerPosition, ArtworkRevision, out uv);
            bool navigationReady = navigationVerified && navigationMap && State.hasPlayerPosition && navigationBounds.size.x > 0 && navigationBounds.size.z > 0;
            playerDot.gameObject.SetActive(ready); miniDot.gameObject.SetActive(ready || navigationReady);
            if (ready)
            {
                playerDot.rectTransform.anchoredPosition = new Vector2(uv.x * 1240, -(1 - uv.y) * 888);
                // Perspective-map direction is derived from a projected world-space forward step.
                Vector2 forwardUV;
                Vector3 next = State.playerPosition + Quaternion.Euler(0, State.playerYaw, 0) * Vector3.forward * .2f;
                float angle = 0;
                if (mapProjection.TryProject(next, ArtworkRevision, out forwardUV)) { var d = forwardUV - uv; angle = -Mathf.Atan2(d.x * 1240, d.y * 888) * Mathf.Rad2Deg; }
                playerDot.rectTransform.localRotation = Quaternion.Euler(0, 0, angle);
                float crop = .32f; var rect = new Rect(Mathf.Clamp(uv.x - crop / 2, 0, 1 - crop), Mathf.Clamp(uv.y - crop / 2, 0, 1 - crop), crop, crop);
                miniArt.uvRect = rect; miniDot.rectTransform.anchoredPosition = new Vector2((uv.x - rect.x) / crop * MiniWidth, -(1 - (uv.y - rect.y) / crop) * MiniHeight); miniDot.rectTransform.localRotation = playerDot.rectTransform.localRotation;
            }
            if (navigationReady)
            {
                var p = State.playerPosition; var bounds = navigationBounds;
                Vector2 ortho = new Vector2((p.x - bounds.min.x) / bounds.size.x, (p.z - bounds.min.z) / bounds.size.z);
                if (ortho.x < 0 || ortho.x > 1 || ortho.y < 0 || ortho.y > 1) miniDot.gameObject.SetActive(false);
                else
                {
                    // Orthographic surveyed minimap is independent of the perspective art projection.
                    float width = Mathf.Min(1, 70 / bounds.size.x), height = Mathf.Min(1, (70*MiniHeight/MiniWidth) / bounds.size.z);
                    var crop = new Rect(Mathf.Clamp(ortho.x - width / 2, 0, 1 - width), Mathf.Clamp(ortho.y - height / 2, 0, 1 - height), width, height);
                    miniArt.texture = navigationMap; miniArt.uvRect = crop;
                    miniDot.rectTransform.pivot = new Vector2(.5f,.5f);
                    miniDot.rectTransform.anchoredPosition = new Vector2((ortho.x-crop.x)/width*MiniWidth,-(1-(ortho.y-crop.y)/height)*MiniHeight);
                    miniDot.rectTransform.localRotation = Quaternion.Euler(0,0,-State.playerYaw);
                }
            }
            if (!IsTracking && !ready) mapStatus.text = navigationReady ? "小地图使用实测坐标；建筑大图的透视定位仍待逐点核对" : "建筑舆图 · 玩家定位等待 Unity 实测校准；不显示推测坐标";
        }
        void OnApplicationFocus(bool focus) { if (!focus && autoPauseOnFocusLost) { StopRecording(); if (canvas && modal == Modal.None) OpenPause(); } }
        void LateUpdate()
        {
            if (!canvas || !mapFrame) return;
            var size = canvas.GetComponent<RectTransform>().rect.size;
            float scale = Mathf.Min(size.x / 1672, size.y / 941);
            mapFrame.localScale = Vector3.one * scale;
            mapFrame.anchoredPosition = new Vector2(-836, 470.5f) * scale;
        }
        void OnDisable()
        {
            StopRecording(); ReleaseModal(); modal = Modal.None;
            if (map) map.SetActive(false); if (pause) pause.SetActive(false); if (confirm) confirm.SetActive(false); if (hud) hud.SetActive(true);
            if(support)support.SetActive(false);
            if (ModalChanged != null) ModalChanged(false);
        }
        void OnDestroy() { ReleaseModal(); foreach (var s in ownedSprites) if (s) Destroy(s); }
    }
}
