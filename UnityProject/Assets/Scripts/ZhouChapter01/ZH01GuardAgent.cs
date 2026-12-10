using UnityEngine;
using UnityEngine.AI;

namespace SoundSmuggler
{
    [RequireComponent(typeof(NavMeshAgent))]
    public sealed class ZH01GuardAgent : MonoBehaviour
    {
        public string actorId;
        public ZH01ChapterSession session;
        public ZH01ActorAnimator animationDriver;
        public Transform[] patrol;
        public float patrolPauseSeconds;
        public ZH01GuardRules Brain { get; private set; } = new ZH01GuardRules();
        NavMeshAgent nav;
        bool freshNoise;
        bool lureNoise;
        ZH01EvidencePoint noisePoint;
        int patrolIndex;
        float goalRefresh, observation;
        float resumePatrolAt;
        ActorSkills.SkillAnimationSignals attackSignals;
        bool attackCommitted, impactConsumed;
        ZH01GuardAttackVfx attackVfx;
        readonly RaycastHit[] rayHits = new RaycastHit[32];
        ZH01GuardRules.Mode previous;
        public bool Threatening { get { return Brain.State == ZH01GuardRules.Mode.Chase || Brain.State == ZH01GuardRules.Mode.Windup; } }
        bool AcceptsCombatInput {get{return session&&session.IsReady&&session.hud&&!session.hud.Paused&&session.Rules.Alive&&!session.Rules.Frozen;}}

