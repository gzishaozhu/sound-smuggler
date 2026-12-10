using UnityEngine;

namespace SoundSmuggler
{
    public sealed class ZH01ActorAnimator : MonoBehaviour
    {
        public Animator animator;
        public bool requireHumanoid = true;
        float actionUntil;
        int current = -1;
        int locomotion;
        public int CurrentState => current;
        bool airActive,airInterrupted,onStairs,inWater;
        static readonly int JumpHash=Animator.StringToHash("Base Layer.Jump");
        RuntimeAnimatorController checkedController;bool supportsJump;
        bool SupportsJump
        {
            get
            {
                if(!animator)return false;
                if(checkedController!=animator.runtimeAnimatorController)
                {
                    checkedController=animator.runtimeAnimatorController;
                    supportsJump=checkedController&&animator.HasState(0,JumpHash);
                    if(supportsJump)
                    {
                        bool found=false;
                        foreach(var p in animator.parameters)if(p.name=="AirPhase"&&p.type==AnimatorControllerParameterType.Float)found=true;
                        supportsJump=found;
                    }
                }
                return supportsJump;
            }
        }
        int MotionState=>airActive&&!airInterrupted&&SupportsJump?6:inWater?8:onStairs?7:locomotion;
        public bool Ready
        {
            get
            {
                if (!animator || !animator.avatar || !animator.avatar.isValid || requireHumanoid && !animator.avatar.isHuman || !animator.runtimeAnimatorController) return false;
                foreach (var p in animator.parameters) if (p.name == "State" && p.type == AnimatorControllerParameterType.Int) return true;
                return false;
            }
        }
        void Awake()
        {
            if (!animator) animator = GetComponentInChildren<Animator>(true);
            if (animator) { animator.applyRootMotion = false; animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; }
        }
        void Set(int state) { if (!animator || current == state) return; animator.SetInteger("State", state); current = state; }
        public void Locomotion(float speed, bool grounded)
        {
            locomotion=speed>3.9f?2:speed>.12f?1:0;
            if (Time.time < actionUntil) return;
            // Imported locomotion clips are in-place; the movement controller owns displacement.
            Set(MotionState);
        }
        public void SurfacePose(bool stairs,bool swimming){onStairs=stairs;inWater=swimming;}
        public void AirPose(bool active,float phase)
        {
            airActive=active;if(!active)airInterrupted=false;
            if(SupportsJump)animator.SetFloat("AirPhase",Mathf.Clamp01(phase));
        }
        public void OneShot(int state, float seconds, string restartState=null)
        {
            if (state < 0 || state == 1 || state == 2 || state == 6 || state == 7 || state == 8 || state > 14) return;
            if(airActive)airInterrupted=true;
            actionUntil = Time.time + Mathf.Max(.1f, seconds); current = -1; Set(state);
            if(animator&&!string.IsNullOrEmpty(restartState))
            {
                int hash=Animator.StringToHash("Base Layer."+restartState);
                if(animator.HasState(0,hash))animator.Play(hash,0,0);
            }
        }
        void Update() { if (actionUntil > 0 && Time.time >= actionUntil) { actionUntil = 0; Set(MotionState); } }
    }
}
