using System;
using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using System.IO;
namespace SoundSmuggler
{
    public sealed class ChapterSurvival:MonoBehaviour
    {
        public int Health {get;private set;}=100;
        public ArchiveCombatTarget CombatTarget {get;private set;}
        public float MeleeCooldown {get;private set;}
        ArchiveCombatLoadout runLoadout;
        public string CurrentWeapon=>runLoadout!=null?runLoadout.Weapon:"fists";
        public bool SwitchWeapon(){
            if(runLoadout==null||!runLoadout.TrySwitch(Blocked||chapter.chapter!=2||pendingWeapon!=null,MeleeCooldown))return false;
            ReportCombat("已切换："+ArchiveLoadout.Name(CurrentWeapon)+" · 鼠标左键攻击");
            return true;
        }
        float combatFeedbackUntil;string combatFeedback;
        float encounterStateAge;
        public string CombatFeedback=>Time.time<combatFeedbackUntil?combatFeedback:"";
        void ReportCombat(string text){Feedback=combatFeedback=text;combatFeedbackUntil=Time.time+3;}
        public bool Melee(){
            if(Blocked||MeleeCooldown>0||chapter.chapter!=2)return false;
            string weapon=CurrentWeapon;
            MeleeCooldown=ArchiveLoadout.Cooldown(weapon);Heard(player.transform.position);var pv=view.GetComponent<ArchivePlayerView>();if(pv)pv.PlayAction(ArchiveAnimationRules.WeaponClip(weapon,ArchiveAnimationRules.WeaponPhase.Primary),MeleeCooldown);
            var visual=view.GetComponent<ArchiveWeaponView>();if(!visual)visual=view.gameObject.AddComponent<ArchiveWeaponView>();visual.Swing(MeleeCooldown);
            if(ArchiveLoadout.Windup(weapon)>0){pendingWeapon=weapon;strikeDelay=ArchiveLoadout.Windup(weapon);return true;}
            ResolveStrike(weapon);return true;
        }
        string pendingWeapon;float strikeDelay;
        void ResolveStrike(string weapon){
            ArchiveCombatTarget closest=null;float distance=float.MaxValue;
            foreach(var target in FindObjectsOfType<ArchiveCombatTarget>())if(target.CanHit(player.transform,view.transform.forward,ArchiveLoadout.Reach(weapon))){float d=Vector3.Distance(player.transform.position,target.transform.position);if(d<distance){distance=d;closest=target;}}
            if(!closest){ReportCombat("攻击落空：请面对目标并保持有效距离；不能穿墙命中。");return;}
            int damage=ArchiveLoadout.Damage(weapon);closest.Damage(damage);ReportCombat(closest.Downed?closest.Title+"已击倒，本局不再追踪。":closest.Title+"受击 -"+damage+" · 生命 "+closest.Health+" / "+closest.MaxHealth);
        }
        public float CloakCooldown {get;private set;}
        public float PulseCooldown {get;private set;}
        public float DecoyCooldown {get;private set;}
        public float QuietCooldown {get;private set;}
        public bool Quiet=>quietTime>0;
        public string ActiveSkillId(int slot)=>runLoadout!=null?runLoadout.Skill(slot):null;
        public float ActiveSkillMaximum(int slot) {
            string id=ActiveSkillId(slot);
            if(id=="pulse")return pulseMaximum;
            return id=="cloak"?20:id=="quiet"?16:id=="decoy"?8:id=="parry"?12:id=="echo"?18:0;
        }
        float pulseMaximum=10;
        public bool UseActiveSkill(int slot) {
            if(slot<0||slot>1||runLoadout==null)return false;
            string id=runLoadout!=null?runLoadout.Skill(slot):"pulse";
            return id=="cloak"?Cloak():id=="quiet"?QuietStep():id=="decoy"?Decoy():id=="parry"?Parry():id=="echo"?Echo():Pulse();
        }
        public float ActiveSkillCooldown(int slot) {
            if(slot<0||slot>1||runLoadout==null)return 0;
            string id=runLoadout!=null?runLoadout.Skill(slot):"pulse";
            return id=="cloak"?CloakCooldown:id=="quiet"?QuietCooldown:id=="decoy"?DecoyCooldown:id=="parry"?ParryCooldown:id=="echo"?EchoCooldown:PulseCooldown;
        }
        public float ParryCooldown {get;private set;}public float EchoCooldown {get;private set;}
        float parryTime,echoTime,echoBeat;Vector3 echoPosition;GameObject echoVisual;
        public bool Parry(){if(Blocked||ParryCooldown>0)return false;parryTime=1;ParryCooldown=12;Feedback="共振格挡：1 秒内抵消一次伤害，近身巡听者失衡。";return true;}
        public bool Echo(){
            if(Blocked||EchoCooldown>0||chapter.SampleMask==0)return false;
            Vector3 from=player.transform.position+Vector3.up;echoPosition=from+player.transform.forward*5;
            if(Physics.Raycast(from,player.transform.forward,out var hit,5))echoPosition=hit.point-player.transform.forward*.6f;
            echoPosition.y=player.transform.position.y;EchoCooldown=18;echoTime=5;echoBeat=0;cloakTime=0;
            if(echoVisual){Destroy(echoVisual.GetComponent<Renderer>().material);Destroy(echoVisual);}echoVisual=GameObject.CreatePrimitive(PrimitiveType.Capsule);Destroy(echoVisual.GetComponent<Collider>());echoVisual.name="声学回声分身";echoVisual.transform.position=echoPosition+Vector3.up*.9f;echoVisual.transform.localScale=new Vector3(.45f,.85f,.45f);
            var mat=new Material(Shader.Find("Standard"));mat.color=new Color(.12f,.7f,.65f);echoVisual.GetComponent<Renderer>().material=mat;
            Feedback="回声分身持续 5 秒发声；守卫仍优先追踪可见玩家。";return true;
        }
        float quietTime;
        public bool QuietStep(){if(Blocked||QuietCooldown>0)return false;quietTime=6;QuietCooldown=16;Feedback="静步 6 秒：降低移动速度，缩短巡听者的发现距离。";return true;}
        public bool Cloaked=>cloakTime>0;
        public string State {get;private set;}="巡逻";
        public Vector3 EnemyPosition=>enemy?enemy.transform.position:Vector3.zero;
        public string Feedback {get;private set;}="采样会吸引巡听者，先观察再行动。";
        public bool HasEnemy=>enemy!=null;
        public void ReceiveDamage(int amount,string message){if(Blocked)return;if(amount>0&&parryTime>0){parryTime=0;if(enemy&&Vector3.Distance(player.transform.position,EnemyPosition)<3&&ClearSight()){stunTime=2;attackTime=0;}Feedback="格挡成功，已抵消此次伤害。";return;}pendingWeapon=null;Health=Mathf.Max(0,Health-Mathf.Max(0,amount));Feedback=message;var pv=view.GetComponent<ArchivePlayerView>();if(pv)pv.PlayAction("Hurt",.55f);if(Health==0){ArchiveFrontEnd.Instance.Pause(true);ArchiveFrontEnd.Instance.Show("defeat");}}
        public void RestoreHealth(int amount){if(Blocked)return;Health=Mathf.Min(100,Health+Mathf.Max(0,amount));Feedback="校音员已稳定生命状态。";}
        public void RestoreHealthFromInventory(int amount){if(Health<=0)return;Health=Mathf.Min(100,Health+Mathf.Max(0,amount));Feedback="医疗包已恢复生命。";}
        ChapterExpedition chapter;CharacterController player,enemy;Camera view;
        Vector3[] route;int waypoint;Vector3 investigation;
        ArchiveGuardEncounterRules.GuardState guardState=ArchiveGuardEncounterRules.GuardState.Patrol;
        float cloakTime,stunTime,investigateTime,attackTime,attackCooldown,gravity;
        Animation animation;string currentClip;
        bool deterministic;
        ArchiveLocalPath navigation;
        public void Initialize(ChapterExpedition owner,CharacterController body,Camera camera,Vector3[] patrol,bool test)
        {
            chapter=owner;player=body;view=camera;route=patrol;deterministic=test;
            var entry=ArchiveLoadoutResolver.FromLedger(ArchiveLoadout.Ledger);
            if(entry==null||!entry.Valid()){Debug.LogWarning("Invalid entry loadout; using safe run-only defaults.");entry=new ArchiveLoadoutSnapshot();}
            runLoadout=new ArchiveCombatLoadout(entry);
            pulseMaximum=owner.EntryStats.pulseCooldown;
            var weaponView=view.GetComponent<ArchiveWeaponView>();
            if(!weaponView)weaponView=view.gameObject.AddComponent<ArchiveWeaponView>();
            weaponView.Bind(this);
            var prefab=Resources.Load<GameObject>("ArchiveActors/Listener");
            if(!prefab){Debug.LogError("LISTENER_MODEL_MISSING");return;}
            var root=new GameObject("巡听者监管者");root.transform.position=route[route.Length-1];
            enemy=root.AddComponent<CharacterController>();enemy.height=1.9f;enemy.center=Vector3.up*.95f;enemy.radius=.28f;enemy.minMoveDistance=0;enemy.stepOffset=.3f;
            // Damage is resolved by attack rules, not by physically trapping the player in a narrow passage.
            Physics.IgnoreCollision(enemy,player,true);
            navigation=new ArchiveLocalPath(enemy,player);
            // Keep unit correction on an unanimated parent; FBX clips can animate the imported root scale.
            var model=new GameObject("Listener visual anchor");model.transform.SetParent(root.transform,false);
            Instantiate(prefab,model.transform,false);
            var renderers=model.GetComponentsInChildren<Renderer>();
            Bounds bounds=new Bounds(root.transform.position,Vector3.zero);bool first=true;
            foreach(var r in renderers)
            {
                if(first){bounds=r.bounds;first=false;}else bounds.Encapsulate(r.bounds);
                var materials=r.sharedMaterials;
                for(int i=0;i<materials.Length;i++)
                {
                    string key=materials[i]?materials[i].name.Replace(" (Instance)",""):"Graphite";
                    materials[i]=Resources.Load<Material>("ArchiveProps/"+key)??Resources.Load<Material>("ArchiveProps/Graphite");
                }
                r.sharedMaterials=materials;
            }
            animation=model.GetComponentInChildren<Animation>();CombatTarget=root.AddComponent<ArchiveCombatTarget>();CombatTarget.Initialize("巡听者",100,1.0f,model.transform);Physics.SyncTransforms();
            StartCoroutine(NormalizeListener(model,renderers));
            Debug.Log("LISTENER_READY chapter="+owner.chapter+" renderers="+renderers.Length+" legacyAnimation="+(animation!=null));
            if(Array.Exists(Environment.GetCommandLineArgs(),a=>a=="-survivaltest")){deterministic=true;StartCoroutine(Playtest());}
        }
        IEnumerator NormalizeListener(GameObject anchor,Renderer[] renderers)
        {
            foreach(var r in renderers){r.forceRenderingOff=true;var skin=r as SkinnedMeshRenderer;if(skin)skin.updateWhenOffscreen=true;}
            if(animation)foreach(AnimationState clip in animation)if(clip.name.Contains("Idle")){animation.Play(clip.name);clip.time=0;animation.Sample();break;}
            for(int i=0;i<5;i++)yield return null;
            if(!anchor||renderers.Length==0)yield break;
            Bounds b=renderers[0].bounds;foreach(var r in renderers)b.Encapsulate(r.bounds);
            float before=b.size.y;
            if(before>.000001f){float scale=2.02f/before;float bottom=b.min.y-anchor.transform.position.y;anchor.transform.localScale*=scale;anchor.transform.localPosition=Vector3.up*(-bottom*scale);}
            foreach(var r in renderers)r.forceRenderingOff=false;
            yield return null;
            b=renderers[0].bounds;foreach(var r in renderers)b.Encapsulate(r.bounds);
            Debug.Log("LISTENER_VISUAL_NORMALIZED before="+before+" after="+b.size.y+" bottom="+b.min.y+" root="+enemy.transform.position);
        }
        public bool Cloak()
        {
            if(Blocked||!ArchiveCombatLoadoutRules.CanUseSkill("cloak",chapter.SampleMask,CloakCooldown,false))return false;
            cloakTime=5;CloakCooldown=20;attackTime=0;var pv=view.GetComponent<ArchivePlayerView>();if(pv)pv.PlayAction("Cloak");Feedback="静默隐身 5 秒；采样或攻击将解除。";return true;
        }
        public bool Pulse()
        {
            if(Blocked)return false;
            if(PulseCooldown>0){Feedback="干扰冷却中："+Mathf.CeilToInt(PulseCooldown)+" 秒。";return false;}
            if(chapter.SampleMask==0){Feedback="先采集至少一段声音，才能发出干扰脉冲。";return false;}
            PulseCooldown=pulseMaximum;cloakTime=0;
            var playerView=view.GetComponent<ArchivePlayerView>();if(playerView)playerView.PlayAction("Pulse");
            if(chapter.SupportingActors)chapter.SupportingActors.StunHound();
            if(enemy&&!CombatTarget.Downed&&Vector3.Distance(player.transform.position,EnemyPosition)<7&&ClearSight())
            {stunTime=4;attackTime=0;chapter.RunEvidence.CounterSucceeded("listener-pulse");Feedback="巡听者失谐 4 秒，趁机脱离。";}
            else Feedback="脉冲未命中：需要 7 米内且无遮挡。";
            return true;
        }
        public bool Decoy()
        {
            if(Blocked||!ArchiveCombatLoadoutRules.CanUseSkill("decoy",chapter.SampleMask,DecoyCooldown,false))return false;
            var origin=player.transform.position+Vector3.up;Vector3 target=origin+player.transform.forward*6;
            if(Physics.Raycast(origin,player.transform.forward,out var hit,6))target=hit.point-player.transform.forward*.5f;
            target.y=player.transform.position.y;Heard(target);DecoyCooldown=8;Feedback="回声诱饵已投放，巡听者正在调查声音。";return true;
        }
        bool Blocked=>!player||Health<=0||(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused);
        public void Heard(Vector3 where){
            cloakTime=0;
            EmitSound(where);
        }
        public void BeginRecording(bool masked){cloakTime=0;if(!masked)EmitSound(player.transform.position);}
        public void EmitSound(Vector3 where){
            if(chapter.SupportingActors)chapter.SupportingActors.Hear(where);
            // A sound is a bounded event, not permission to read the player's live position.
            if(!enemy||CombatTarget.Downed||Mathf.Abs(where.y-EnemyPosition.y)>2.5f||Vector3.Distance(where,EnemyPosition)>14)return;
            if(CanSeePlayer())return; // Visible player takes precedence over a thrown decoy.
            investigation=where;investigateTime=7;
        }
        bool CanSeePlayer(){
            if(!enemy||!player||Cloaked||CombatTarget.Downed)return false;
            Vector3 delta=player.transform.position-EnemyPosition;
            if(delta.magnitude>=(Quiet?5:10)||Mathf.Abs(delta.y)>2.5f)return false;
            delta.y=0;
            return (delta.sqrMagnitude<.01f||Vector3.Dot(enemy.transform.forward,delta.normalized)>=.5f)&&ClearSight();
        }
        bool ClearSight()
        {
            Vector3 a=EnemyPosition+Vector3.up*1.5f,b=player.transform.position+Vector3.up*1.1f;
            if(Mathf.Abs(a.y-b.y)>2.5f)return false;
            return !Physics.Linecast(a,b,out var hit)||hit.collider==player;
        }
        void Update()
        {
            if(Blocked||!enemy||deterministic)return;
            if((!ArchiveFrontEnd.Active||ArchiveFrontEnd.Instance.GameplayInputReady)&&!ArchiveReferenceHud.PointerMode&&ArchiveBindings.Down("switch"))SwitchWeapon();
            Tick(Time.deltaTime);
        }
        void Tick(float dt)
        {
            if(Blocked||!enemy)return;
            MeleeCooldown=Mathf.Max(0,MeleeCooldown-dt);
            if(view&&enemy&&!CombatTarget.Downed){
                Vector3 eye=EnemyPosition+Vector3.up,observationDelta=eye-view.transform.position;
                if(observationDelta.sqrMagnitude<225&&Vector3.Dot(view.transform.forward,observationDelta.normalized)>.7f&&ClearSight())
                    chapter.RunEvidence.GuardObserved("modern-listener");
            }
            ParryCooldown=Mathf.Max(0,ParryCooldown-dt);EchoCooldown=Mathf.Max(0,EchoCooldown-dt);parryTime=Mathf.Max(0,parryTime-dt);
            if(pendingWeapon!=null){strikeDelay-=dt;if(strikeDelay<=0){var weapon=pendingWeapon;pendingWeapon=null;ResolveStrike(weapon);}}
            if(echoTime>0){echoTime-=dt;echoBeat-=dt;if(echoBeat<=0){EmitSound(echoPosition);echoBeat=1;}if(echoTime<=0&&echoVisual){Destroy(echoVisual.GetComponent<Renderer>().material);Destroy(echoVisual);}}
            QuietCooldown=Mathf.Max(0,QuietCooldown-dt);quietTime=Mathf.Max(0,quietTime-dt);
            CloakCooldown=Mathf.Max(0,CloakCooldown-dt);PulseCooldown=Mathf.Max(0,PulseCooldown-dt);DecoyCooldown=Mathf.Max(0,DecoyCooldown-dt);cloakTime=Mathf.Max(0,cloakTime-dt);attackCooldown=Mathf.Max(0,attackCooldown-dt);
            if(!deterministic&&(!ArchiveFrontEnd.Active||ArchiveFrontEnd.Instance.GameplayInputReady)){
                if(ArchiveBindings.Down("active1"))UseActiveSkill(0);
                if(!ArchiveReferenceHud.PointerMode&&ArchiveBindings.Down("attack")){if(chapter.chapter==2)Melee();else Pulse();}
                if(ArchiveBindings.Down("active2"))UseActiveSkill(1);
            }
            if(CombatTarget.Downed){State="已击倒";attackTime=0;return;}
            if(stunTime>0){stunTime-=dt;State="失谐";Animate("Listen");return;}
            float distance=Vector3.Distance(EnemyPosition,player.transform.position);
            bool visible=CanSeePlayer();
            var perception=new ArchiveGuardEncounterRules.Context{
                distance=distance,
                noise=(investigateTime>0)?0.72f:0f,
                lineOfSight=visible?1f:0f,
                scent=(quietTime>0)?0.12f:0.42f,
                playerHidden=Cloaked||Quiet,
                playerInSafeZone=route!=null&&route.Length>0&&!visible&&investigateTime<=0&&Vector3.Distance(player.transform.position,route[0])<2.5f,
                hasRecentClue=investigateTime>0,
                stateAge=encounterStateAge
            };
            var nextGuardState=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.Listener,guardState,perception,dt);
            encounterStateAge=nextGuardState==guardState?encounterStateAge+dt:0;
            guardState=nextGuardState;
            if(guardState==ArchiveGuardEncounterRules.GuardState.Stunned){State="失谐";Animate("Listen");return;}
            // Search must expire: replenishing this timer every frame caused endless investigation.
            if(attackTime>0)
            {
                attackTime-=dt;State="攻击蓄力 · 退开！";Animate("Interact");
                if(attackTime<=0)
                {
                    if(!Cloaked&&distance<2.3f&&ClearSight())ReceiveDamage(25,"受到声压攻击：生命 -25。");
                    attackCooldown=3;
                    if(Health==0){ArchiveFrontEnd.Instance.Pause(true);ArchiveFrontEnd.Instance.Show("defeat");}
                }
                return;
            }
            if(ArchiveGuardEncounterRules.CanAttack(ArchiveGuardEncounterRules.GuardKind.Listener,guardState,distance,perception.playerInSafeZone)&&attackCooldown<=0){attackTime=1.1f;State="攻击蓄力 · 退开！";return;}
            Vector3 target;
            if(visible){State="追踪";target=player.transform.position;investigation=target;investigateTime=7;}
            else if(investigateTime>0){investigateTime-=dt;State=Vector3.Distance(EnemyPosition,investigation)<.8f?"搜索最后已知位置":"调查声源";target=investigation;}
            else {State="巡逻";target=route[waypoint];if(Vector3.Distance(EnemyPosition,target)<.65f)waypoint=(waypoint+1)%route.Length;}
            Vector3 delta=deterministic?target-EnemyPosition:navigation.Steering(target);delta.y=0;
            if(delta.sqrMagnitude>.04f)enemy.transform.rotation=Quaternion.Slerp(enemy.transform.rotation,Quaternion.LookRotation(delta),dt*5);
            gravity=enemy.isGrounded?-2:Mathf.Max(-20,gravity-18*dt);
            // LocalPath advances within 0.25 m. A 0.346 m movement cutoff stranded actors before that threshold.
            bool moving=delta.sqrMagnitude>.0025f;
            enemy.Move(((moving?delta.normalized:Vector3.zero)*(visible?2.8f:1.5f)+Vector3.up*gravity)*dt);Animate(moving?"Walk":"Idle");
        }
        void Animate(string action)
        {
            if(!animation||currentClip==action)return;
            foreach(AnimationState clip in animation)if(clip.name.IndexOf(action,StringComparison.OrdinalIgnoreCase)>=0)
            {animation.CrossFade(clip.name,.18f);currentClip=action;return;}
        }
        IEnumerator Playtest()
        {
            yield return null;yield return null;
            float readyDeadline=Time.realtimeSinceStartup+10;
            while(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused&&Time.realtimeSinceStartup<readyDeadline)yield return null;
            var report=new List<string>();bool ok=true;Action<bool,string> check=(pass,name)=>{report.Add((pass?"PASS ":"FAIL ")+name);ok&=pass;};
            check(HasEnemy&&animation,"Model and animation component loaded");
            check(!Blocked,"Loading completed before combat tests");
            check(!UseActiveSkill(-1)&&!UseActiveSkill(2),"Invalid skill slots cannot invoke a fallback ability");
            check(!Pulse()&&!Decoy(),"Uncollected sound cannot power pulse or decoy");
            var arena=GameObject.CreatePrimitive(PrimitiveType.Cube);arena.name="Combat validation floor";
            arena.transform.position=new Vector3(1100,-.25f,1100);arena.transform.localScale=new Vector3(24,.5f,24);
            player.enabled=false;player.transform.position=new Vector3(1100,.05f,1100);player.enabled=true;
            enemy.enabled=false;enemy.transform.position=player.transform.position+Vector3.forward*1.4f;enemy.enabled=true;Physics.SyncTransforms();
            check(ClearSight(),"Attack corridor unobstructed");
            enemy.transform.rotation=Quaternion.LookRotation(enemy.transform.position-player.transform.position);
            check(!CanSeePlayer(),"Player behind listener is outside its 120 degree vision cone");
            investigateTime=0;Heard(EnemyPosition+Vector3.right*30);check(investigateTime==0,"Distant sound does not alert listener");
            Heard(EnemyPosition+Vector3.up*12);check(investigateTime==0,"Sound on another floor does not alert listener");
            Heard(player.transform.position);check(investigateTime>0,"Nearby sound behind listener creates investigation point");
            enemy.transform.rotation=Quaternion.LookRotation(player.transform.position-enemy.transform.position);
            check(CanSeePlayer(),"Visible player in front is detected");
            Vector3 remembered=investigation;Heard(EnemyPosition+Vector3.right*4);check(investigation==remembered,"Decoy cannot replace clearly visible player with a sound target");
            Tick(.01f);check(Health==100&&attackTime>0,"Attack telegraphed before damage");
            Tick(1.2f);check(Health==75,"Close-range attack removes 25 health");
            var configured=ArchiveV20Progression.ForSession(ArchiveFrontEnd.Instance.IsGuest);
            check(configured.EquipSkill(0,"cloak")&&runLoadout.Skill(0)=="pulse","Changing profile mid-run does not replace entry skill");
            var skillFixture=new ArchiveLoadoutSnapshot{activeOne="cloak",activeTwo="decoy"};
            runLoadout=new ArchiveCombatLoadout(skillFixture);
            check(UseActiveSkill(0)&&!UseActiveSkill(0),"Entry F slot invokes cloak and cannot bypass cooldown");
            check(configured.EquipSkill(0,"pulse"),"Restore default pulse slot after isolated test");
            int health=Health;Tick(1);check(Health==health&&Cloaked,"Cloak prevents direct detection");
            ArchiveFrontEnd.Instance.Pause(true);float cooldown=CloakCooldown;Tick(2);check(CloakCooldown==cooldown&&!Pulse(),"Paused skills and cooldowns remain frozen");ArchiveFrontEnd.Instance.Pause(false);
            Heard(player.transform.position);check(!Cloaked&&investigateTime>0,"Sound breaks cloak and preserves nearby threat investigation");
            cloakTime=2;Vector3 remoteSpeaker=EnemyPosition+Vector3.right*4;EmitSound(remoteSpeaker);check(Cloaked&&investigation==remoteSpeaker,"Remote speaker attracts investigation without removing player cloak");
            BeginRecording(true);check(!Cloaked&&investigation==remoteSpeaker,"Masked recording removes cloak without revealing recording position");
            player.enabled=false;player.transform.position=chapter.MapNodes[0];player.enabled=true;Physics.SyncTransforms();chapter.TrySampleNearest();
            enemy.enabled=false;enemy.transform.position=player.transform.position+Vector3.forward*1.3f;enemy.enabled=true;Physics.SyncTransforms();
            check(Pulse()&&stunTime>0&&!Pulse(),"Collected sample enables stun, prevents cooldown reuse");
            check(Decoy()&&investigateTime>0&&!Decoy(),"Decoy creates investigation and respects cooldown");
            check(QuietStep()&&Quiet&&!QuietStep(),"Quiet step activates and rejects cooldown reuse");
            for(int frame=0;frame<6;frame++)yield return null;
            check(chapter.SupportingActors&&chapter.SupportingActors.Ready,"Supporting Blender actors initialized");
            if(chapter.SupportingActors){player.enabled=false;player.transform.position=GameObject.Find("校音员").transform.position+Vector3.forward;player.enabled=true;Physics.SyncTransforms();int beforeHeal=Health;check(chapter.SupportingActors.Heal()&&Health==Mathf.Min(100,beforeHeal+25)&&!chapter.SupportingActors.Heal(),"Calibrator restores health once then respects cooldown");}
            ArchiveFrontEnd.Instance.Pause(true);float quietBefore=QuietCooldown;Tick(3);check(QuietCooldown==quietBefore,"Quiet step cooldown pauses");ArchiveFrontEnd.Instance.Pause(false);
            var floor=GameObject.CreatePrimitive(PrimitiveType.Cube);floor.name="Navigation test floor";floor.transform.position=new Vector3(1000,-.25f,1003);floor.transform.localScale=new Vector3(24,.5f,24);
            var obstacle=GameObject.CreatePrimitive(PrimitiveType.Cube);obstacle.name="Navigation test wall";obstacle.transform.position=new Vector3(1000,1.4f,1003);obstacle.transform.localScale=new Vector3(4,2.8f,.7f);
            enemy.enabled=false;enemy.transform.position=new Vector3(1000,.05f,1000);enemy.enabled=true;Physics.SyncTransforms();
            var router=new ArchiveLocalPath(enemy,player);Vector3 destination=new Vector3(1000,.05f,1007);float navigationTime=0;float maxDetour=0;
            while(navigationTime<14&&Vector3.Distance(EnemyPosition,destination)>.8f)
            {
                Vector3 steering=router.Steering(destination);steering.y=0;enemy.Move((steering.normalized*2.8f+Vector3.down*2)*Time.deltaTime);maxDetour=Mathf.Max(maxDetour,Mathf.Abs(EnemyPosition.x-1000));navigationTime+=Time.deltaTime;yield return null;
            }
            check(Vector3.Distance(EnemyPosition,destination)<.85f&&maxDetour>2,"Local navigation routes around a solid wall using controller collision");Destroy(obstacle);
            if(chapter.chapter==2){
            player.enabled=false;player.transform.position=EnemyPosition+Vector3.forward*1.5f;player.enabled=true;player.transform.rotation=Quaternion.LookRotation(EnemyPosition-player.transform.position);view.transform.localRotation=Quaternion.identity;Physics.SyncTransforms();
            check(!CombatTarget.CanHit(player.transform,-player.transform.forward,2.3f),"Melee rejects target behind attacker");
            check(!CombatTarget.CanHit(player.transform,player.transform.forward,.5f),"Melee rejects target outside reach");
            var shield=GameObject.CreatePrimitive(PrimitiveType.Cube);shield.transform.position=(player.transform.position+EnemyPosition)*.5f+Vector3.up;shield.transform.localScale=new Vector3(2,2,.15f);Physics.SyncTransforms();
            check(!CombatTarget.CanHit(player.transform,player.transform.forward,2.3f),"Melee cannot hit through wall");Destroy(shield);yield return null;Physics.SyncTransforms();
            report.Add("COMBAT_DIAGNOSTIC player="+player.transform.position+" enemy="+EnemyPosition+" facing="+view.transform.forward+" hit="+CombatTarget.CanHit(player.transform,view.transform.forward,2.3f)+" paused="+ArchiveFrontEnd.Instance.Paused);
            foreach(var hit in Physics.RaycastAll(player.transform.position+Vector3.up,(EnemyPosition-player.transform.position).normalized,2.3f))report.Add("COMBAT_COLLIDER "+hit.collider.name);
            int before=CombatTarget.Health;bool swung=Melee();report.Add("COMBAT_SWING "+swung+" HP="+CombatTarget.Health+" feedback="+Feedback);check(swung&&CombatTarget.Health==before-25&&!Melee(),"Melee deals 25 and rejects immediate repeated click");
            ArchiveFrontEnd.Instance.Pause(true);float attackBefore=MeleeCooldown;Tick(2);check(MeleeCooldown==attackBefore&&!Melee(),"Melee freezes and rejects input while paused");ArchiveFrontEnd.Instance.Pause(false);
            for(int n=0;n<3;n++){MeleeCooldown=0;Melee();}
            check(CombatTarget.Downed&&!enemy.enabled,"Listener is downed with collision disabled after four hits");
            int safeHealth=Health;Tick(2);EmitSound(player.transform.position);check(State=="已击倒"&&Health==safeHealth&&!CanSeePlayer(),"Downed listener cannot attack or detect player");
            check(!CombatTarget.Damage(25)&&CombatTarget.Health==0,"Downed target rejects further damage");
            var dog=chapter.SupportingActors.CombatTarget;var dogBody=dog.GetComponent<CharacterController>();dogBody.enabled=false;dog.transform.position=player.transform.position+player.transform.forward*1.5f;dogBody.enabled=true;Physics.SyncTransforms();
            for(int n=0;n<3;n++){MeleeCooldown=0;Melee();}
            check(dog.Downed&&!dogBody.enabled&&!chapter.SupportingActors.StunHound(),"Hound can be downed by three hits and cannot be stunned afterward");
            MeleeCooldown=1;Tick(.5f);check(Mathf.Abs(MeleeCooldown-.5f)<.001f,"Player cooldowns keep running after listener defeat");
            player.enabled=false;player.transform.position=chapter.MapNodes[1];player.enabled=true;Physics.SyncTransforms();chapter.TrySampleNearest();check((chapter.SampleMask&2)!=0,"Player can collect a new voice sample after both enemies are defeated");
            }
            Destroy(floor);
            Destroy(arena);
            report.Add("RESULT="+(ok?"PASS":"FAIL"));report.Add("Rule test uses actual colliders and scripted positions; not full-map AI navigation or manual play.");
            string folder=Path.Combine(Application.dataPath,"..","ArchiveValidation");Directory.CreateDirectory(folder);File.WriteAllLines(Path.Combine(folder,"SurvivalReport.txt"),report);Debug.Log("SURVIVAL_TEST "+(ok?"PASS":"FAIL"));yield return new WaitForSecondsRealtime(1);Application.Quit(ok?0:2);
        }
        void OnDestroy(){if(enemy)Destroy(enemy.gameObject);}
    }
}
