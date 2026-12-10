using System;
using System.IO;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.AI;

namespace SoundSmuggler
{
    // Opt-in internal initialization evidence, NOT a complete mission acceptance.
    public sealed partial class ZH01InitializationProof : MonoBehaviour
    {
        static bool Started;
        static bool ApprovedRequested => Array.IndexOf(Environment.GetCommandLineArgs(),"-jueyingApprovedCheck")>=0;
        static bool OptionalRequested {get{return Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01OptionalCheck")>=0;}}
        static bool ResumeRequested {get{return Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01ResumeCheck")>=0;}}
        static bool HeadlessRequested {get{return Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01HeadlessCheck")>=0;}}
        static bool MissionRequested {get{return OptionalRequested||ResumeRequested||HeadlessRequested||Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01MissionCheck")>=0;}}
        static bool Requested {get{return HallDoorRouteRequested||WorldRouteRequested||MainHallVisualRequested||JueyingTimingRequested||ApprovedRequested||MissionRequested||Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01InitCheck")>=0;}}
        readonly List<string> checks=new List<string>();
        string folder;
        void OnEnable()
        {
            if(ApprovedRequested)Application.logMessageReceived+=RecordRuntimeError;
        }
        void OnDisable()
        {
            Application.logMessageReceived-=RecordRuntimeError;
        }
        void RecordRuntimeError(string condition,string stackTrace,LogType type)
        {
            if(type==LogType.Exception||type==LogType.Error||type==LogType.Assert)
                checks.Add("FAIL runtime "+condition);
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Prepare()
        {
            if(!Requested)return;
            ArchiveProfiles.ConfigureForTests(Path.Combine(Application.persistentDataPath,"ZH01_IsolatedTests",Guid.NewGuid().ToString("N")));
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Begin()
        {
            if(!Requested||Started)return;Started=true;
            var obj=new GameObject("ZH01 opt-in initialization proof");DontDestroyOnLoad(obj);obj.AddComponent<ZH01InitializationProof>();
        }
        bool Check(bool ok,string message)
        {
            checks.Add((ok?"PASS ":"FAIL ")+message);
            if(!string.IsNullOrEmpty(folder))File.WriteAllLines(Path.Combine(folder,"initialization_checks.txt"),checks);
            Debug.Log("ZH01_PROOF_STEP "+checks[checks.Count-1]);return ok;
        }
        IEnumerator Capture(string name)
        {
            if(HeadlessRequested){yield return null;yield break;}
            if(ApprovedRequested && Application.isEditor && Application.isBatchMode)
            {
                var camera=Camera.main;
                if(camera && SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null)
                    CaptureEditorFrame(camera,Path.Combine(folder,name+".png"));
                yield return null;
                yield break;
            }
            yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(folder,name+".png"));yield return new WaitForSecondsRealtime(.6f);
        }
        static void CaptureEditorFrame(Camera camera,string path)
        {
            var frame=RenderTexture.GetTemporary(1920,1080,24,RenderTextureFormat.ARGBHalf);
            var image=new Texture2D(frame.width,frame.height,TextureFormat.RGB24,false);
            var post=camera.GetComponent<UnityEngine.Rendering.PostProcessing.PostProcessLayer>();
            var antialiasing=post?post.antialiasingMode:UnityEngine.Rendering.PostProcessing.PostProcessLayer.Antialiasing.None;
            var projection=camera.projectionMatrix;
            var previousTarget=camera.targetTexture;
            var previousActive=RenderTexture.active;
            try
            {
                // A second manual render has no matching temporal history.
                if(post)post.antialiasingMode=UnityEngine.Rendering.PostProcessing.PostProcessLayer.Antialiasing.None;
                camera.projectionMatrix=camera.nonJitteredProjectionMatrix;
                camera.targetTexture=frame;
                foreach(var environment in FindObjectsOfType<SoundSmuggler.EnvironmentArt.ZH01InstancedEnvironment>())
                    environment.SubmitDraws(camera);
                camera.Render();
                RenderTexture.active=frame;
                image.ReadPixels(new Rect(0,0,frame.width,frame.height),0,0);
                File.WriteAllBytes(path,image.EncodeToPNG());
            }
            finally
            {
                camera.targetTexture=previousTarget;
                camera.projectionMatrix=projection;
                if(post)post.antialiasingMode=antialiasing;
                RenderTexture.active=previousActive;
                RenderTexture.ReleaseTemporary(frame);
                Destroy(image);
            }
        }

        IEnumerator Start()
        {
            var root=ApprovedRequested && Application.isEditor
                ? Path.Combine(Path.GetTempPath(),"JueyingEditorProof")
                : Path.GetFullPath(Path.Combine(Application.dataPath,"../InitializationProof"));
            Directory.CreateDirectory(root);
            folder=Path.Combine(root,"run_"+DateTime.UtcNow.ToString("yyyyMMdd_HHmmss_fff")+"_"+(OptionalRequested?"optional":MissionRequested?"main":"init"));Directory.CreateDirectory(folder);
            File.WriteAllText(Path.Combine(root,"last_run.txt"),folder);
            checks.Add("BUILD "+Application.buildGUID+" version="+Application.version+" UTC="+DateTime.UtcNow.ToString("O")+" main="+MissionRequested+" optional="+OptionalRequested+" resume="+ResumeRequested);
            checks.Add("RENDER "+SystemInfo.graphicsDeviceType+" headlessRequested="+HeadlessRequested);
            if(HeadlessRequested)checks.Add("SCOPE headless gameplay/physics only; no screenshots or visual/UI acceptance");
            float deadline=Time.realtimeSinceStartup+30;
            while(!ArchiveFrontEnd.Instance&&Time.realtimeSinceStartup<deadline)yield return null;
            if(!Check(ArchiveFrontEnd.Instance,"persistent menu initialized")){Finish();yield break;}
            yield return new WaitForSecondsRealtime(1);
            // Invokes the real public loader; it does not prove an OS/UI chapter-card click.
            ArchiveFrontEnd.Instance.Launch("ZhouChapter01");
            deadline=Time.realtimeSinceStartup+(ApprovedRequested && Application.isEditor?900:200);ZH01ChapterInstaller installer=null;
            while(Time.realtimeSinceStartup<deadline)
            {
                installer=FindObjectOfType<ZH01ChapterInstaller>();
                if(installer&&(!string.IsNullOrEmpty(installer.Error)||installer.Ready))break;
                yield return null;
            }
            if(!Check(installer&&installer.Ready,"chapter ready: "+(installer?installer.Error:"installer missing"))){Finish();yield break;}
            if(HallDoorRouteRequested)
            {
                yield return HallDoorRouteEvidence(installer.Session);
                Finish();yield break;
            }
            if(WorldRouteRequested)
            {
                yield return WorldRouteEvidence(installer.Session);
                Finish();yield break;
            }
            if(MainHallVisualRequested)
            {
                yield return CaptureMainHallVisual(installer.Session);
                Finish();yield break;
            }
            if(JueyingTimingRequested)
            {
                yield return JueyingTiming(installer.Session);
                Finish();yield break;
            }
            if(ApprovedRequested)
            {
                var approvedSession=installer.Session;
                approvedSession.hud.autoPauseOnFocusLost=false;
                var approvedMotor=approvedSession.player.GetComponent<ZH01PlayerMotor>();
                approvedMotor.suppressPhysicalInput=true;
                var actions=approvedMotor.fullBodyVisual.GetComponent<ZH01JueyingActions>();
                yield return new WaitForSecondsRealtime(.5f);
                if(!Check(actions&&actions.isActiveAndEnabled,"approved action runtime connected")){Finish();yield break;}
                for(int slot=0;slot<14;slot++)
                {
                    if(!Check(actions.TryAttack(slot,out var duration,out var impactSeconds,out var damaging),"action "+slot+" starts"))break;
                    yield return new WaitForSeconds(Mathf.Max(.05f,impactSeconds+.04f));
                    Check(actions.gameObject.activeInHierarchy,"action "+slot+" survives impact");
                    yield return Capture("ApprovedAction_"+slot.ToString("D2"));
                    yield return new WaitForSeconds(Mathf.Max(.1f,duration-impactSeconds+.10f));
                }
                foreach(float speed in new[]{2f,5.3f})
                {
                    for(int frame=0;frame<20;frame++){approvedMotor.Drive(approvedMotor.transform.forward,speed,false,.016f);yield return null;}
                    Check(approvedMotor.Controller.enabled,"locomotion speed "+speed);
                }
                yield return Capture("ApprovedLocomotion");
                var combat = approvedMotor.GetComponent<ZH01PlayerCombat>();
                if(Check(combat,"shared attack input connected"))
                {
                    int punch = ZH01PlayerMotor.PunchCycle;
                    int kick = ZH01PlayerMotor.KickCycle;
                    int sword = ZH01PlayerMotor.SwordCycle;
                    var presses = new[] {
                        (punch,0), (kick,3), (sword,5), (punch,1), (kick,4), (sword,6),
                        (punch,2), (sword,7), (sword,8), (punch,0), (kick,3), (sword,5),
                        (9,9), (10,10), (11,11), (12,12), (13,13)
                    };
                    foreach(var (request, expected) in presses)
                    {
                        bool started = approvedMotor.AttackRequested(request);
                        if(!Check(started && combat.Busy && combat.LastStartedStrike == expected,"combat input slot "+expected))break;
                        if(!Check(!approvedMotor.AttackRequested(request),"busy attack rejected "+expected))break;
                        float attackDeadline = Time.realtimeSinceStartup + 15;
                        while(combat.Busy && Time.realtimeSinceStartup < attackDeadline)yield return null;
                        if(!Check(!combat.Busy,"combat input completed "+expected))break;
                        yield return null;
                    }
                }
                Finish();yield break;
            }
            var session=installer.Session;var hud=session.hud;hud.autoPauseOnFocusLost=false;
            Check(SceneManager.GetActiveScene().name=="ZhouChapter01","new chapter scene, not legacy Liyuan");
            Check(!FindObjectOfType<SoundSmugglerBootstrap>(),"no legacy geometry/bootstrap contamination");
            Check(ArchiveProfiles.IsTest&&ArchiveProfiles.StorageRoot.StartsWith(Path.Combine(Application.persistentDataPath,"ZH01_IsolatedTests"),StringComparison.OrdinalIgnoreCase),"isolated test profile, no production save writes");
            Check(FindObjectsOfType<ZH01GuardAgent>().Length==2,"two hostile era NPCs instantiated");
            Check(session.archivist,"neutral archivist instantiated");
            Check(session.player.GetComponent<ZH01PlayerMotor>(),"real CharacterController motor installed");
            if(!HeadlessRequested){Screen.SetResolution(1280,720,false);yield return new WaitForSecondsRealtime(1);Screen.SetResolution(1600,900,false);yield return new WaitForSecondsRealtime(3);}
            yield return Capture("01_ActualChapterHUD");
            yield return UiWiringEvidence(session);
            if(!HeadlessRequested)yield return MaterialEvidence(motor:session.player.GetComponent<ZH01PlayerMotor>());
            hud.OpenMap();Check(hud.MapOpen&&Time.timeScale==0,"map opens and freezes simulation");yield return Capture("02_ActualChapterMap");hud.CloseModal();
            var motor=session.player.GetComponent<ZH01PlayerMotor>();motor.ToggleView();yield return new WaitForSecondsRealtime(.45f);
            if(!HeadlessRequested)CheckFirstPersonMaterials(motor,"first enable");
            yield return Capture("03a_FirstPersonRaise");yield return new WaitForSecondsRealtime(.9f);
            Check(!motor.ThirdPerson&&motor.firstPersonHandsAndRecorder&&motor.firstPersonHandsAndRecorder.activeSelf,"animated first-person prefab active (visual quality separately inspected)");yield return Capture("03_ActualFirstPerson");
            for(int cycle=0;cycle<3;cycle++)
            {
                motor.ToggleView();yield return null;motor.ToggleView();yield return null;
                if(!HeadlessRequested)CheckFirstPersonMaterials(motor,"view toggle cycle "+(cycle+1));
            }
            hud.OpenPause();yield return Capture("04_ActualPause");hud.CloseModal();
            if(!HeadlessRequested)yield return IdlePerformanceEvidence();
            if(MissionRequested)yield return Mission(session,motor);
            Finish();
        }
        bool traversalFailed;
        void CheckFirstPersonMaterials(ZH01PlayerMotor motor,string phase)
        {
            var skin=motor.firstPersonHandsAndRecorder?motor.firstPersonHandsAndRecorder.GetComponentInChildren<SkinnedMeshRenderer>(true):null;
            bool valid=skin&&skin.sharedMaterials.Length>0;
            if(skin)foreach(var material in skin.sharedMaterials)valid&=material&&material.shader.name=="SoundSmuggler/ZH01/LinearActor"&&material.mainTexture;
            Check(valid,"first-person skinned material stays linear with source texture: "+phase);
        }
        IEnumerator UiWiringEvidence(ZH01ChapterSession session)
        {
            var hud=session.hud;var buttons=hud.GetComponentsInChildren<UnityEngine.UI.Button>(true);
            Func<string,UnityEngine.UI.Button> find=name=>Array.Find(buttons,b=>b.name==name);
            Check(hud.transform.Find("ZH01 可交互 HUD v03"),"approved compact HUD v03 root installed");
            var low=find("音调0");var mid=find("音调1");
            if(Check(low&&mid,"real tone buttons exist"))
            {low.onClick.Invoke();yield return null;Check(session.Rules.Data.tone==0,"low-tone click reaches actual chapter rules");mid.onClick.Invoke();yield return null;Check(session.Rules.Data.tone==1,"middle-tone click restores calibration reference");}
            var map=find("展开地图");if(Check(map,"real minimap button exists")){map.onClick.Invoke();Check(hud.MapOpen&&Time.timeScale==0,"minimap click opens detailed map and pauses");hud.CloseModal();}
            var pause=find("打开暂停");if(Check(pause,"real pause button exists")){pause.onClick.Invoke();Check(hud.Paused&&Time.timeScale==0,"pause button blocks simulation");hud.CloseModal();}
            var active=find("释放技能一");if(Check(active,"real skill button exists")){active.onClick.Invoke();yield return null;Check(session.Rules.Data.jamCooldown>0||session.Rules.Data.lureCooldown>0,"skill click triggers equipped ability cooldown");}
        }
        IEnumerator IdlePerformanceEvidence(string reportName = "idle_performance.txt", int sampleCount = 150)
        {
            // Windowed opt-in proof only: excludes screenshot readback, does not claim whole-map performance.
            for(int i=0;i<30;i++)yield return null;
            var samples=new List<float>();var cpu=new List<double>();var gpu=new List<double>();var timings=new FrameTiming[1];
            for(int i=0;i<sampleCount;i++)
            {
                FrameTimingManager.CaptureFrameTimings();yield return null;samples.Add(Time.unscaledDeltaTime*1000);
                if(FrameTimingManager.GetLatestTimings(1,timings)>0){if(timings[0].cpuFrameTime>0)cpu.Add(timings[0].cpuFrameTime);if(timings[0].gpuFrameTime>0)gpu.Add(timings[0].gpuFrameTime);}
            }
            samples.Sort();float sum=0;foreach(float value in samples)sum+=value;
            cpu.Sort();gpu.Sort();var report=new List<string>{
                "SCOPE windowed initialization idle only, not foreground input or traversal benchmark",
                "GPU="+SystemInfo.graphicsDeviceName+" API="+SystemInfo.graphicsDeviceType+" resolution="+Screen.width+"x"+Screen.height,
                "samples="+samples.Count+" medianMs="+samples[samples.Count/2]+" p95Ms="+samples[Mathf.FloorToInt((samples.Count-1)*.95f)]+" maxMs="+samples[samples.Count-1]+" averageFps="+(1000/(sum/samples.Count)),
                "UnityAllocatedBytes="+UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong()+" UnityReservedBytes="+UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong(),
                "targetFps="+Application.targetFrameRate+" vsync="+QualitySettings.vSyncCount+" focused="+Application.isFocused,
                "cpuTimingSamples="+cpu.Count+" cpuMedianMs="+(cpu.Count>0?cpu[cpu.Count/2].ToString():"unavailable")+" gpuTimingSamples="+gpu.Count+" gpuMedianMs="+(gpu.Count>0?gpu[gpu.Count/2].ToString():"unavailable")
            };
            foreach(var camera in FindObjectsOfType<Camera>(true))report.Add("CAMERA "+camera.name+" enabled="+camera.enabled+" active="+camera.gameObject.activeInHierarchy+" mask="+camera.cullingMask+" path="+camera.actualRenderingPath+" target="+(camera.targetTexture?camera.targetTexture.name:"screen"));
            File.WriteAllLines(Path.Combine(folder,reportName),report);
        }
        IEnumerator MaterialEvidence(ZH01PlayerMotor motor)
        {
            var report=new List<string>();var renderers=motor.fullBodyVisual.GetComponentsInChildren<Renderer>(true);
            var originals=new List<Material[]>();var temporary=new List<Material>();
            report.Add("Runtime actor reflection A/B only; not a production material replacement.");
            report.Add("ambient="+RenderSettings.ambientIntensity+" reflection="+RenderSettings.reflectionIntensity+" colorSpace="+QualitySettings.activeColorSpace);
            foreach(var renderer in renderers)
            {
                var mats=renderer.sharedMaterials;originals.Add(mats);var copies=new Material[mats.Length];
                var block=new MaterialPropertyBlock();renderer.GetPropertyBlock(block);
                report.Add(renderer.name+" MPBEmpty="+block.isEmpty);
                for(int i=0;i<mats.Length;i++)
                {
                    var original=mats[i];if(!original)continue;
                    report.Add(original.name+" shader="+original.shader.name+" texture="+(original.mainTexture?original.mainTexture.name:"NONE")+" color="+(original.HasProperty("_Color")?original.color.ToString():"n/a"));
                    var copy=new Material(original);copies[i]=copy;temporary.Add(copy);
                    if(copy.HasProperty("_GlossyReflections")){copy.SetFloat("_GlossyReflections",0);copy.EnableKeyword("_GLOSSYREFLECTIONS_OFF");}
                    if(copy.HasProperty("_SpecularHighlights")){copy.SetFloat("_SpecularHighlights",0);copy.EnableKeyword("_SPECULARHIGHLIGHTS_OFF");}
                }
                renderer.sharedMaterials=copies;
            }
            File.WriteAllLines(Path.Combine(folder,"actor_material_runtime.txt"),report);
            yield return Capture("01b_ActorNoSpecularDiagnostic");
            for(int i=0;i<renderers.Length;i++)renderers[i].sharedMaterials=originals[i];
            foreach(var material in temporary)Destroy(material);
        }
        IEnumerator WalkTo(ZH01ChapterSession session,ZH01PlayerMotor motor,Vector3 target,string label,bool elevatedAnchor=true)
        {
            NavMeshHit start,end;
            // Delivered interactable markers sit approximately one metre above their standing surface.
            // Sample the feet separately; do not mistake a cabinet/roof top for a reachable approach.
            var feet=elevatedAnchor?target-Vector3.up*.95f:target;
            if(!NavMesh.SamplePosition(motor.transform.position,out start,1,NavMesh.AllAreas)||!NavMesh.SamplePosition(feet,out end,.65f,NavMesh.AllAreas))
            {Check(false,"navigation endpoint missing: "+label);traversalFailed=true;yield break;}
            var path=new NavMeshPath();
            if(!NavMesh.CalculatePath(start.position,end.position,NavMesh.AllAreas,path)||path.status!=NavMeshPathStatus.PathComplete)
            {Check(false,"continuous path incomplete: "+label+" start="+start.position+" end="+end.position+" status="+path.status);traversalFailed=true;yield break;}
            for(int cornerIndex=0;cornerIndex<path.corners.Length;cornerIndex++)
            {
                var corner=path.corners[cornerIndex];float tolerance=cornerIndex==path.corners.Length-1?.95f:.18f;
                float deadline=Time.realtimeSinceStartup+Mathf.Max(20,Vector3.Distance(motor.transform.position,corner)*2);
                while(true)
                {
                    var delta=corner-motor.transform.position;var planar=new Vector3(delta.x,0,delta.z);
                    if(planar.magnitude<tolerance&&Mathf.Abs(delta.y)<.6f)break;
                    if(Time.realtimeSinceStartup>deadline||!session.Rules.Alive)
                    {Check(false,"physical movement failed: "+label+" actual="+motor.transform.position+" target="+corner);traversalFailed=true;yield break;}
                    if(session.IsThreatened!=null&&session.IsThreatened())
                    {
                        if(session.Stats.skillOne=="pulse")session.hud.LureRequested();else session.hud.JamRequested();
                    }
                    motor.AimAt(motor.transform.position+planar+Vector3.up*1.65f);
                    motor.Drive(planar.normalized,Mathf.Min(5.3f,planar.magnitude/Mathf.Max(.001f,Mathf.Min(Time.deltaTime,1f/3f))),false,Time.deltaTime);
                    yield return null;
                }
            }
            Check(true,"CharacterController continuous segment: "+label);
        }
        IEnumerator Mission(ZH01ChapterSession session,ZH01PlayerMotor motor)
        {
            motor.inputBlocked=true;
            yield return WalkTo(session,motor,session.environment.clueEntry.position,"spawn to entry clue");if(traversalFailed)yield break;
            motor.AimAt(session.environment.clueEntry.position);yield return null;session.TryInteractFocused();
            if(!Check(session.Rules.Data.entryRead,"entry clue read through physical interaction"))yield break;
            yield return WalkTo(session,motor,session.environment.clueHome.position,"entry to directory");if(traversalFailed)yield break;
            motor.AimAt(session.environment.clueHome.position);yield return null;session.TryInteractFocused();
            if(!Check(session.Rules.Data.directoryRead,"path A evidence read through physical interaction"))yield break;
            yield return WalkTo(session,motor,session.environment.mainSource.position,"directory to hidden cabinet");if(traversalFailed)yield break;
            motor.AimAt(session.environment.mainSource.position);yield return null;session.TryInteractFocused();
            if(!Check(session.Rules.Data.cabinetInspected,"cabinet identified in range and unobstructed"))yield break;
            session.hud.ToneRequested(1);session.hud.RecordingRequested(true);
            yield return new WaitForSecondsRealtime(.6f);yield return Capture("05a_ActualRecordingScan");
            float recordDeadline=Time.realtimeSinceStartup+20;
            while(!session.Rules.MainRecorded&&session.Rules.Alive&&Time.realtimeSinceStartup<recordDeadline)yield return null;
            session.hud.RecordingRequested(false);
            if(!Check(session.Rules.MainRecorded,"calibration and two recording segments completed by actual frame timing"))yield break;
            yield return Capture("05_MainRecordingCarried");
            if(ResumeRequested)
            {
                string run=session.Rules.Data.runId,loadout=session.Rules.Data.loadoutJson;
                bool healed=session.Rules.Data.healingUsed;string storage=ArchiveProfiles.StorageRoot;
                if(!Check(session.Save(),"main recording saved before actual menu round trip"))yield break;
                // Use the actual in-game save/leave callback and loader, not JsonUtility cloning.
                session.hud.SaveAndLeaveRequested();float deadline=Time.realtimeSinceStartup+60;
                while(SceneManager.GetActiveScene().name!="ArchiveMenu"&&Time.realtimeSinceStartup<deadline)yield return null;
                if(!Check(SceneManager.GetActiveScene().name=="ArchiveMenu","save-and-leave returned to real lobby"))yield break;
                yield return null;ArchiveFrontEnd.Instance.Launch("ZhouChapter01");deadline=Time.realtimeSinceStartup+200;
                ZH01ChapterInstaller restored=null;
                while(Time.realtimeSinceStartup<deadline)
                {
                    restored=FindObjectOfType<ZH01ChapterInstaller>();
                    if(restored&&(restored.Ready||!string.IsNullOrEmpty(restored.Error)))break;
                    yield return null;
                }
                if(!Check(restored&&restored.Ready,"chapter reinstantiated after save-and-leave"))yield break;
                session=restored.Session;motor=session.player.GetComponent<ZH01PlayerMotor>();motor.inputBlocked=true;session.hud.autoPauseOnFocusLost=false;
                if(!Check(ArchiveProfiles.StorageRoot==storage&&session.Rules.Data.runId==run&&session.Rules.MainRecorded&&session.Rules.Data.loadoutJson==loadout&&session.Rules.Data.healingUsed==healed,"same isolated profile, run, carried main recording, loadout and support consumption after real scene reload"))yield break;
                yield return Capture("05c_ActualMenuReload");
            }
            if(OptionalRequested)
            {
                yield return WalkTo(session,motor,session.environment.optionalRhythm.position,"main to west optional rhythm");if(traversalFailed)yield break;
                motor.AimAt(session.environment.optionalRhythm.position);yield return null;
                session.hud.RecordingRequested(true);float deadline=Time.realtimeSinceStartup+12;
                while(!session.Rules.Data.rhythmRecorded&&session.Rules.Alive&&Time.realtimeSinceStartup<deadline)yield return null;
                session.hud.RecordingRequested(false);
                if(!Check(session.Rules.Data.rhythmRecorded,"optional rhythm recorded through actual timing and occlusion"))yield break;
                yield return WalkTo(session,motor,session.environment.optionalAccompaniment.position,"west rhythm to north high-platform accompaniment");if(traversalFailed)yield break;
                motor.AimAt(session.environment.optionalAccompaniment.position);yield return null;
                session.hud.RecordingRequested(true);deadline=Time.realtimeSinceStartup+12;
                while(!session.Rules.Data.accompRecorded&&session.Rules.Alive&&Time.realtimeSinceStartup<deadline)yield return null;
                session.hud.RecordingRequested(false);
                if(!Check(session.Rules.Data.accompRecorded&&session.Rules.Stars==3,"both optional recordings carried for three-star rating"))yield break;
                yield return Capture("05b_OptionalRecordingsCarried");
            }
            yield return WalkTo(session,motor,session.environment.extraction.position,"carried recording to extraction",false);if(traversalFailed)yield break;
            motor.AimAt(session.environment.extraction.position);yield return null;session.TryInteractFocused();
            Check(session.Rules.Data.settled,(OptionalRequested?"three-star":"main-only")+" physical extraction settled");yield return Capture("06_Extracted");
        }
        void Finish()
        {
            checks.Add(MissionRequested?"SCOPE isolated "+(OptionalRequested?"main-and-optional":"main-only")+" physical traversal attempt; no OS-input, combat or 95-point release verdict":"SCOPE initialization/UI only; no complete mission traversal, no 95-point release verdict");
            File.WriteAllLines(Path.Combine(folder,"initialization_checks.txt"),checks);
            bool fail=checks.Exists(c=>c.StartsWith("FAIL "));Debug.Log("ZH01_INITIALIZATION_PROOF "+(fail?"FAIL":"PASS"));
#if UNITY_EDITOR
            if(ApprovedRequested && Application.isBatchMode){UnityEditor.EditorApplication.Exit(fail?1:0);return;}
#endif
            Application.Quit(fail?1:0);
        }
    }
}
