using UnityEngine;
namespace SoundSmuggler
{
    public sealed class ArchiveSupportingActors:MonoBehaviour
    {
        ChapterExpedition chapter;CharacterController player,hound;GameObject service;ArchiveModelInstance dogModel,serviceModel;ArchiveLocalPath navigation;
        Vector3 home,target;float investigate,stun,windup,cooldown,healCooldown,gravity;bool testing;
        ArchiveGuardEncounterRules.GuardState guardState=ArchiveGuardEncounterRules.GuardState.Patrol;float guardStateAge;
        public bool Ready=>dogModel&&dogModel.Ready&&serviceModel&&serviceModel.Ready;
        public ArchiveCombatTarget CombatTarget {get;private set;}
        public Vector3 HoundPosition=>hound?hound.transform.position:Vector3.zero;
        public string ServicePrompt=>service&&player&&Vector3.Distance(service.transform.position,player.transform.position)<2?healCooldown>0?"校音员恢复中 "+Mathf.CeilToInt(healCooldown)+"s":"E  校准生命 +25（需采集声音）":"";
        public void Initialize(ChapterExpedition owner,CharacterController body,Vector3 dogSpawn,Vector3 serviceSpawn,bool test)
        {
            chapter=owner;player=body;testing=test;home=dogSpawn;target=home;
            var root=new GameObject("静默猎犬");root.transform.position=home;hound=root.AddComponent<CharacterController>();hound.height=.75f;hound.center=Vector3.up*.375f;hound.radius=.27f;hound.stepOffset=.22f;hound.minMoveDistance=0;
            Physics.IgnoreCollision(hound,player,true);
            dogModel=ArchiveModelInstance.Create(root.transform,"Hound",.85f);navigation=new ArchiveLocalPath(hound,player);
            CombatTarget=root.AddComponent<ArchiveCombatTarget>();CombatTarget.Initialize("静默猎犬",60,.45f,dogModel.transform);
            service=new GameObject("校音员");service.transform.position=serviceSpawn;serviceModel=ArchiveModelInstance.Create(service.transform,"Calibrator",1.65f);
        }
        public void Hear(Vector3 point){if(hound&&!CombatTarget.Downed&&Mathf.Abs(point.y-HoundPosition.y)<2.5f&&Vector3.Distance(point,HoundPosition)<22){target=point;investigate=8;}}
        public bool StunHound(){if(!hound||CombatTarget.Downed||Vector3.Distance(HoundPosition,player.transform.position)>7)return false;Vector3 from=player.transform.position+Vector3.up,to=HoundPosition+Vector3.up*.5f;if(Physics.Linecast(from,to,out var hit)&&hit.collider!=hound)return false;stun=4;windup=0;chapter.RunEvidence.CounterSucceeded("hound-pulse");return true;}
        public bool Heal(){if(!Ready||ArchiveFrontEnd.Instance.Paused||!ArchiveAdvancedEncounterRules.CanCalibratorHeal(chapter.Survival.Health,chapter.SampleMask,healCooldown,ServicePrompt.Length>0))return false;chapter.Survival.RestoreHealth(25);healCooldown=60;serviceModel.Animate("Interact");return true;}
        void Update()
        {
            if(!Ready||testing||ArchiveFrontEnd.Instance.Paused||chapter.Survival.Health<=0)return;
            float dt=Time.deltaTime;cooldown=Mathf.Max(0,cooldown-dt);healCooldown=Mathf.Max(0,healCooldown-dt);
            if(ArchiveBindings.Down("interact"))Heal();
            if(CombatTarget.Downed){windup=0;return;}
            var camera=Camera.main;
            if(camera){
                Vector3 to=HoundPosition+Vector3.up*.5f,delta=to-camera.transform.position;
                if(delta.sqrMagnitude<225&&Vector3.Dot(camera.transform.forward,delta.normalized)>.7f&&
                    (!Physics.Linecast(camera.transform.position,to,out var observedHit)||observedHit.collider==hound))
                    chapter.RunEvidence.GuardObserved("modern-hound");
            }
            if(stun>0){stun-=dt;dogModel.Animate("Listen");return;}
            float distance=Vector3.Distance(HoundPosition,player.transform.position);
            if(chapter.Noise01>.4f&&distance<12)Hear(player.transform.position);
            bool clear=!Physics.Linecast(HoundPosition+Vector3.up*.55f,player.transform.position+Vector3.up,out var sight)||sight.collider==player;
            investigate=Mathf.Max(0,investigate-dt);if(investigate<=0)target=home;
            var perception=new ArchiveGuardEncounterRules.Context{
                distance=distance,
                noise=(investigate>0||chapter.Noise01>.4f)?0.76f:0f,
                lineOfSight=(clear&&!chapter.Survival.Cloaked)?1f:0f,
                scent=chapter.Survival.Quiet?0.1f:0.48f,
                playerHidden=chapter.Survival.Cloaked||chapter.Survival.Quiet,
                playerInSafeZone=false,
                hasRecentClue=investigate>0,
                stateAge=guardStateAge
            };
            var nextState=ArchiveGuardEncounterRules.Step(ArchiveGuardEncounterRules.GuardKind.SilentHound,guardState,perception,dt);
            guardStateAge=nextState==guardState?guardStateAge+dt:0;guardState=nextState;
            if(windup>0){windup-=dt;dogModel.Animate("Listen");if(windup<=0&&distance<1.7f&&clear&&!chapter.Survival.Cloaked){chapter.Survival.ReceiveDamage(ArchiveGuardEncounterRules.AttackDamage(ArchiveGuardEncounterRules.GuardKind.SilentHound,false),"静默猎犬扑击：生命 -12。");cooldown=4;}return;}
            if(ArchiveGuardEncounterRules.CanAttack(ArchiveGuardEncounterRules.GuardKind.SilentHound,guardState,distance,false)&&clear&&!chapter.Survival.Cloaked&&cooldown<=0){windup=.8f;cooldown=4;return;}
            if(guardState==ArchiveGuardEncounterRules.GuardState.Search&&investigate<=0){target=home;}
            else if(guardState==ArchiveGuardEncounterRules.GuardState.Chase){target=player.transform.position;investigate=1.2f;}
            Vector3 move=Vector3.Distance(HoundPosition,target)>.35f?navigation.Steering(target):Vector3.zero;move.y=0;
            if(move.sqrMagnitude>.01f)hound.transform.rotation=Quaternion.Slerp(hound.transform.rotation,Quaternion.LookRotation(move),dt*6);
            gravity=hound.isGrounded?-2:Mathf.Max(-20,gravity-dt*18);float speed=guardState==ArchiveGuardEncounterRules.GuardState.Chase?2.9f:(investigate>0?2.2f:1.5f);hound.Move((move.normalized*speed+Vector3.up*gravity)*dt);dogModel.Animate(move.sqrMagnitude>.01f?"Walk":"Idle");
        }
        void OnDestroy(){if(hound)Destroy(hound.gameObject);if(service)Destroy(service);}
    }
}
