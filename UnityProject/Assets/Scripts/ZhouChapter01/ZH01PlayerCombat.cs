using UnityEngine;

namespace SoundSmuggler
{
    // PCF02 technical unarmed placeholder only, not the final weapon animation system.
    // Timing was sampled from the delivered source clip; impact still needs visual gameplay acceptance.
    public sealed class ZH01PlayerCombat : MonoBehaviour
    {
        public ZH01ChapterSession session;
        public ZH01ActorAnimator animationDriver;
        public ZH01GuardAgent[] guards;
        const float ClipSeconds=2.208333f, ImpactPhase=.283f, HitSeconds=1.291667f;
        bool busy;
        public ZH01JueyingActions jueying;
        public ZH01PlayerMotor motor;
        int nextPunch, nextKick, nextSword;
        internal int LastStartedStrike { get; private set; } = -1;
        float approvedImpactAt;
        bool approvedImpactPending;
        readonly ZH01AttackImpactWindow impact = new ZH01AttackImpactWindow(ClipSeconds, ImpactPhase);
        float until;
        public bool Busy {get{return busy;}}
        // Counts authored impact windows, including misses; never used as damage/reward evidence.
        public int ResolvedSwings {get;private set;}
        public bool Attack(int request)
        {
            if(busy||Time.time<until||!CanAct()||!animationDriver||!animationDriver.Ready)return false;
            if(jueying)
            {
                int slot = request;
                switch(request)
                {
                    case ZH01PlayerMotor.PunchCycle: slot = nextPunch; break;
                    case ZH01PlayerMotor.KickCycle: slot = 3 + nextKick; break;
                    case ZH01PlayerMotor.SwordCycle: slot = 5 + nextSword; break;
                }

                if (!jueying.TryAttack(slot,out var seconds,out var hitAt,out var damaging)) return false;

                switch(request)
                {
                    case ZH01PlayerMotor.PunchCycle: nextPunch = (nextPunch + 1) % 3; break;
                    case ZH01PlayerMotor.KickCycle: nextKick = (nextKick + 1) % 2; break;
                    case ZH01PlayerMotor.SwordCycle: nextSword = (nextSword + 1) % 4; break;
                }
                LastStartedStrike = slot;
                busy=true;until=Time.time+seconds;approvedImpactAt=Time.time+hitAt;
                approvedImpactPending=damaging;return true;
            }
            busy=true;impact.Begin(Time.time);until=Time.time+ClipSeconds;
            animationDriver.OneShot(4,ClipSeconds,"AttackPlaceholder");
            return true;
        }
        bool CanAct(){return session&&session.IsReady&&session.Rules.Alive&&!session.Rules.Frozen&&!session.hud.Paused;}
        public void Hurt()
        {
            // Cancel the pending impact BEFORE changing animation. No late damage after interruption.
            busy=false;impact.Cancel();approvedImpactPending=false;if(jueying)jueying.CancelAction();
            if(animationDriver)animationDriver.OneShot(3,HitSeconds,"Hit");
            until=Time.time+HitSeconds;
        }
        void Update()
        {
            if(!busy)return;
            if(!session||!session.Rules.Alive||session.Rules.Frozen){busy=false;impact.Cancel();return;}
            if(session.hud.Paused)return;
            if(jueying)
            {
                if(approvedImpactPending&&Time.time>=approvedImpactAt)
                {
                    approvedImpactPending=false;ResolvedSwings++;
                    foreach(var guard in guards)
                    {
                        if(!guard)continue;
                        var delta=guard.transform.position-transform.position;
                        float angle=jueying.IsRanged?8f:55f;
                        float reach=jueying.IsRanged?12f:session.Stats.reach;
                        if(Vector3.Angle(transform.forward,delta)<angle&&guard.ReceiveMelee(transform.position,reach,session.Stats.damage))break;
                    }
                }
                if(Time.time>=until){busy=false;approvedImpactPending=false;}
                return;
            }
            var animator=animationDriver.animator;var info=animator.GetCurrentAnimatorStateInfo(0);
            if(impact.TryConsume(Time.time,info.normalizedTime,info.IsName("AttackPlaceholder")))
            {
                ResolvedSwings++;
                // Test the current geometry at impact, never the target's position when the key was pressed.
                foreach(var guard in guards)
                {
                    if(!guard)continue;var delta=guard.transform.position-transform.position;
                    if(Vector3.Angle(transform.forward,delta)<55&&guard.ReceiveMelee(transform.position,session.Stats.reach,session.Stats.damage))break;
                }
            }
            if(Time.time>=until){busy=false;impact.Cancel();}
        }
    }
}
