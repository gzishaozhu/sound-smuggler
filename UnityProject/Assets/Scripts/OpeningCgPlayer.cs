using System;
using System.IO;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using UnityEngine.Video;

namespace SoundSmuggler
{
    // Local bundled video, never a panorama/scene replacement and never a remote URL.
    public sealed class OpeningCgPlayer : MonoBehaviour
    {
        public const string RelativeVideo = "Cinematics/Opening.mp4";
        public static string TestUrl; // Honoured only under isolated ArchiveProfiles test storage.
        public bool HasFrames { get; private set; }
        public bool Failed { get; private set; }
        public long PresentedFrame => player ? player.frame : -1;
        public bool IsPaused => paused && player && player.isPaused;
        public bool AudioEnabled => player && player.controlledAudioTrackCount > 0 && source && source.isActiveAndEnabled;
        public string FailureReason { get; private set; }
        public float SampleAudioRms()
        {
            if(!source)return 0;
            source.GetOutputData(audioSamples,0);float power=0;
            foreach(float sample in audioSamples)power+=sample*sample;
            return Mathf.Sqrt(power/audioSamples.Length);
        }
        readonly float[] audioSamples=new float[1024];
        VideoPlayer player;
        AudioSource source;
        RenderTexture target;
        Action finished;
        Text status;
        Button retry, recoverySkip;
        GameObject pauseMenu;
        public bool PauseMenuVisible => pauseMenu && pauseMenu.activeInHierarchy;
        Font controlFont;
        bool done, paused;
        float started, lastProgress;
        long lastFrame = -1;

        public void Begin(Font font, float soundVolume, Action onFinished)
        {
            finished = onFinished;
            if(EventSystem.current)EventSystem.current.SetSelectedGameObject(null);
            var cv = gameObject.AddComponent<Canvas>();cv.renderMode = RenderMode.ScreenSpaceOverlay;cv.sortingOrder = 10000;
            var scaler = gameObject.AddComponent<CanvasScaler>();scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1600, 900);
            gameObject.AddComponent<GraphicRaycaster>();
            var bg = new GameObject("Black letterbox", typeof(RectTransform), typeof(Image));bg.transform.SetParent(transform, false);
            Stretch(bg.GetComponent<RectTransform>());bg.GetComponent<Image>().color = Color.black;
            var picture = new GameObject("Movie", typeof(RectTransform), typeof(RawImage), typeof(AspectRatioFitter));picture.transform.SetParent(bg.transform, false);
            var fit = picture.GetComponent<AspectRatioFitter>();fit.aspectMode = AspectRatioFitter.AspectMode.FitInParent;fit.aspectRatio = 16f/9f;
            picture.GetComponent<RawImage>().raycastTarget = false;
            target = new RenderTexture(1920, 1080, 0, RenderTextureFormat.ARGB32);target.Create();
            var previous = RenderTexture.active;RenderTexture.active = target;GL.Clear(true, true, Color.black);RenderTexture.active = previous;
            picture.GetComponent<RawImage>().texture = target;
            status = MakeText("Status", font, "正在准备开场影片…", new Vector2(.5f,.5f), new Vector2(950,110), Vector2.zero);
            controlFont = Font.CreateDynamicFontFromOSFont(new[]{"Source Han Serif SC","Songti SC","SimSun","Microsoft YaHei UI"},40);
            BuildControls(controlFont?controlFont:font);
            retry = MakeButton("重试CG", "重新播放", font, new Vector2(.5f,.5f), new Vector2(0,-90), Prepare);
            retry.gameObject.SetActive(false);
            recoverySkip = MakeButton("异常跳过CG","跳过影片",font,new Vector2(.5f,.5f),new Vector2(0,-149),FinishSkipped);
            recoverySkip.gameObject.SetActive(false);
            source = gameObject.AddComponent<AudioSource>();source.playOnAwake = false;source.ignoreListenerPause = true;
            source.spatialBlend = 0;source.volume = Mathf.Clamp01(soundVolume);
            player = gameObject.AddComponent<VideoPlayer>();player.playOnAwake = false;player.isLooping = false;
            player.source = VideoSource.Url;player.renderMode = VideoRenderMode.RenderTexture;player.targetTexture = target;
            player.waitForFirstFrame = true;player.skipOnDrop = true;player.timeUpdateMode = VideoTimeUpdateMode.UnscaledGameTime;
            player.audioOutputMode = VideoAudioOutputMode.AudioSource;player.controlledAudioTrackCount = 1;
            player.EnableAudioTrack(0,true);player.SetTargetAudioSource(0,source);
            player.prepareCompleted += Prepared;player.loopPointReached += Ended;player.errorReceived += Error;
            Prepare();
        }

