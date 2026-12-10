using UnityEngine;

namespace SoundSmuggler
{
    // Visual phase only. CharacterController remains the sole owner of displacement.
    // An explicit accepted jump is required; brief grounded loss on stairs never starts a jump.
    public sealed class ZH01JumpPosePhase
    {
        public bool Active {get;private set;}
        public float Normalized {get;private set;}
        float launchSpeed,fallSeconds;bool leftGround;
        static bool Finite(float v)=>!float.IsNaN(v)&&!float.IsInfinity(v);
        public void Reset(){Active=false;Normalized=0;fallSeconds=0;leftGround=false;}
        public void Begin(float speed)
        {
            Reset();if(!Finite(speed)||speed<=0)return;
            launchSpeed=speed;Active=true;
        }
        public void Tick(float velocity,bool grounded,float seconds)
        {
            if(!Active||!Finite(velocity)||!Finite(seconds)||seconds<=0)return;
            seconds=Mathf.Min(seconds,1f/3f);
            if(!grounded)leftGround=true;
            if(grounded&&(leftGround||velocity<=0)){Active=false;Normalized=1;return;}
            float target;
            if(velocity>0)target=.5f*Mathf.Clamp01(1-velocity/launchSpeed);
            else
            {
                fallSeconds+=seconds;
                // No predicted/nominal timestamp is allowed to claim actual floor contact.
                target=Mathf.Min(.93f,.5f+.5f*fallSeconds/(launchSpeed/9.81f));
            }
            // A ceiling can abruptly stop ascent. Ease toward the falling pose rather than snap to its apex.
            Normalized=Mathf.Max(Normalized,Mathf.MoveTowards(Normalized,target,2.5f*seconds));
        }
    }
}
