using System;
using System.Collections;
using UnityEngine;
using UnityEngine.AI;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    public sealed class ZH01ChapterInstaller : MonoBehaviour
    {
        public ZH01EnvironmentBindings environment;
        public NavMeshData navigation;
        public GameObject playerPrefab, gateGuardPrefab, hearingGuardPrefab, archivistPrefab, firstPersonPrefab;
        public ZH01Hud hudPrefab;
        public Texture2D orthographicMap;
        public bool Ready { get; private set; }
        public string Error { get; private set; }
        public ZH01ChapterSession Session { get; private set; }
        NavMeshDataInstance navInstance;
        ZH01GuardAgent[] guards;
        bool navigationEntered;
        bool HeadlessPhysicsCheck {get{return SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null&&Array.IndexOf(Environment.GetCommandLineArgs(),"-zh01HeadlessCheck")>=0;}}
        void Awake()
        {
            // CI physics checks retain all collision meshes but must not issue GPU instancing to a Null device.
            if(HeadlessPhysicsCheck&&environment)
            {
                var renderer=environment.GetComponent<ZH01InstancedEnvironment>();if(renderer)renderer.renderScene=false;
            }
        }

        IEnumerator Start()
        {
            // Do not let the old front end or environment test spawn another player/HUD.
            if (!environment || !navigation || !playerPrefab || !gateGuardPrefab || !hearingGuardPrefab || !archivistPrefab || !hudPrefab)
            { Fail("第一章接入引用不完整：环境、导航、四角色与HUD均为必需"); yield break; }
            yield return null; Physics.SyncTransforms();
            string why;
            if (!ProbeEnvironment(out why)) { Fail(why); yield break; }
            navInstance = NavMesh.AddNavMeshData(navigation); navigationEntered = navInstance.valid;
            if (!navigationEntered) { Fail("章节导航数据无法加载"); yield break; }
            var hud = Instantiate(hudPrefab,transform);
            hud.navigationMap=orthographicMap;hud.navigationBounds=environment.mapBounds;hud.navigationVerified=orthographicMap!=null;
            Session = gameObject.AddComponent<ZH01ChapterSession>(); Session.environment = environment; Session.hud = hud;
            var pawn = new GameObject("ZH01 player"); pawn.transform.SetParent(transform,false); pawn.transform.position = environment.spawn.position;
            var motor = pawn.AddComponent<ZH01PlayerMotor>(); motor.session = Session;
            var visual = Instantiate(playerPrefab,pawn.transform,false); motor.fullBodyVisual = visual;
            foreach (var collider in visual.GetComponentsInChildren<Collider>(true)) collider.enabled = false;
            var driver = visual.AddComponent<ZH01ActorAnimator>();
            yield return null;
            if (!driver.Ready) { Fail("玩家Avatar/State动画参数未通过正式工程检查"); yield break; }
            var cameraObject = new GameObject("ZH01 player camera"); cameraObject.tag = "MainCamera"; cameraObject.transform.SetParent(transform,false);
            var camera = cameraObject.AddComponent<Camera>(); cameraObject.AddComponent<AudioListener>(); camera.nearClipPlane=.08f;camera.farClipPlane=2000;
            var visuals = environment.GetComponent<ZH01EnvironmentVisuals>();
            if (!visuals) { Fail("环境缺少相机画质配置接口"); yield break; }
            if(!HeadlessPhysicsCheck)visuals.ConfigureCamera(camera);else camera.enabled=false;
            camera.farClipPlane=2000;
            var instanced=environment.GetComponent<ZH01InstancedEnvironment>();if(instanced)instanced.cullingCamera=camera;
            motor.viewCamera=camera; motor.LocomotionUpdated=driver.Locomotion;
            motor.AirPoseUpdated=driver.AirPose;motor.SurfacePoseUpdated=driver.SurfacePose;
            motor.JueyingMotion=true;
            motor.JueyingWater=new ZH01JueyingWater(environment.GetComponent<ZH01InstancedEnvironment>());
            if(firstPersonPrefab)
            {
                motor.firstPersonHandsAndRecorder=Instantiate(firstPersonPrefab,camera.transform,false);
                // Move away/down rather than scaling about the camera (uniform camera-origin scaling does not reduce projected size).
                motor.firstPersonHandsAndRecorder.transform.localPosition=new Vector3(.30f,-.04f,.35f);
                var arms=motor.firstPersonHandsAndRecorder.AddComponent<ZH01FirstPersonView>();arms.session=Session;
            }
            motor.ApplyVisualMode();
            Session.player=pawn.transform; Session.playerCamera=camera;
            if (!Session.Initialize(out why)) { Fail(why); yield break; }
            if (!HeadlessPhysicsCheck)
                Session.gameObject.AddComponent<ZH01PerformanceMode>().Initialize(Session);
            var data=Session.Rules.Data;
            var checkpoint=new Vector3(data.checkpointX,data.checkpointY,data.checkpointZ);
            NavMeshHit location;
            if(!NavMesh.SamplePosition(checkpoint,out location,1,NavMesh.AllAreas)) { Fail("存档检查点不在本版已烘焙行走面，原存档保留"); yield break; }
            motor.RestoreCheckpoint(location.position+Vector3.up*.025f);
            guards=new ZH01GuardAgent[2];
            guards[0]=CreateGuard(gateGuardPrefab,"E01_NPC01",new[]{new Vector3(0,1.65f,58.1f),new Vector3(0,1.65f,75)});
            guards[1]=CreateGuard(hearingGuardPrefab,"E01_NPC02",new[]{new Vector3(-70,.91f,19),new Vector3(-70,.91f,29)});
            if(!guards[0]||!guards[1]){Fail("守卫出生点或巡逻路线未落在导航面");yield break;}
            guards[1].Brain.WindupSeconds=1.05f;guards[1].Brain.RecoverySeconds=1.5f;
            guards[1].patrolPauseSeconds=1.6f;
            guards[0].Brain.WindupSeconds=.672f;guards[0].Brain.RecoverySeconds=.728f;
            Session.IsThreatened=()=>guards[0].Threatening||guards[1].Threatening;
            Session.PlayerInputBlocked=blocked=>motor.inputBlocked=blocked;
            Session.InventoryRequested=()=>{if(ArchiveFrontEnd.Instance)ArchiveFrontEnd.Instance.OpenZhouInventory(hud);else hud.Notify("请从正式大厅进入以使用公共背包");};
            Session.LureEmitted=p=>{foreach(var g in guards)g.Hear(p,18,true);};
            Session.JamEmitted=(p,r)=>{foreach(var g in guards)g.Jam(p,r);};
            ArchiveResolvedStats stats=Session.Stats;
            motor.attackCooldown=stats.cooldown;
            motor.SetCameraGuardEquipment(guards);
            motor.NoiseEmitted=(p,r)=>{foreach(var g in guards)g.Hear(p,r);};
            var combat=pawn.AddComponent<ZH01PlayerCombat>();combat.session=Session;combat.animationDriver=driver;combat.guards=guards;
            var approved=visual.AddComponent<ZH01JueyingActions>();
            approved.actor=visual;approved.motor=motor;approved.driver=driver;approved.session=Session;
            combat.jueying=approved;combat.motor=motor;
            motor.AttackRequested=combat.Attack;Session.PlayerDamaged=combat.Hurt;
            if(!NavMesh.SamplePosition(new Vector3(3,3.175f,-35),out location,2,NavMesh.AllAreas)){Fail("档案师安全落点不可达");yield break;}
            var archivist=Instantiate(archivistPrefab,location.position,Quaternion.identity,transform);archivist.name="E01_NPC03 neutral archivist";
            var dialogueAnchor=new GameObject("Archivist chest interaction anchor").transform;
            dialogueAnchor.SetParent(archivist.transform,false);dialogueAnchor.localPosition=Vector3.up*1.2f;
            Session.archivist=dialogueAnchor;
            var sound=gameObject.AddComponent<ZH01SoundSources>();sound.session=Session;sound.Initialize();
            Ready=true;Error="";Session.Save();
        }
        ZH01GuardAgent CreateGuard(GameObject prefab,string id,Vector3[] points)
        {
            var patrol=new Transform[points.Length];
            for(int i=0;i<points.Length;i++)
            {
                NavMeshHit hit;if(!NavMesh.SamplePosition(points[i],out hit,1,NavMesh.AllAreas))return null;
                var p=new GameObject(id+" patrol "+i);p.transform.SetParent(transform);p.transform.position=hit.position;patrol[i]=p.transform;
            }
            var root=new GameObject(id);root.transform.SetParent(transform);root.transform.position=patrol[0].position;
            var visual=Instantiate(prefab,root.transform,false);var animation=visual.AddComponent<ZH01ActorAnimator>();
            animation.requireHumanoid=false;
            root.AddComponent<NavMeshAgent>();var agent=root.AddComponent<ZH01GuardAgent>();agent.actorId=id;agent.session=Session;agent.animationDriver=animation;agent.patrol=patrol;
            return agent;
        }
        bool ProbeEnvironment(out string error)
        {
            error="";
            foreach(var t in new[]{environment.spawn,environment.extraction,environment.mainSource,environment.optionalRhythm,environment.optionalAccompaniment,environment.clueEntry,environment.clueHome,environment.workshopNote,environment.instrument})
            {
                if(!t){error="环境缺少九个任务锚点之一";return false;}
                RaycastHit hit;
                if(!Physics.Raycast(t.position+Vector3.up*.15f,Vector3.down,out hit,2,~0,QueryTriggerInteraction.Ignore) || Vector3.Angle(hit.normal,Vector3.up)>46)
                {error="锚点未找到可站立地面："+t.name;return false;}
            }
            // Runtime instance only, after actual physics queries. This is NOT full-route acceptance.
            environment.coordinatesVerified=true;
            return environment.Validate(out error);
        }
        void Fail(string error)
        {
            Error=error;Ready=false;Debug.LogError("ZH01_INITIALIZATION_FAILED "+error);
            if(Session&&Session.hud){Session.hud.Notify(error,8);Session.hud.OpenPause();}
        }
        void OnDestroy(){if(navigationEntered&&navInstance.valid)navInstance.Remove();}
    }
}
