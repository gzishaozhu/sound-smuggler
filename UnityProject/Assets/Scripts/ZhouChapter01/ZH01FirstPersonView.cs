using UnityEngine;

namespace SoundSmuggler
{
    public sealed class ZH01FirstPersonView : MonoBehaviour
    {
        public ZH01ChapterSession session;
        Animator animator;
        float raiseUntil;
        int current = -1;
        void Awake(){animator=GetComponentInChildren<Animator>(true);if(animator){animator.applyRootMotion=false;animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;}}
        void OnEnable(){raiseUntil=Time.time+1.2f;current=-1;}
        void Update()
        {
            if(!animator||!session||!session.IsReady||session.hud.Paused)return;
            int state=Time.time<raiseUntil?1:session.Rules.ActiveRecording!=ZH01ChapterRules.Recording.None?2:0;
            if(current!=state){animator.SetInteger("State",state);current=state;}
        }
    }
}