        void Awake() { nav = GetComponent<NavMeshAgent>(); nav.speed = 2.4f; nav.angularSpeed = 180; nav.acceleration = 8; nav.stoppingDistance = .25f; }
        void Start()
        {
            attackVfx=GetComponent<ZH01GuardAttackVfx>();
            if(!attackVfx)attackVfx=gameObject.AddComponent<ZH01GuardAttackVfx>();
            attackSignals=GetComponentInChildren<ActorSkills.SkillAnimationSignals>();
            if(attackSignals)attackSignals.onImpact.AddListener(AnimationImpact);
        }
        void OnDestroy(){if(attackSignals)attackSignals.onImpact.RemoveListener(AnimationImpact);}
        void AnimationImpact()
        {
            if(!attackCommitted||impactConsumed||!session||!session.IsReady||session.hud.Paused||!session.Rules.Alive||session.Rules.Frozen)return;
            if(Brain.State!=ZH01GuardRules.Mode.Windup&&Brain.State!=ZH01GuardRules.Mode.Recovery)return;
            impactConsumed=true;
            Vector3 offset=session.player.position-transform.position;
            bool hit=offset.magnitude<=Brain.AttackReach&&Vector3.Angle(transform.forward,offset)<60&&ClearLine(transform.position+Vector3.up*1.55f,session.player.position+Vector3.up*1.1f,session.player);
            if(attackVfx)attackVfx.Release(hit,session.player.position+Vector3.up*1.1f,Brain.AttackReach);
            if(hit)session.TakeDamage(20);
        }
        static Vector3 V(ZH01EvidencePoint p) { return new Vector3(p.x,p.y,p.z); }
        static ZH01EvidencePoint P(Vector3 p) { return new ZH01EvidencePoint(p.x,p.y,p.z); }
        bool ClearLine(Vector3 origin, Vector3 target, Transform ignore)
        {
            var delta = target - origin;
            int count = Physics.RaycastNonAlloc(origin, delta.normalized, rayHits, delta.magnitude, ~0, QueryTriggerInteraction.Ignore);
            if (count == rayHits.Length) return false;
            for (int i = 0; i < count; i++)
            {
                var hit = rayHits[i];
                if (hit.transform.IsChildOf(transform) || ignore && hit.transform.IsChildOf(ignore)) continue;
                return false;
            }
            return true;
        }
        public void Hear(Vector3 point, float range,bool isLure=false)
        {
            if (!AcceptsCombatInput || Brain.State == ZH01GuardRules.Mode.Defeated || Vector3.Distance(transform.position, point) > range) return;
            freshNoise = true; noisePoint = P(point);lureNoise=isLure;
        }
        public void Jam(Vector3 origin, float radius)
        {
            if(!AcceptsCombatInput)return;
            if ((origin-transform.position).sqrMagnitude > radius*radius || !ClearLine(origin+Vector3.up,transform.position+Vector3.up,session.player)) return;
            if (Brain.Jam())
            {
                if(attackVfx)attackVfx.Cancel();
                if(!session.Rules.Data.successfulCounters.Contains(actorId+":jam"))session.Rules.Data.successfulCounters.Add(actorId+":jam");
            }
        }
        public bool ReceiveMelee(Vector3 attacker, float reach, float damage)
        {
            if(!AcceptsCombatInput)return false;
            if ((attacker-transform.position).sqrMagnitude > reach*reach || !ClearLine(attacker+Vector3.up,transform.position+Vector3.up,session.player)) return false;
            if (!Brain.Damage(damage)) return false;
            if(attackVfx)attackVfx.Cancel();
            if (animationDriver) animationDriver.OneShot(3,.5f);
            if(Brain.State==ZH01GuardRules.Mode.Defeated)
            {
                // An incapacitated actor must not remain an invisible movement blocker.
                foreach(var collider in GetComponentsInChildren<Collider>(true))collider.enabled=false;
                if(nav&&nav.enabled){if(nav.isOnNavMesh)nav.isStopped=true;nav.enabled=false;}
                session.hud.Notify(actorId=="E01_NPC01"?"礼门执戈卫已失去行动能力":"钟庭听役已失去行动能力");
            }
            if (!session.Rules.Data.successfulCounters.Contains(actorId+":combat")) session.Rules.Data.successfulCounters.Add(actorId+":combat");
            return true;
        }
        void Goal(Vector3 p)
        {
            if (Time.time < goalRefresh || !nav.isOnNavMesh) return;
            goalRefresh = Time.time + .25f;
            NavMeshHit hit;
            if (!NavMesh.SamplePosition(p,out hit,2,nav.areaMask)) { nav.ResetPath(); return; }
            var path = new NavMeshPath();
            if (nav.CalculatePath(hit.position,path) && path.status==NavMeshPathStatus.PathComplete) nav.SetPath(path);
            else nav.ResetPath(); // Never replace a blocked path with MoveTowards through walls.
        }
        void Update()
        {
            if (!session || !session.IsReady || !nav.enabled || !nav.isOnNavMesh) return;
            if (session.hud.Paused || !session.Rules.Alive || session.Rules.Frozen) { nav.isStopped=true; return; }
            Vector3 eye = transform.position + Vector3.up * 1.55f;
            Vector3 target = session.player.position + Vector3.up * 1.1f;
            Vector3 delta = target-eye;
            bool visible = delta.sqrMagnitude<=144 && Vector3.Angle(transform.forward,delta)<=35 && ClearLine(eye,target,session.player);
            var sense = new ZH01GuardSenses { visible=visible, visibleDistance=visible?delta.magnitude:0,
                seenPoint=visible?P(session.player.position):default(ZH01EvidencePoint), freshNoise=freshNoise, heardPoint=noisePoint,
                reachedEvidence=(transform.position-V(Brain.LastEvidence)).sqrMagnitude<.8f*.8f };
            freshNoise=false;bool wasLure=lureNoise;lureNoise=false;
            Brain.Tick(Time.deltaTime,sense);
            if(Brain.State!=ZH01GuardRules.Mode.Windup&&Brain.State!=ZH01GuardRules.Mode.Recovery)
            {
                attackCommitted=false;
                if(previous==ZH01GuardRules.Mode.Windup||previous==ZH01GuardRules.Mode.Recovery)
                    if(attackVfx)attackVfx.Cancel();
            }
            if(wasLure&&!visible&&Brain.State==ZH01GuardRules.Mode.Investigate&&!session.Rules.Data.successfulCounters.Contains(actorId+":decoy"))session.Rules.Data.successfulCounters.Add(actorId+":decoy");
            nav.isStopped=!Brain.CanMove;
            nav.updateRotation=Brain.CanMove;
            if (Brain.State==ZH01GuardRules.Mode.Patrol)
            {
                if (patrol!=null && patrol.Length>0)
                {
                    var p=patrol[patrolIndex%patrol.Length];
                    if(Time.time<resumePatrolAt)nav.isStopped=true;
                    else if(p){Goal(p.position);if((transform.position-p.position).sqrMagnitude<.64f){patrolIndex++;resumePatrolAt=Time.time+patrolPauseSeconds;}}
                }
            }
            else if (Brain.CanMove) Goal(V(Brain.LastEvidence));
            if (Brain.State==ZH01GuardRules.Mode.Windup && previous!=Brain.State)
            {
                attackCommitted=true;impactConsumed=false;
                Vector3 aim=V(Brain.LockedAttackPoint)-transform.position;aim.y=0;if(aim.sqrMagnitude>.001f)transform.rotation=Quaternion.LookRotation(aim);
                if(animationDriver)animationDriver.OneShot(4,Brain.WindupSeconds+Brain.RecoverySeconds);
                if(attackVfx)attackVfx.BeginWindup(Brain.WindupSeconds);
            }
            // Pole guard uses the authored clip's impact event. Other actors retain the timed fallback.
            if (Brain.AttackThisTick&&!attackSignals)AnimationImpact();
            if(animationDriver)animationDriver.Locomotion(nav.isStopped?0:nav.velocity.magnitude,true);
            previous=Brain.State;
            // Observation unlock uses the PLAYER's view/occlusion, not the guard seeing the player.
            var camera=session.playerCamera;var look=eye-camera.transform.position;
            if(look.sqrMagnitude<18*18 && Vector3.Angle(camera.transform.forward,look)<40 && ClearLine(camera.transform.position,eye,session.player)) observation+=Time.deltaTime;else observation=0;
            if(observation>=1 && !session.Rules.Data.observedGuards.Contains(actorId))session.Rules.Data.observedGuards.Add(actorId);
        }
    }
}
