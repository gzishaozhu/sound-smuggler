using System;
using System.IO;
using System.Text;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;
using UnityEngine.EventSystems;

namespace SoundSmuggler
{
    // New environments run independently of the original slice's hard-coded coordinates.
    public sealed class ChapterExpedition : MonoBehaviour
    {
        public int chapter;
        public readonly ArchiveRunEvidence RunEvidence=new ArchiveRunEvidence();
        public void RestoreRunSnapshot(ArchiveRunSnapshot snapshot){
            if(snapshot==null||!snapshot.Valid()||snapshot.sceneId!=gameObject.scene.name)return;
            for(int i=0;i<3;i++){solved[i]=(snapshot.completedMask&(1<<i))!=0;sampled[i]=(snapshot.sampleMask&(1<<i))!=0;}
            band=snapshot.selectedBand;rhythm=snapshot.selectedRhythm;intensity=snapshot.selectedIntensity;
            RunEvidence.RestoreFrom(snapshot.evidence);
            if(chapter==2&&(snapshot.completedMask&1)!=0)RunEvidence.cabinetOpened=true;
        }
        CharacterController body;
        Camera view;
        Text heading, objective, hint, status;
        Image progress;
        GameObject pausePanel, lift;
        Material amber, cyan;
        Vector3[] nodes;
        bool[] solved = new bool[3];
        float[] charge = new float[3];
        bool[] recordingNoiseSent=new bool[3];
        int band = 1;
        int rhythm, intensity=2;
        int broadcastRoute;
        readonly BroadcastFinaleSequence finale=new BroadcastFinaleSequence();
        public int FinaleStep=>finale.Step;
        public float FinaleRemaining=>finale.Remaining;
        public bool SendingFinale=>chapter==2&&nodes!=null&&NearestNode()==2&&sampled[2]&&(ArchiveMask&3)==3&&!finale.Ready;
        public int BroadcastRoute=>broadcastRoute;
        public BroadcastDiversion Diversion {get;private set;}
        public BroadcastInvestigation Investigation {get;private set;}
        public BroadcastOptionalDevice OptionalDevice {get;private set;}
        public bool IsRunActive=>body&&!paused&&!finished;
        public bool AutomatedTraversal=>testing;
        public bool SendingDiversion=>chapter==2&&nodes!=null&&NearestNode()>=0&&NearestNode()<2&&sampled[NearestNode()]&&broadcastRoute!=BroadcastRouting.RequiredRoute(NearestNode());
        public void ToggleBroadcastRoute(){if(chapter==2&&!paused&&!finished){broadcastRoute=1-broadcastRoute;acousticFeedback="线路切换："+BroadcastRouting.RouteName(broadcastRoute);feedbackUntil=elapsed+3;}}
        bool[] sampled=new bool[3];
        AudioSource samplePlayer;
        public AudioSource SamplePlayback=>samplePlayer;
        AudioClip[] sampleClips=new AudioClip[3];
        ArchiveProp[] terminalModels=new ArchiveProp[3];
        string acousticFeedback="";
        float feedbackUntil;
        public int SelectedBand => band;
        public int SelectedRhythm => rhythm;
        public int SelectedIntensity => intensity;
        ArchiveV20Progression Progression => ArchiveV20Progression.ForSession(ArchiveFrontEnd.Active && ArchiveFrontEnd.Instance.IsGuest);
        ArchiveResolvedStats entryStats;bool entryStatsReady;
        public ArchiveResolvedStats EntryStats {
            get {
                if(!entryStatsReady){
                    string error;
                    if(!ArchiveLoadoutResolver.TryBuildLedger(Progression,out entryStats,out error))
                        ArchiveLoadoutResolver.TryBuild(new ArchiveLoadoutSnapshot(),out entryStats,out error);
                    entryStatsReady=true;
                }
                return entryStats;
            }
        }
        float CalibrationSeconds => chapter==2?EntryStats.benchmarkCalibration:EntryStats.normalCalibration;
        public float Calibration01 { get {int n=NearestNode();return n<0?0:Mathf.Clamp01(charge[n]/CalibrationSeconds);} }
        public int SampleMask {get{int mask=0;for(int i=0;i<3;i++)if(sampled[i])mask|=1<<i;return mask;}}
        public Vector3 PlayerPosition=>body?body.transform.position:Spawn;
        public float Noise01=>samplePlayer&&samplePlayer.isPlaying?1:body?Mathf.Clamp01(new Vector2(body.velocity.x,body.velocity.z).magnitude/5.2f)*(Survival&&Survival.Quiet?.2f:1)*EntryStats.noiseMultiplier:0;
        public Vector3[] MapNodes=>nodes;
        public ChapterSurvival Survival {get;private set;}
        public ArchiveSupportingActors SupportingActors {get;private set;}
        public void TrySampleNearest(){if(paused||finished)return;int node=NearestNode();if(node<0)return;
            if(SendingDiversion&&Diversion){samplePlayer.Stop();bool sent=Diversion.Activate(broadcastRoute,sampleClips[node]);acousticFeedback=sent?"分流已启动14秒：切回录音线路，配置并录制。遮蔽录音声不等于隐身，避开守卫视线。":"扬声器冷却 "+Mathf.CeilToInt(Diversion.State.Cooldown)+" 秒；仍可正常录音。";feedbackUntil=elapsed+7;return;}
            if(chapter==2&&node==2&&sampled[2]&&(ArchiveMask&3)==3&&!finale.Ready){PlayFinaleLayer();return;}Sample(node);}
        void PlayFinaleLayer(){
            int track=band-1;
            if((SampleMask&(1<<track))==0){acousticFeedback="尚未采集此声部，先到对应终端采样。";feedbackUntil=elapsed+4;return;}
            Vector3 speaker=nodes[broadcastRoute==1?1:0]+Vector3.up*1.2f;
            ProceduralAudio.PlayOneShot(speaker,sampleClips[track],.65f);
            if(Survival)Survival.Heard(speaker);
            bool accepted=finale.Submit(band,broadcastRoute);
            acousticFeedback=!accepted?"合奏顺序或线路不符，组合已复位；已归档声音保留。M 查看调度便签。":finale.Ready?"三声部接通。恢复高频、短令、强声及 A 主干，按住 E 录制总线。":"合奏接入 "+finale.Step+" / 3；切换下一声部及线路，再按 Q 发送。";
            feedbackUntil=elapsed+7;
        }
        public void SelectSound(int value){if(!paused)band=Mathf.Clamp(value,1,3);}
        public void CycleSound(bool cycleRhythm){if(paused)return;if(cycleRhythm)rhythm=(rhythm+1)%3;else intensity=intensity%3+1;}
        float pitch, velocity, heat, elapsed;
        bool paused, lifting, finished, testing, weatherEnabled = true;
        Mesh rainMesh;
        Renderer rainRenderer;
        Vector3[] rainVerts;
        System.Random random = new System.Random(79);
        Light sun;
        AudioSource ambience;
        readonly List<Mesh> ownedMeshes = new List<Mesh>();
        readonly List<Material> ownedMaterials = new List<Material>();
        public int ArchiveMask { get { int mask=0;for(int i=0;i<3;i++)if(solved[i])mask|=1<<i;return mask; } }
        public string ArchiveGoal => objective ? objective.text : "加载章节";
        public string ArchiveHint => (hint ? hint.text : "");
        public string ContextFeedback=>elapsed<feedbackUntil?acousticFeedback:"";
        public string InteractionPrompt {get {if(SupportingActors&&SupportingActors.ServicePrompt.Length>0)return SupportingActors.ServicePrompt;int n=NearestNode();if(lifting)return "升降台运行中";if(n>=0)return solved[n]?"档案已复原":!sampled[n]?"Q  采集并试听声音":"按住 E 校准  "+Mathf.RoundToInt(Calibration01*100)+"%   ·   Q 重听";if(AtLift)return "E  使用升降台";return "";}}
        public string CurrentPhase { get { var p=ModernPhase(); return p.Length==0 ? (SolvedCount==3?"撤离":"调查") : p; } }
        public int SolvedCountPublic { get { return SolvedCount; } }
        float extractionCharge, alarmTimer;
        bool extractionStarted, extractionAlarm;
        float extractionHealth;
        public float Extraction01=>Mathf.Clamp01(extractionCharge/4f);
        public bool AtExtraction => body && SolvedCount==3 && !lifting && Vector3.Distance(body.transform.position,chapter==2?new Vector3(0,.2f,-18):Spawn)<2;
        public bool TryExtract(){if(paused||finished||!AtExtraction)return false;if(chapter==2&&extractionCharge<4){if(!extractionStarted){extractionStarted=true;extractionHealth=Survival?Survival.Health:100;}return false;}Complete();return true;}
        void TickExtraction(float dt)
        {
            if(chapter!=2||SolvedCount!=3||paused||finished)return;
            alarmTimer-=dt;
            if(!extractionAlarm||alarmTimer<=0){
                if(!extractionAlarm){acousticFeedback="总线归档完成，撤离广播启动。乘升降台回地面，按 E 准备撤离；受击或离开会中断。";feedbackUntil=elapsed+8;ProceduralAudio.PlayOneShot(body.transform.position,ProceduralAudio.CreateSweep("Evacuation alarm",440,660,.5f),.25f);}
                extractionAlarm=true;alarmTimer=6;if(Survival)Survival.EmitSound(new Vector3(0,.2f,-18));
            }
            if(!extractionStarted)return;
            if(!AtExtraction||(Survival&&Survival.Health<extractionHealth)){extractionStarted=false;extractionCharge=0;acousticFeedback="撤离准备中断：留在地面升降台、避免受击，按 E 重试。声音档案保留。";feedbackUntil=elapsed+5;return;}
            extractionCharge=Mathf.Min(4,extractionCharge+dt);
            if(extractionCharge>=4)TryExtract();
        }
        public string RecorderStatus {
            get {
                if(lifting)return "升降中，请稍候";
                if(AtExtraction)return extractionStarted?"撤离准备 "+Mathf.CeilToInt(4-extractionCharge)+"秒 · 留在区域并避免受击":"按 E 准备撤离 · 坚守 4 秒";
                if(SolvedCount==3)return chapter==2?"广播警报已触发 · 乘升降台回地面撤离":"返回入口撤离";
                int n=NearestNode();if(n<0)return "寻找声源 · M 查看调查记录";
                if(SendingDiversion)return "Q 启动异路扬声器 · 再切回原线路录音";
                if(solved[n])return "此段已归档 · 寻找下一段";
                if(chapter==2&&n==2&&sampled[2]&&(ArchiveMask&3)==3&&!finale.Ready)return "合奏校验 "+finale.Step+" / 3 · 选频段与线路，Q 发送；M 查便签";
                if(chapter==2){string blocked=BroadcastRouting.BlockReason(n,SampleMask,ArchiveMask,broadcastRoute);if(blocked.Length>0)return blocked;}
                var recipe=AcousticRecipe.For(chapter,n);
                if(band!=recipe.band)return "频段不符 · 滚轮或 1/2/3 调整";
                if(rhythm!=recipe.rhythm)return "节奏不符 · Z 调整，Q 重听";
                if(intensity!=recipe.intensity)return "强度不符 · X 调整";
                if(heat>.9f)return "干扰过高 · 暂停录制等待冷却";
                string shield=Diversion&&Diversion.State.Masks(n)?" · 声学遮蔽 "+Mathf.CeilToInt(Diversion.State.Remaining)+"秒":"";
                return (Calibration01>0?"正在录音 · 保持按住 E":"配置通过 · 按住 E 录音")+shield;
            }
        }
        public BroadcastSurvey Survey {get;private set;}
        string ModernPhase()
        {
            if(chapter!=1&&chapter!=2)return "";
            if(SolvedCount==3)return "撤离";
            int recorded=0;for(int i=0;i<3;i++)if(sampled[i])recorded++;
            if(recorded==0)return "调查";
            int nearby=NearestNode();
            if(nearby>=0&&!solved[nearby]&&charge[nearby]>.02f)return "录音";
            return "配置";
        }
        public void SetArchivePaused(bool value) { paused=value;Lock(!value); }
        public static void Launch(int number)
        {
            var g = new GameObject("Chapter " + number + " Expedition");
            var e = g.AddComponent<ChapterExpedition>(); e.chapter = number;
        }
        IEnumerator Start()
        {
            Time.timeScale = 1; QualitySettings.vSyncCount = 0; Application.targetFrameRate = Progression.Options.frameLimit;Application.runInBackground=true;
            testing = Array.Exists(Environment.GetCommandLineArgs(), a => a == "-chaptertest");
            nodes = chapter == 1 ? new[] {new Vector3(-14,.18f,3),new Vector3(0,.18f,9.5f),new Vector3(14,.18f,3)} : chapter == 2 ? new[] { new Vector3(-14,.17f,-18.6f), new Vector3(-7,.17f,-18.6f), new Vector3(0,12.2f,-10) }
                : new[] { new Vector3(-12,.04f,-12),new Vector3(-12,.04f,8),new Vector3(12,.04f,8) };
            if (!LoadEnvironment()) { BuildErrorUI(); yield break; }
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogDensity = chapter == 2 ? .008f : .005f;
            RenderSettings.fogColor = chapter == 2 ? new Color(.075f,.12f,.18f) : new Color(.14f,.10f,.065f);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = chapter == 2 ? new Color(.27f,.34f,.43f) : new Color(.32f,.27f,.22f);
            sun = new GameObject("Chapter key light").AddComponent<Light>(); sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.Euler(48,-30,0);sun.intensity=.85f;sun.shadows=LightShadows.Soft;
            sun.shadowBias=.035f;sun.shadowNormalBias=.22f;sun.shadowNearPlane=.3f;
            QualitySettings.shadowDistance=55;QualitySettings.shadowCascades=4;QualitySettings.shadowResolution=UnityEngine.ShadowResolution.VeryHigh;QualitySettings.antiAliasing=4;
            sun.color=chapter==2 ? new Color(.65f,.77f,1) : new Color(1,.83f,.62f);
            amber = MakeMaterial("WarmLamp",new Color(1,.5f,.12f)); cyan=MakeMaterial("Cyan",new Color(.1f,.6f,.72f));
            var player = new GameObject("ChapterPlayer");body=player.AddComponent<CharacterController>();
            body.height=1.8f;body.radius=.3f;body.center=new Vector3(0,.9f,0);body.stepOffset=.32f;body.slopeLimit=42;body.skinWidth=.035f;
            body.minMoveDistance=0;
            body.enabled=false;player.transform.position=Spawn;body.enabled=true;
            Physics.SyncTransforms();
            if(ArchiveFrontEnd.Active&&chapter==2)player.transform.rotation=Quaternion.Euler(0,90,0);
            view=new GameObject("PlayerCamera").AddComponent<Camera>();view.tag="MainCamera";view.transform.SetParent(player.transform,false);
            view.transform.localPosition=new Vector3(0,1.64f,0);view.fieldOfView=72;view.farClipPlane=300;view.nearClipPlane=.15f;view.allowMSAA=true;
            view.backgroundColor=RenderSettings.fogColor;view.clearFlags=CameraClearFlags.SolidColor;view.gameObject.AddComponent<AudioListener>();
            ArchiveProp.Place("Recorder",view.transform,new Vector3(.23f,-.29f,.55f),Quaternion.Euler(8,-12,-5),.20f,true);
            view.gameObject.AddComponent<ArchivePlayerView>();
            for (int i=0;i<3;i++)
            {
                var lamp=new GameObject("Node warm pool "+i).AddComponent<Light>();lamp.type=LightType.Point;
                lamp.transform.position=nodes[i]+Vector3.up*2;lamp.range=5;lamp.intensity=1.5f;lamp.color=new Color(1,.62f,.25f);
                // Collision proxies enclose authored props, not the player's interaction point.
                var blocker=new GameObject("Interactable collision "+i).AddComponent<BoxCollider>();
                blocker.transform.position=nodes[i]+new Vector3(0,.75f,chapter==2 ? 1.4f : 2f);blocker.size=new Vector3(.85f,1.5f,.8f);
                if(chapter==1)
                {
                    blocker.transform.position=nodes[i]+(i==1?new Vector3(0,.75f,1.2f):new Vector3(i==0?-1.1f:1.1f,.75f,0));
                    Vector3 face=nodes[i]-blocker.transform.position;face.y=0;
                    terminalModels[i]=ArchiveProp.Place("Terminal",transform,blocker.transform.position-Vector3.up*.15f,Quaternion.LookRotation(-face.normalized),.7f);
                    var housing=GameObject.CreatePrimitive(PrimitiveType.Cube);housing.name="Terminal support "+i;housing.transform.position=blocker.transform.position-Vector3.up*.35f;housing.transform.localScale=new Vector3(.25f,.8f,.22f);housing.GetComponent<Renderer>().sharedMaterial=MakeMaterial("TerminalStand",new Color(.09f,.10f,.095f));Destroy(housing.GetComponent<Collider>());
                }
            }
            if(chapter==2)
            {
                lift=GameObject.CreatePrimitive(PrimitiveType.Cube);lift.name="Service lift platform";lift.transform.position=new Vector3(0,-.1f,-18);
                lift.transform.localScale=new Vector3(3,.2f,3);lift.GetComponent<Renderer>().sharedMaterial=MakeMaterial("Steel",new Color(.11f,.15f,.17f));
                CreateRain();
            }
            BuildUI();BuildAmbience();Lock(true);
            if(chapter==2){Survey=gameObject.AddComponent<BroadcastSurvey>();Investigation=gameObject.AddComponent<BroadcastInvestigation>();OptionalDevice=gameObject.AddComponent<BroadcastOptionalDevice>();if((ArchiveMask&1)!=0)RunEvidence.cabinetOpened=true;}
            samplePlayer=gameObject.AddComponent<AudioSource>();samplePlayer.spatialBlend=.3f;samplePlayer.volume=.8f;
            for(int i=0;i<3;i++)sampleClips[i]=AcousticRecipe.For(chapter,i).Clip(Progression.Options.monoAssist);
            if(ArchiveFrontEnd.Active)
            {
                int mask=ArchiveFrontEnd.Instance.ReadMask(chapter);
                for(int i=0;i<3;i++)solved[i]=(mask&(1<<i))!=0;
                int samples=ArchiveFrontEnd.Instance.ReadSamples(chapter);
                for(int i=0;i<3;i++)sampled[i]=(samples&(1<<i))!=0;
            }
            Survival=gameObject.AddComponent<ChapterSurvival>();
            var patrol=chapter==1?new[]{new Vector3(-14,.2f,9.5f),new Vector3(0,.2f,9.5f),new Vector3(14,.2f,9.5f)}:chapter==2?new[]{new Vector3(-18,.2f,-18),new Vector3(-10,.2f,-18),new Vector3(-3,.2f,-18)}:new[]{new Vector3(-12,.1f,8),new Vector3(0,.1f,8),new Vector3(12,.1f,8)};
            Survival.Initialize(this,body,view,patrol,testing||Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivetest"));
            SupportingActors=gameObject.AddComponent<ArchiveSupportingActors>();
            SupportingActors.Initialize(this,body,patrol[0]+Vector3.right*2,Spawn+new Vector3(3,0,-1),testing||Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-archivetest"||a=="-survivaltest"));
            if(chapter==2&&Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-actorentrytest"))gameObject.AddComponent<BroadcastActorEntryAudit>();
            if(chapter==2){Diversion=gameObject.AddComponent<BroadcastDiversion>();Diversion.Initialize(this);}
            yield return null;Physics.SyncTransforms();
            if(testing) StartCoroutine(Playtest());
        }
        Vector3 Spawn => chapter==1 ? new Vector3(-14,.30f,0) : chapter==2 ? new Vector3(-22,.3f,-18) : new Vector3(0,.15f,-16);
        Material MakeMaterial(string name,Color color)
        {
            var shader=Resources.Load<Shader>(name.Contains("Glass") ? "ChapterGlass" : "ChapterEnvironment");
            if(shader==null)throw new InvalidDataException("Missing packaged chapter shader: "+name);
            var m=new Material(shader);
            m.name=name;m.color=color;
            bool metal=name.Contains("Steel")||name.Contains("Bronze")||name.Contains("Brass")||name.Contains("Oxide");
            m.SetFloat("_Metallic",metal?.65f:0);m.SetFloat("_Glossiness",metal?.48f:.25f);
            if(name.Contains("Lamp")||name=="Amber"||name=="Cyan"||name=="Red")
            {m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",color*.8f);}
            if(name.Contains("Glass"))
            {
                m.color=new Color(.65f,.8f,.9f,.17f);m.renderQueue=3000;m.SetFloat("_Glossiness",.85f);
            }
            ownedMaterials.Add(m);return m;
        }
        bool LoadEnvironment()
        {
            var asset=Resources.Load<TextAsset>("Chapters/CH"+chapter+"_geometry");
            if(asset==null){Debug.LogError("CHAPTER_MISSING_GEOMETRY "+chapter);return false;}
            using(var hash=System.Security.Cryptography.SHA256.Create())
                Debug.Log("CHAPTER_RESOURCE "+chapter+" build="+Application.buildGUID+" sha256="+BitConverter.ToString(hash.ComputeHash(asset.bytes)).Replace("-",""));
            using(var r=new BinaryReader(new MemoryStream(asset.bytes)))
            {
                if(r.ReadInt32()!=6001)throw new InvalidDataException("Unknown chapter mesh format");
                int count=r.ReadInt32();var materials=new Dictionary<string,Material>();
                for(int c=0;c<count;c++)
                {
                    string name=Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));bool collision=r.ReadBoolean();int n=r.ReadInt32();
                    Color color=new Color(r.ReadSingle(),r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                    if(!materials.ContainsKey(name))materials[name]=MakeMaterial(name,color);
                    var vertices=new Vector3[n];var normals=new Vector3[n];var indices=new int[n];
                    for(int i=0;i<n;i++){vertices[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());normals[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());indices[i]=i;}
                    var mesh=new Mesh{name="Authored "+name+" "+c};mesh.vertices=vertices;mesh.normals=normals;mesh.triangles=indices;mesh.RecalculateBounds();ownedMeshes.Add(mesh);
                    var go=new GameObject("Environment_"+name+"_"+c);go.transform.SetParent(transform,false);go.isStatic=true;
                    go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=materials[name];
                    if(collision)go.AddComponent<MeshCollider>().sharedMesh=mesh;
                }
                Debug.Log("CHAPTER_LOADED "+chapter+" chunks="+count);
            }
            return true;
        }
        void Lock(bool value){Cursor.lockState=value?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!value;}
        void Update()
        {
            if(body==null)return;
            if(!ArchiveFrontEnd.Active && Input.GetKeyDown(KeyCode.Escape)){paused=!paused;pausePanel.SetActive(paused);Lock(!paused);}
            if(paused||finished)return;
            var options=ArchiveFrontEnd.Active?ArchiveFrontEnd.Instance.LiveOptions:Progression.Options;
            if(samplePlayer) { samplePlayer.volume=.8f*options.soundVolume; samplePlayer.spatialBlend=options.monoAssist?0:.3f; }
            if(view)view.fieldOfView=options.fieldOfView;
            if(ambience) ambience.volume=.4f*options.ambienceVolume;
            if(sun) sun.intensity=.85f*options.brightness;
            elapsed+=Time.deltaTime;heat=Mathf.Max(0,heat-Time.deltaTime*.07f);
            if(chapter==2&&finale.Tick(Time.deltaTime,false)){acousticFeedback="接力窗口结束：当前组合复位，已归档声音保留。可重新发送首声部。";feedbackUntil=elapsed+4;}
            TickExtraction(Time.deltaTime);if(finished)return;
            if(!testing)
            {
                if(Input.GetKeyDown(KeyCode.Alpha1))band=1;if(Input.GetKeyDown(KeyCode.Alpha2))band=2;if(Input.GetKeyDown(KeyCode.Alpha3))band=3;
                float scroll=Input.mouseScrollDelta.y;
                if(Mathf.Abs(scroll)>.01f)band=(band-1+(scroll>0?1:2))%3+1;
                if(ArchiveFrontEnd.Active)
                {
                    if(ArchiveBindings.Down("route"))ToggleBroadcastRoute();
                    if(ArchiveBindings.Down("rhythm"))rhythm=(rhythm+1)%3;
                    if(ArchiveBindings.Down("strength"))intensity=intensity%3+1;
                    if(ArchiveBindings.Down("sample"))TrySampleNearest();
                }
                Vector2 look=ArchiveReferenceHud.PointerMode?ArchiveReferenceHud.LookInput:new Vector2(Input.GetAxis("Mouse X")*2,Input.GetAxis("Mouse Y")*2);ArchiveReferenceHud.LookInput=Vector2.zero;
                look*=options.mouseSensitivity;
                if(options.invertY)look.y=-look.y;
                body.transform.Rotate(0,look.x,0);pitch=Mathf.Clamp(pitch-look.y,-80,80);view.transform.localRotation=Quaternion.Euler(pitch,0,0);
                if(!lifting){if(ArchiveBindings.Down("jump"))TryJump();var input=Vector2.ClampMagnitude(ArchiveBindings.Movement+ArchiveReferenceHud.MoveInput,1);Move(body.transform.TransformDirection(new Vector3(input.x,0,input.y)),Time.deltaTime);}
                bool exitInput=ArchiveBindings.Down("interact")||ArchiveReferenceHud.InteractHeld;
                if(AtExtraction&&exitInput){ArchiveReferenceHud.InteractHeld=false;TryExtract();UpdateUI();return;}
                bool reading=Survey&&Survey.Nearby>=0;
                if(reading&&(ArchiveBindings.Down("interact")||ArchiveReferenceHud.InteractHeld)&&Survey.ReadNearby()){ArchiveReferenceHud.InteractHeld=false;acousticFeedback="线索已收入调查记录。";feedbackUntil=elapsed+3;if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.ReadInvestigationDocument(Survey.Tracked);return;}
                bool heldInteraction=ArchiveBindings.Held("interact")||ArchiveReferenceHud.InteractHeld;
                bool device=!reading&&OptionalDevice&&OptionalDevice.Interact(exitInput,heldInteraction,Time.deltaTime);
                bool inquiry=!reading&&!device&&Investigation&&Investigation.Interact(exitInput,heldInteraction,Time.deltaTime);
                if(OptionalDevice&&!string.IsNullOrEmpty(OptionalDevice.Message)){acousticFeedback=OptionalDevice.TakeMessage();feedbackUntil=elapsed+4;}
                if(inquiry&&!string.IsNullOrEmpty(Investigation.Message)){acousticFeedback=Investigation.TakeMessage();feedbackUntil=elapsed+4;}
                bool interact=!reading&&!inquiry&&!device&&heldInteraction;
                int nearby=NearestNode();if(nearby>=0&&interact)Tune(nearby,Time.deltaTime);
                if(ArchiveFrontEnd.Active)for(int n=0;n<3;n++)if(!solved[n]&&(n!=nearby||!interact))charge[n]=Mathf.Max(0,charge[n]-Time.deltaTime*.65f);
                if(!reading&&chapter==2&&exitInput&&AtLift&&!lifting){ArchiveReferenceHud.InteractHeld=false;StartCoroutine(RideLift());}
            }
            if(body.transform.position.y < -5){body.enabled=false;body.transform.position=Spawn;body.enabled=true;velocity=0;Debug.LogWarning("CHAPTER_FALL_RECOVERY");}
            UpdateUI();UpdateWeather();
            for(int i=0;i<3;i++)if(terminalModels[i])terminalModels[i].Signal(Mathf.Clamp01(charge[i]/CalibrationSeconds),solved[i]);
        }
        void Move(Vector3 direction,float dt)
        {
            if(body.isGrounded&&velocity<=0)velocity=-1.8f;else velocity=Mathf.Max(-25,velocity-18*dt);
            var collision=body.Move((direction*(Survival&&Survival.Quiet?2f:ArchiveBindings.Held("sprint")?5.2f:3.6f)+Vector3.up*velocity)*dt);
            if((collision&CollisionFlags.Above)!=0&&velocity>0)velocity=0;
        }
        public bool TryJump()
        {
            if(!body||!body.enabled||paused||finished||lifting||!body.isGrounded||velocity>0)return false;
            velocity=5.8f;
            if(Survival)Survival.Heard(body.transform.position);
            return true;
        }
        int NearestNode(){for(int i=0;i<3;i++)if(Vector3.Distance(body.transform.position,nodes[i])<2.1f)return i;return -1;}
        int SolvedCount {get {int n=0;foreach(bool b in solved)if(b)n++;return n;}}
        bool AtLift=>chapter==2 && Vector2.Distance(new Vector2(body.transform.position.x,body.transform.position.z),new Vector2(0,-18))<1.2f;
        bool Tune(int i,float dt)
        {
            if(chapter==2&&i==0&&Investigation&&!Investigation.Opened){charge[i]=0;acousticFeedback="先调查并开启西录音区封存柜。";feedbackUntil=elapsed+3;return false;}
            if(solved[i]||Vector3.Distance(body.transform.position,nodes[i])>2.1f)return false;
            if(chapter==2){string blocked=BroadcastRouting.BlockReason(i,SampleMask,ArchiveMask,broadcastRoute);if(blocked.Length>0){charge[i]=0;acousticFeedback=blocked;feedbackUntil=elapsed+3;return false;}}
            if(chapter==2&&i==2&&!finale.Ready){charge[i]=0;acousticFeedback="先完成三声部合奏校验：按调度便签选频段与线路，Q 依次发送。";feedbackUntil=elapsed+4;return false;}
            var playerView=view.GetComponent<ArchivePlayerView>();if(playerView)playerView.PlayInteraction();
            if(ArchiveFrontEnd.Active)
            {
                if(!sampled[i]){acousticFeedback="先按 Q 采样试听，再配置声轨。";feedbackUntil=elapsed+2;return false;}
                var recipe=AcousticRecipe.For(chapter,i);
                if(!recipe.Matches(band,rhythm,intensity))
                {
                    charge[i]=0;heat=Mathf.Min(1,heat+dt*.30f);feedbackUntil=elapsed+1.5f;
                    acousticFeedback=band!=recipe.band?"频段不符：按 1 / 2 / 3 调整。":rhythm!=recipe.rhythm?"节奏不符：按 Z 切换，可按 Q 重听。":"强度不符：按 X 调整。";
                    return false;
                }
            }
            int required=chapter==2 ? i+1 : 3-i;
            if(band!=required){charge[i]=0;heat=Mathf.Min(1,heat+dt*.38f);return false;}
            if(heat>.9f){acousticFeedback="干扰过高，松开 E 等待冷却。";feedbackUntil=elapsed+2;return false;}
            if(chapter==2&&Survival){
                if(charge[i]<=0)recordingNoiseSent[i]=false;
                Survival.BeginRecording(true); // Recording always breaks cloak, even during acoustic masking.
                if(!(Diversion&&Diversion.State.Masks(i))&&!recordingNoiseSent[i]){Survival.EmitSound(body.transform.position);recordingNoiseSent[i]=true;}
            }
            charge[i]+=dt;
            if(charge[i]>=CalibrationSeconds){solved[i]=true;ProceduralAudio.PlayOneShot(nodes[i],ProceduralAudio.CreateSweep("Node tuned",180+120*i,600+120*i,.35f),.25f);Debug.Log("CHAPTER_NODE_SOLVED "+chapter+" "+i);if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.CommitProgress();}
            return solved[i];
        }
        void Sample(int i)
        {
            if(chapter==2&&i==0&&Investigation&&!Investigation.Opened){acousticFeedback="声匣封存在柜中：先收集依据，靠近柜门按交互检查。";feedbackUntil=elapsed+4;return;}
            if(Vector3.Distance(body.transform.position,nodes[i])>2.1f)return;
            sampled[i]=true;samplePlayer.Stop();samplePlayer.clip=sampleClips[i];samplePlayer.Play();
            if(Survival)Survival.Heard(body.transform.position);
            acousticFeedback=chapter==2?"声纹已采集。结合调查记录配置线路与声纹；Q 可重听，M 可回看记录。":"已采样："+AcousticRecipe.For(chapter,i).Description;feedbackUntil=elapsed+5;
            if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.RecordSample(chapter,i);
        }
        IEnumerator RideLift()
        {
            lifting=true;float from=body.transform.position.y,to=from>6?.17f:12.2f;
            // Explicit lift transport, separate from ordinary route walking tests.
            body.enabled=false;float t=0;
            while(t<1){if(paused){yield return null;continue;}t+=Time.deltaTime/5;float y=Mathf.Lerp(from,to,Mathf.SmoothStep(0,1,t));body.transform.position=new Vector3(0,y,-18);lift.transform.position=new Vector3(0,y-.2f,-18);yield return null;}
            body.enabled=true;velocity=0;lifting=false;
        }
        void Complete()
        {
            RunEvidence.extracted=true;
            finished=true;Lock(false);pausePanel.SetActive(true);
            objective.text=chapter==1?"公寓的三段回声已归档 · 可以进入广播脊柱":chapter==2?"广播路由已接通 · 可以进入第三章":"三件声音档案已归位 · 本轮探索完成";
            if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.Result(objective.text,chapter);
        }
        void BuildUI()
        {
            var canvas=new GameObject("Chapter Canvas").AddComponent<Canvas>();canvas.renderMode=view!=null?RenderMode.ScreenSpaceCamera:RenderMode.ScreenSpaceOverlay;canvas.worldCamera=view;canvas.planeDistance=.5f;
            var scaler=canvas.gameObject.AddComponent<CanvasScaler>();scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;scaler.referenceResolution=new Vector2(1600,900);scaler.matchWidthOrHeight=.5f;
            canvas.gameObject.AddComponent<GraphicRaycaster>();
            if(FindObjectOfType<EventSystem>()==null){var es=new GameObject("EventSystem");es.AddComponent<EventSystem>();es.AddComponent<StandaloneInputModule>();}
            heading=Label(canvas.transform,"CHAPTER 0"+chapter+"   /   "+(chapter==2?"广播脊柱":"未闻音乐博物馆"),new Vector2(40,-32),new Vector2(900,38),24);
            objective=Label(canvas.transform,"",new Vector2(40,-82),new Vector2(1000,36),19);
            status=Label(canvas.transform,"",new Vector2(40,-132),new Vector2(1000,30),16);
            hint=Label(canvas.transform,"",new Vector2(40,-800),new Vector2(1500,68),18);
            var cross=Label(canvas.transform,"·",new Vector2(786,-430),new Vector2(28,28),28);
            var bar=new GameObject("Tuning progress",typeof(RectTransform),typeof(Image));bar.transform.SetParent(canvas.transform,false);progress=bar.GetComponent<Image>();progress.color=new Color(.9f,.63f,.26f);
            var rt=bar.GetComponent<RectTransform>();rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(0,1);rt.anchoredPosition=new Vector2(40,-786);rt.sizeDelta=new Vector2(0,3);
            pausePanel=new GameObject("Pause",typeof(RectTransform),typeof(Image));pausePanel.transform.SetParent(canvas.transform,false);pausePanel.GetComponent<Image>().color=new Color(.025f,.038f,.05f,.96f);
            rt=pausePanel.GetComponent<RectTransform>();rt.anchorMin=rt.anchorMax=new Vector2(.5f,.5f);rt.sizeDelta=new Vector2(520,380);
            Label(pausePanel.transform,"声音走私者 / 章节探索",new Vector2(32,-25),new Vector2(450,42),24);
            Button(pausePanel.transform,"继续探索",90,()=>{finished=false;paused=false;pausePanel.SetActive(false);Lock(true);});
            Button(pausePanel.transform,chapter==2?"进入第三章（完成三个节点后）":"返回原版垂直切片",155,()=>{if(chapter==3)SceneManager.LoadScene("VerticalSlice");else if(SolvedCount==3)SceneManager.LoadScene("UnheardMuseum");});
            Button(pausePanel.transform,"风暴效果：开 / 关",220,()=>weatherEnabled=!weatherEnabled);
            Button(pausePanel.transform,"返回主菜单",285,()=>SceneManager.LoadScene("VerticalSlice"));
            pausePanel.SetActive(false);
            if(ArchiveFrontEnd.Active)canvas.enabled=false;
        }
        Text Label(Transform parent,string value,Vector2 pos,Vector2 size,int fontSize)
        {
            var g=new GameObject("Label",typeof(RectTransform),typeof(Text));g.transform.SetParent(parent,false);var t=g.GetComponent<Text>();
            t.font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei UI","Microsoft YaHei","Arial"},fontSize);t.text=value;t.fontSize=fontSize;t.color=new Color(.91f,.89f,.82f);t.raycastTarget=false;
            var rt=g.GetComponent<RectTransform>();rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(0,1);rt.anchoredPosition=pos;rt.sizeDelta=size;return t;
        }
        void Button(Transform parent,string title,float y,UnityEngine.Events.UnityAction action)
        {
            var g=new GameObject(title,typeof(RectTransform),typeof(Image),typeof(Button));g.transform.SetParent(parent,false);g.GetComponent<Image>().color=new Color(.11f,.16f,.19f);
            var rt=g.GetComponent<RectTransform>();rt.anchorMin=rt.anchorMax=new Vector2(0,1);rt.pivot=new Vector2(0,1);rt.anchoredPosition=new Vector2(32,-y);rt.sizeDelta=new Vector2(456,46);
            Label(g.transform,title,new Vector2(14,-9),new Vector2(430,35),17);g.GetComponent<Button>().onClick.AddListener(action);
        }
        void BuildErrorUI(){BuildUI();objective.text="场景资源缺失，请重新安装完整游戏包。";pausePanel.SetActive(true);Lock(false);if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.Result("资源加载失败。请返回大厅并检查安装文件。",0);}
        void UpdateUI()
        {
            if(finished)return;
            string modernStep=ModernPhase()=="调查"?"1 / 4 · 调查：":ModernPhase()=="配置"?"2 / 4 · 配置：":ModernPhase()=="录音"?"3 / 4 · 录音：":"4 / 4 · 撤离：";
            objective.text=SolvedCount==3 ? (chapter==2?"阶段 4 / 4 · 撤离：回到高层升降台，按 E 完成本章":"阶段 4 / 4 · 撤离：返回入口，按 E 完成探索") : (chapter==1?"阶段 "+modernStep+"在公寓中寻找声源、配置音调并校准终端":chapter==2?"依次校准三个广播终端":"寻找并复原三件声音藏品")+"   "+SolvedCount+" / 3";
            status.text="频段 "+band+"   /   1 低频 · 2 中频 · 3 高频     干扰 "+Mathf.RoundToInt(heat*100)+"%";
            int i=NearestNode();
            hint.text=lifting?"升降台运行中…":i>=0?(solved[i]?"声音节点已复原":"目标频段 "+(chapter==2?i+1:3-i)+" · 按 1 / 2 / 3 选频，然后按住 E 校准") : AtLift?"E 使用升降台":"靠近声音节点，检查所需声纹";
            if(i<0&&SolvedCount<3){int next=Array.FindIndex(solved,b=>!b);hint.text+="     下个节点距离 "+Mathf.RoundToInt(Vector3.Distance(body.transform.position,nodes[next]))+" m";}
            progress.rectTransform.sizeDelta=new Vector2(i>=0?340*Mathf.Clamp01(charge[i]/CalibrationSeconds):0,3);
            if(ArchiveFrontEnd.Active)
            {
                status.text="Z 节奏："+AcousticRecipe.Rhythms[rhythm]+"   X 强度："+AcousticRecipe.Intensities[intensity-1]+"   干扰 "+Mathf.RoundToInt(heat*100)+"%";
                if(i>=0&&!solved[i])hint.text=sampled[i]?(chapter==2?"阶段 "+ModernPhase()+" · "+BroadcastRouting.RouteName(broadcastRoute)+"\nB 切线路 · M 查看调查记录 · 配置完成按住 E":"阶段 "+ModernPhase()+" · 目标："+AcousticRecipe.For(chapter,i).Description+"\nQ 重听 · 调整音调/节奏/强度后按住 E 校准"):"阶段 调查 · Q 采样试听此处声纹，再进入配置";
                if(elapsed<feedbackUntil)hint.text=acousticFeedback+"\n"+hint.text;
            }
        }
        void CreateRain()
        {
            rainVerts=new Vector3[700];int[] indices=new int[700];for(int i=0;i<700;i++)indices[i]=i;
            rainMesh=new Mesh{name="Camera local rain"};rainMesh.vertices=rainVerts;rainMesh.SetIndices(indices,MeshTopology.Lines,0);ownedMeshes.Add(rainMesh);
            var g=new GameObject("StormRain");g.transform.SetParent(view.transform,false);g.AddComponent<MeshFilter>().sharedMesh=rainMesh;
            var m=new Material(Shader.Find("SoundSmuggler/Rain"));ownedMaterials.Add(m);rainRenderer=g.AddComponent<MeshRenderer>();rainRenderer.sharedMaterial=m;
        }
        void UpdateWeather()
        {
            if(chapter!=2)return;
            if(rainMesh!=null)
            {
                for(int i=0;i<rainVerts.Length;i+=2)
                {float x=(i*1.713f%30)-15;float z=3+(i*.731f%22);float y=12-Mathf.Repeat(elapsed*15+i*.813f,24);rainVerts[i]=new Vector3(x,y,z);rainVerts[i+1]=rainVerts[i]+new Vector3(-.12f,-.55f,0);}
                rainMesh.vertices=rainVerts;rainMesh.bounds=new Bounds(Vector3.zero,Vector3.one*100);
                rainRenderer.enabled=weatherEnabled;
            }
            // Slow distant light swell, no rapid strobing.
            sun.intensity=.85f+(weatherEnabled?Mathf.Pow(Mathf.Max(0,Mathf.Sin(elapsed*.18f)),24)*.45f:0);
        }
        void BuildAmbience()
        {
            int rate=22050,count=rate*8;float[] data=new float[count];float filtered=0;
            for(int i=0;i<count;i++){filtered=Mathf.Lerp(filtered,(float)random.NextDouble()*2-1,.035f);data[i]=filtered*(chapter==2?.20f:.06f)+Mathf.Sin(i*2*Mathf.PI*55/rate)*.015f;}
            var clip=AudioClip.Create("Synthesized chapter ambience",count,1,rate,false);clip.SetData(data,0);ambience=gameObject.AddComponent<AudioSource>();ambience.clip=clip;ambience.loop=true;ambience.volume=.4f;ambience.Play();
        }
        IEnumerator Playtest()
        {
            var results=new List<string>();string folder=Path.Combine(Application.dataPath,"..","ChapterValidation");Directory.CreateDirectory(folder);
            yield return new WaitForSeconds(1);Capture(Path.Combine(folder,"CH"+chapter+"_entry.png"),chapter==2?new Vector3(0,18,0):new Vector3(0,10,15));
            if(chapter==2&&Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-milestonetest")){while(Survey&&!Survey.Ready)yield return null;BroadcastSceneAudit.Export(this,folder);}
            int startFrame=Time.frameCount;float startWall=Time.realtimeSinceStartup;
            bool obstruction=Physics.Raycast(nodes[0]+Vector3.up*.8f,chapter==1?Vector3.left:Vector3.forward,out RaycastHit obstacleHit,3f);
            results.Add("Authored prop collision ray: "+obstruction+" "+(obstruction?obstacleHit.collider.name:"none"));
            Vector3[] route=chapter==1?new[]{Spawn,nodes[0],new Vector3(-14,.18f,9.5f),nodes[1],new Vector3(14,.18f,9.5f),nodes[2],new Vector3(14,.18f,9.5f),new Vector3(-14,.18f,9.5f),Spawn}:chapter==2?new[]{Spawn,nodes[0],nodes[1],new Vector3(0,.17f,-18),new Vector3(0,12.2f,-18),new Vector3(0,12.2f,-12),nodes[2],new Vector3(0,12.2f,-18)}:
                new[]{Spawn,new Vector3(-10,.04f,-16),nodes[0],new Vector3(-10,.04f,-12),new Vector3(-10,.04f,8),nodes[1],new Vector3(-10,.04f,8),new Vector3(-10,.04f,12),new Vector3(10,.04f,12),new Vector3(10,.04f,8),nodes[2],new Vector3(10,.04f,8),new Vector3(10,.04f,-16),Spawn};
            bool ok=obstruction;
            if(chapter==2){
                bool remote=!Investigation.TryOpen();ok&=remote;results.Add("Cannot remotely open cabinet: "+remote);
                bool clue=Survey.ReadNearby();ok&=clue;results.Add("Spawn-adjacent handover document discoverable: "+clue);
                if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-inquirytest")){
                    foreach(var target in new[]{new Vector3(-22,.2f,-24),BroadcastInquiryRules.Branch,new Vector3(-22,.2f,-24),Spawn}){
                        float timeout=0;while(Vector2.Distance(new Vector2(PlayerPosition.x,PlayerPosition.z),new Vector2(target.x,target.z))>.28f&&timeout<20){
                            var delta=target-PlayerPosition;delta.y=0;Move(delta.normalized,Time.deltaTime);timeout+=Time.deltaTime;yield return null;
                        }
                        bool reached=timeout<20&&Mathf.Abs(PlayerPosition.y-target.y)<.8f;ok&=reached;results.Add("C06 branch outward/return "+target+": "+reached);
                        if(Vector3.Distance(target,BroadcastInquiryRules.Branch)<.1f&&reached){Investigation.Interact(false,true,1);Investigation.Interact(false,false,0);bool interrupted=!RunEvidence.environmentRecorded;ok&=interrupted;results.Add("Optional recording releases without granting fragment: "+interrupted);Investigation.Interact(false,true,3.1f);bool recorded=RunEvidence.environmentRecorded;ok&=recorded;results.Add("Optional environment recording complete: "+recorded);}
                    }
                }
            }
            if(chapter==2){
                var diversion=new BroadcastDiversionState();
                bool gate=!diversion.Start(1,false)&&!diversion.Start(4,true)&&diversion.Start(1,true);ok&=gate;results.Add("Diversion requires sample and valid route: "+gate);
                bool masking=diversion.Masks(0)&&!diversion.Masks(1)&&!diversion.Masks(2)&&!diversion.Start(0,true);ok&=masking;results.Add("Diversion masks opposite ground terminal only and rejects cooldown reuse: "+masking);
                diversion.Tick(8,true);bool frozen=diversion.Remaining==14;ok&=frozen;results.Add("Diversion timers freeze when paused: "+frozen);
                diversion.Tick(14,false);bool ended=!diversion.Masks(0)&&!diversion.Start(0,true);ok&=ended;results.Add("Mask expires before cooldown without blocking normal recording: "+ended);
                diversion.Tick(8,false);bool reusable=diversion.Start(0,true)&&diversion.Masks(1);ok&=reusable;results.Add("Diversion reusable after cooldown: "+reusable);
            }
            for(int k=1;k<route.Length;k++)
            {
                if(chapter==2&&k==4){yield return RideLift();results.Add("Lift traversal: "+body.transform.position);continue;}
                float timeout=0;Vector3 target=route[k];
                while(Vector2.Distance(new Vector2(body.transform.position.x,body.transform.position.z),new Vector2(target.x,target.z))>.28f&&timeout<35)
                {Vector3 delta=target-body.transform.position;delta.y=0;body.transform.rotation=Quaternion.LookRotation(delta.normalized);Move(delta.normalized,Time.deltaTime);timeout+=Time.deltaTime;yield return null;}
                bool reached=timeout<35&&Mathf.Abs(body.transform.position.y-target.y)<.8f;ok&=reached;results.Add("Walk segment "+k+": "+reached+" position="+body.transform.position);
                if(!reached)
                {
                    Vector3 direction=target-body.transform.position;direction.y=0;
                    Vector3 feet=body.transform.position;
                    foreach(var hit in Physics.CapsuleCastAll(feet+Vector3.up*.32f,feet+Vector3.up*1.48f,.29f,direction.normalized,1f))
                        results.Add("BLOCKER "+hit.collider.name+" point="+hit.point+" normal="+hit.normal+" triangle="+hit.triangleIndex);
                    break;
                }
                int i=NearestNode();if(i>=0&&!solved[i])
                {
                    if(chapter==2&&i==0){bool opened=Investigation.TryOpen();ok&=opened;results.Add("Clue-supported cabinet unlock at real interaction point: "+opened);}
                    if(ArchiveFrontEnd.Active)
                    {
                        bool noSample=Tune(i,.2f);ok&=!noSample&&charge[i]==0;results.Add("Unsampled rejection "+i+": "+(!noSample&&charge[i]==0));
                        Sample(i);var recipe=AcousticRecipe.For(chapter,i);
                        if(chapter==2){broadcastRoute=1-BroadcastRouting.RequiredRoute(i);bool wrongRoute=Tune(i,.2f);ok&=!wrongRoute&&charge[i]==0;results.Add("Wrong route rejection "+i+": "+(!wrongRoute&&charge[i]==0));broadcastRoute=BroadcastRouting.RequiredRoute(i);}
                        if(chapter==2&&i==2){
                            bool locked=!Tune(i,.2f)&&charge[i]==0;ok&=locked;results.Add("Final bus locked before ensemble: "+locked);
                            band=1;broadcastRoute=0;PlayFinaleLayer();bool reset=finale.Step==0&&(ArchiveMask&3)==3;ok&=reset;results.Add("Wrong ensemble resets without deleting ground archives: "+reset);
                            band=2;broadcastRoute=1;PlayFinaleLayer();bool first=finale.Step==1;ok&=first;results.Add("Bypass pulse accepted first: "+first);
                            band=1;broadcastRoute=0;PlayFinaleLayer();band=3;PlayFinaleLayer();ok&=finale.Ready;results.Add("Carrier and command complete ensemble: "+finale.Ready);
                            band=recipe.band;
                        }
                        band=recipe.band;rhythm=(recipe.rhythm+1)%3;intensity=recipe.intensity;
                        bool badRhythm=Tune(i,.2f);ok&=!badRhythm&&charge[i]==0;results.Add("Wrong rhythm rejection "+i+": "+(!badRhythm&&charge[i]==0));
                        rhythm=recipe.rhythm;intensity=recipe.intensity%3+1;
                        bool badIntensity=Tune(i,.2f);ok&=!badIntensity&&charge[i]==0;results.Add("Wrong intensity rejection "+i+": "+(!badIntensity&&charge[i]==0));
                        intensity=recipe.intensity;
                    }
                    band=(chapter==2?i+1:3-i)%3+1;bool wrong=Tune(i,.2f);ok&=!wrong&&!solved[i];results.Add("Wrong-band rejection "+i+": "+(!wrong));
                    band=chapter==2?i+1:3-i;for(float t=0;t<CalibrationSeconds+.1f;t+=Time.deltaTime){Tune(i,Time.deltaTime);yield return null;}
                    ok&=solved[i];results.Add("Interaction "+i+": "+solved[i]);
                    if(chapter==2&&i==1&&Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-inquirytest")){
                        foreach(var sideTarget in new[]{BroadcastSurvey.CluePositions[1],nodes[1],BroadcastDeviceRules.Position,nodes[1]}){
                            float clock=0;while(Vector2.Distance(new Vector2(PlayerPosition.x,PlayerPosition.z),new Vector2(sideTarget.x,sideTarget.z))>.28f&&clock<20){var delta=sideTarget-PlayerPosition;delta.y=0;body.transform.rotation=Quaternion.LookRotation(delta.normalized);Move(delta.normalized,Time.deltaTime);clock+=Time.deltaTime;yield return null;}
                            bool pass=clock<20&&Mathf.Abs(PlayerPosition.y-sideTarget.y)<.8f;ok&=pass;results.Add("C07 actual device branch "+sideTarget+": "+pass);
                            if(pass&&sideTarget==BroadcastSurvey.CluePositions[1]){bool read=Survey.ReadNearby();ok&=read;results.Add("C07 repair evidence read at physical table: "+read);}
                            if(pass&&sideTarget==BroadcastDeviceRules.Position){band=2;rhythm=1;intensity=1;broadcastRoute=1;OptionalDevice.Interact(true,false,0);OptionalDevice.Interact(true,false,0);bool opened=RunEvidence.deviceUnlocked&&RunEvidence.trapDisabled;ok&=opened;results.Add("C07 non-combat maintenance unlock: "+opened);OptionalDevice.Interact(false,true,1);OptionalDevice.Interact(false,false,0);bool noEarly=!RunEvidence.deviceRecorded;ok&=noEarly;results.Add("C07 release interrupts recording: "+noEarly);OptionalDevice.Interact(false,true,3.1f);ok&=RunEvidence.deviceRecorded;results.Add("C07 separate device recording: "+RunEvidence.deviceRecorded);}
                        }
                    }
                    if(ArchiveFrontEnd.Active){bool stored=(ArchiveFrontEnd.Instance.ReadMask(chapter)&(1<<i))!=0;ok&=stored;results.Add("Auto-save session node "+i+": "+stored);}
                    Capture(Path.Combine(folder,"CH"+chapter+"_node"+i+".png"),nodes[i]+new Vector3(0,1,1.8f));yield return null;
                }
            }
            ok&=SolvedCount==3;
            if(ok&&chapter==2){
                bool upperBlocked=!TryExtract();ok&=upperBlocked;results.Add("Upper floor cannot extract: "+upperBlocked);
                yield return RideLift();
                bool ground=AtExtraction;ok&=ground;results.Add("Return lift reaches ground extraction: "+ground);
                bool delayed=!TryExtract()&&!finished;ok&=delayed;results.Add("Extraction requires preparation: "+delayed);
                TickExtraction(1);extractionHealth=101;TickExtraction(.1f);bool interrupted=!extractionStarted&&extractionCharge==0&&ArchiveMask==7;ok&=interrupted;results.Add("Damage interrupts preparation but preserves archive: "+interrupted);TryExtract();
                float before=extractionCharge;paused=true;TickExtraction(5);bool freeze=extractionCharge==before&&!finished;paused=false;ok&=freeze;results.Add("Paused preparation freezes: "+freeze);
                float timeout=0;while(!finished&&timeout<6){timeout+=Time.deltaTime;yield return null;}
                ok&=finished;results.Add("Four-second preparation completes: "+finished);
            }
            else if(ok){bool exited=TryExtract();results.Add("Extraction zone accepts completed archive: "+exited);results.Add("Completion state: "+finished);ok&=exited&&finished;}
            // A real physics ray must hit the platform beneath the final player position.
            bool floor=Physics.Raycast(body.transform.position+Vector3.up*.2f,Vector3.down,1);ok&=floor;results.Add("Floor ray: "+floor);
            results.Add("RESULT="+(ok?"PASS":"FAIL"));results.Add("Automated CharacterController traversal and interaction test; not manual playtest.");
            results.Add("Observed average FPS (60 FPS target): "+((Time.frameCount-startFrame)/Mathf.Max(.01f,Time.realtimeSinceStartup-startWall)).ToString("F1"));
            File.WriteAllLines(Path.Combine(folder,"CH"+chapter+"_playtest.txt"),results);Debug.Log("CHAPTER_PLAYTEST "+chapter+" "+(ok?"PASS":"FAIL"));
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-milestonetest")){ArchiveFrontEnd.Instance.gameObject.AddComponent<ArchiveMilestoneTest>().Begin(ok);yield break;}
            yield return new WaitForSecondsRealtime(1);Application.Quit(ok?0:2);
        }
        void Capture(string path,Vector3 target)
        {
            // Explicit camera render also works in hidden/batch player tests, unlike framebuffer capture.
            Quaternion rotation=view.transform.rotation;view.transform.rotation=Quaternion.LookRotation(target-view.transform.position);
            var rt=new RenderTexture(1600,900,24);var previous=RenderTexture.active;
            view.targetTexture=rt;view.Render();RenderTexture.active=rt;
            var tex=new Texture2D(1600,900,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1600,900),0,0);tex.Apply();File.WriteAllBytes(path,tex.EncodeToPNG());
            view.targetTexture=null;RenderTexture.active=previous;view.transform.rotation=rotation;rt.Release();Destroy(rt);Destroy(tex);
        }
        void OnDestroy(){foreach(var m in ownedMeshes)Destroy(m);foreach(var m in ownedMaterials)Destroy(m);foreach(var c in sampleClips)if(c)Destroy(c);if(ambience!=null&&ambience.clip!=null)Destroy(ambience.clip);}
    }
}