        void Prepare()
        {
            if (done) return;
            Failed = false;HasFrames = false;paused=false;FailureReason = "";lastFrame = -1;started = lastProgress = Time.realtimeSinceStartup;
            RefreshControls();
            status.text = "正在准备开场影片…";status.gameObject.SetActive(true);retry.gameObject.SetActive(false);recoverySkip.gameObject.SetActive(false);
            player.Stop();
            string path = ArchiveProfiles.IsTest && !string.IsNullOrEmpty(TestUrl) ? TestUrl : Path.Combine(Application.streamingAssetsPath,RelativeVideo);
            if (!File.Exists(path)) { Error(player,"影片文件缺失");return; }
            player.url = new Uri(Path.GetFullPath(path)).AbsoluteUri;
            player.Prepare();
            Debug.Log("OPENING_CG_PREPARE " + RelativeVideo);
        }
        void Prepared(VideoPlayer v) { if (done || Failed) return;lastProgress = Time.realtimeSinceStartup;v.Play();Debug.Log("OPENING_CG_PLAY audioTracks="+v.audioTrackCount); }
        void Ended(VideoPlayer v) { if (!HasFrames) { Error(v,"影片未输出画面");return; }Finish("ended"); }
        void Error(VideoPlayer v, string message)
        {
            if (done || Failed) return;Failed = true;paused=false;FailureReason = message;if(player)player.Stop();
            RefreshControls();
            status.text = "暂时无法播放开场影片\n可以重试，或跳过影片进入第一章。";
            status.gameObject.SetActive(true);retry.gameObject.SetActive(true);recoverySkip.gameObject.SetActive(true);
            Debug.LogWarning("OPENING_CG_ERROR " + message);
        }
        void Update()
        {
            if (done) return;
            if (Input.GetKeyDown(KeyCode.Escape)) { FinishSkipped();return; }
            if (Input.GetKeyDown(KeyCode.Space)) TogglePause();
            if (Failed || !player) return;
            if (paused) return;
            if (player.frame >= 0 && player.frame != lastFrame)
            {
                lastFrame = player.frame;HasFrames = true;lastProgress = Time.realtimeSinceStartup;status.gameObject.SetActive(false);
            }
            float now = Time.realtimeSinceStartup;
            if ((!HasFrames && now-started>45) || (HasFrames && now-lastProgress>20)) Error(player,"影片准备或解码超时");
        }
        internal void TogglePause()
        {
            if(done||Failed||!HasFrames||!player||!player.isPrepared)return;
            if(paused){lastProgress=Time.realtimeSinceStartup;player.Play();paused=false;}
            else{player.Pause();paused=true;}
            RefreshControls();
        }
        void BuildControls(Font font)
        {
            var a=new Vector2(.5f,.5f);
            pauseMenu=new GameObject("序章暂停菜单",typeof(RectTransform));pauseMenu.transform.SetParent(transform,false);
            Stretch(pauseMenu.GetComponent<RectTransform>());
            var shade=new GameObject("局部暗场",typeof(RectTransform),typeof(OpeningCgPauseShade));
            shade.transform.SetParent(pauseMenu.transform,false);
            var sr=shade.GetComponent<RectTransform>();sr.anchorMin=sr.anchorMax=a;sr.sizeDelta=new Vector2(920,570);sr.anchoredPosition=new Vector2(0,-151);
            shade.GetComponent<OpeningCgPauseShade>().raycastTarget=false;
            MenuText(font,"序 章 已 暂 停",42,new Vector2(0,-76),new Vector2(440,62));
            Ornament(new Vector2(-64,-122),new Vector2(103,1),0);
            Ornament(new Vector2(64,-122),new Vector2(103,1),0);
            Ornament(new Vector2(0,-122),new Vector2(8,8),45);
            var resume=MakeButton("暂停CG","继续播放",font,a,new Vector2(-12,-192),TogglePause,true);
            var skip=MakeButton("跳过CG","跳过序章",font,a,new Vector2(-12,-257),FinishSkipped);
            foreach(var b in new[]{resume,skip})b.transform.SetParent(pauseMenu.transform,false);
            var rr=resume.GetComponent<RectTransform>();rr.sizeDelta=new Vector2(310,52);
            var rim=resume.GetComponent<ArchiveRoundedImage>();rim.radius=26;rim.color=new Color32(184,151,98,255);
            var inset=new GameObject("墨绿按钮内面",typeof(RectTransform),typeof(ArchiveRoundedImage));
            inset.transform.SetParent(resume.transform,false);inset.transform.SetAsFirstSibling();
            var ir=inset.GetComponent<RectTransform>();Stretch(ir);ir.offsetMin=new Vector2(1.5f,1.5f);ir.offsetMax=-ir.offsetMin;
            var face=inset.GetComponent<ArchiveRoundedImage>();face.radius=25;face.color=new Color32(18,39,32,255);face.raycastTarget=false;
            resume.targetGraphic=face;
            skip.image.color=new Color32(24,33,30,24);
            resume.GetComponentInChildren<Text>().fontSize=29;skip.GetComponentInChildren<Text>().fontSize=24;
            MenuText(font,"Space",19,new Vector2(193,-192),new Vector2(80,36));
            MenuText(font,"Esc",18,new Vector2(122,-257),new Vector2(66,34));
            MenuIcon(new Vector2(-95,-192),false);
            MenuIcon(new Vector2(-86,-257),true);
            pauseMenu.SetActive(false);
        }
        void MenuText(Font font,string text,int size,Vector2 at,Vector2 bounds)
        {
            var t=MakeText(text,font,text,new Vector2(.5f,.5f),bounds,at);
            t.transform.SetParent(pauseMenu.transform,false);t.fontSize=size;
        }
        void Ornament(Vector2 at,Vector2 size,float degrees)
        {
            var go=new GameObject("金线",typeof(RectTransform),typeof(Image));go.transform.SetParent(pauseMenu.transform,false);
            var r=go.GetComponent<RectTransform>();r.anchoredPosition=at;r.sizeDelta=size;r.localRotation=Quaternion.Euler(0,0,degrees);
            var i=go.GetComponent<Image>();i.color=new Color32(188,156,108,215);i.raycastTarget=false;
        }
        void MenuIcon(Vector2 at,bool doubleChevron)
        {
            var go=new GameObject("影片操作图标",typeof(RectTransform),typeof(OpeningCgPauseIcon));go.transform.SetParent(pauseMenu.transform,false);
            var r=go.GetComponent<RectTransform>();r.anchoredPosition=at;r.sizeDelta=new Vector2(22,20);
            var icon=go.GetComponent<OpeningCgPauseIcon>();icon.chevron=doubleChevron;icon.color=new Color32(231,211,173,255);icon.raycastTarget=false;
        }
        void RefreshControls()
        {
            if(pauseMenu)pauseMenu.SetActive(paused&&!Failed);
        }
        public void FinishSkipped() { Finish(Failed?"error-skipped":"skipped"); }
        void Finish(string reason)
        {
            if (done) return;done = true;ReleaseMedia();
            Debug.Log("OPENING_CG_FINISH " + reason);
            gameObject.SetActive(false);var callback = finished;finished = null;
            Destroy(gameObject);callback?.Invoke();
        }
        void ReleaseMedia()
        {
            if(player){player.prepareCompleted-=Prepared;player.loopPointReached-=Ended;player.errorReceived-=Error;player.Stop();player.targetTexture=null;}
            if(source)source.Stop();
            if(target){target.Release();Destroy(target);target=null;}
        }
        void OnDestroy(){ReleaseMedia();if(controlFont)Destroy(controlFont);}
        static void Stretch(RectTransform r){r.anchorMin=Vector2.zero;r.anchorMax=Vector2.one;r.offsetMin=r.offsetMax=Vector2.zero;}
        Text MakeText(string name,Font font,string value,Vector2 anchor,Vector2 size,Vector2 offset)
        {
            var go=new GameObject(name,typeof(RectTransform),typeof(Text));go.transform.SetParent(transform,false);
            var r=go.GetComponent<RectTransform>();r.anchorMin=r.anchorMax=anchor;r.anchoredPosition=offset;r.sizeDelta=size;
            var t=go.GetComponent<Text>();t.font=font;t.text=value;t.fontSize=23;t.color=new Color(.92f,.87f,.73f);t.alignment=TextAnchor.MiddleCenter;t.raycastTarget=false;return t;
        }
        Button MakeButton(string name,string label,Font font,Vector2 anchor,Vector2 offset,Action action,bool rounded=false)
        {
            var go=new GameObject(name,typeof(RectTransform),rounded?typeof(ArchiveRoundedImage):typeof(Image),typeof(Button));go.transform.SetParent(transform,false);
            var r=go.GetComponent<RectTransform>();r.anchorMin=r.anchorMax=anchor;r.anchoredPosition=offset;r.sizeDelta=new Vector2(230,50);
            go.GetComponent<Image>().color=new Color(.05f,.065f,.06f,.84f);
            // Space is also a legacy Submit binding. These controls use explicit
            // Space/Esc shortcuts and pointer clicks, not implicit selection.
            var b=go.GetComponent<Button>();var nav=b.navigation;nav.mode=Navigation.Mode.None;b.navigation=nav;
            b.onClick.AddListener(()=>action());
            var t=MakeText(name+" label",font,label,anchor,new Vector2(225,46),offset);
            t.transform.SetParent(go.transform,false);t.rectTransform.anchorMin=t.rectTransform.anchorMax=new Vector2(.5f,.5f);t.rectTransform.anchoredPosition=Vector2.zero;
            return b;
        }
    }
    sealed class OpeningCgPauseShade : MaskableGraphic
    {
        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();var r=rectTransform.rect;
            v.AddVert(r.center,new Color32(5,10,13,226),Vector2.zero);
            const int sides=40;
            for(int ring=0;ring<2;ring++)
            for(int i=0;i<sides;i++)
            {
                float a=i*2*Mathf.PI/sides,k=ring==0?.51f:1;
                v.AddVert(r.center+new Vector2(Mathf.Cos(a)*r.width,Mathf.Sin(a)*r.height)*(.5f*k),
                    new Color32(5,10,13,ring==0?(byte)165:(byte)0),Vector2.zero);
            }
            for(int i=0;i<sides;i++)
            {
                int a=1+i,b=1+(i+1)%sides;
                v.AddTriangle(0,a,b);v.AddTriangle(a,a+sides,b+sides);v.AddTriangle(a,b+sides,b);
            }
        }
    }
    sealed class OpeningCgPauseIcon : MaskableGraphic
    {
        public bool chevron;
        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();
            if(!chevron)
            {
                v.AddVert(new Vector2(-5,-8),color,Vector2.zero);
                v.AddVert(new Vector2(-5,8),color,Vector2.zero);
                v.AddVert(new Vector2(8,0),color,Vector2.zero);v.AddTriangle(0,1,2);return;
            }
            for(int x=-9;x<=-1;x+=8)
            {
                Segment(v,new Vector2(x,7),new Vector2(x+7,0));
                Segment(v,new Vector2(x+7,0),new Vector2(x,-7));
            }
        }
        void Segment(VertexHelper v,Vector2 a,Vector2 b)
        {
            int n=v.currentVertCount;var d=b-a;var p=new Vector2(-d.y,d.x).normalized;
            v.AddVert(a-p,color,Vector2.zero);v.AddVert(a+p,color,Vector2.zero);
            v.AddVert(b+p,color,Vector2.zero);v.AddVert(b-p,color,Vector2.zero);
            v.AddTriangle(n,n+1,n+2);v.AddTriangle(n,n+2,n+3);
        }
    }
}
