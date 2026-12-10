using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Transform guardPalm;

    // Preview-only additive posing aligns the sampled impact to the concept pose.
    void AlignImpactPose(float elapsed)
    {
        if(selected==Melee){PoseSword(elapsed);return;}
        if(selected==Riposte){PoseRiposte(elapsed);return;}
        if(muted)return;
        if(selected==Guard){PoseGuardContact32(elapsed);return;}
        if(selected==Vent)
        {
            var rThigh=anim.GetBoneTransform(HumanBodyBones.RightUpperLeg);
            var lThigh=anim.GetBoneTransform(HumanBodyBones.LeftUpperLeg);
            int rightSide=Vector3.Dot(rThigh.position-lThigh.position,cam.transform.right)>0?1:-1;
            float open=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.13f,.41f,elapsed));
            WidenGuardLeg(HumanBodyBones.RightUpperLeg,HumanBodyBones.RightLowerLeg,rightFoot,rightSide,open,.19f);
            WidenGuardLeg(HumanBodyBones.LeftUpperLeg,HumanBodyBones.LeftLowerLeg,leftFoot,-rightSide,open,.19f);
            return;
        }
        bool kick=selected==Kick1||selected==Kick2;
        bool arm=selected==Guard||selected==Punch1||selected==Punch2||selected==Punch3||selected==Melee;
        if(!arm&&!kick)return;
        float peak=selected==Punch3?.95f:selected==Punch2||selected==Kick1?strikePeaks[selected]:shotTime;
        float lead=Mathf.SmoothStep(0,1,Mathf.InverseLerp(peak-.18f,peak-.01f,elapsed));
        float tail=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(peak+.07f,peak+.22f,elapsed));
        if(selected==Guard)tail=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(peak+2.70f,peak+3.08f,elapsed));
        float weight=lead*tail;
        if(weight<.002f)return;
        var f=actor.transform.forward;var r=actor.transform.right;var up=Vector3.up;
        if(kick)
        {
            bool right=rightFoot.position.y>=leftFoot.position.y;
            var thigh=anim.GetBoneTransform(right?HumanBodyBones.RightUpperLeg:HumanBodyBones.LeftUpperLeg);
            var shin=anim.GetBoneTransform(right?HumanBodyBones.RightLowerLeg:HumanBodyBones.LeftLowerLeg);
            var foot=right?rightFoot:leftFoot;
            var dir=(f*.86f+r*(right?.23f:-.23f)+up*.06f).normalized;
            var tip=thigh.position+dir*(ChainLength(thigh,shin,foot)*.94f);
            SolveTwoBone(thigh,shin,foot,tip,-up,.78f*weight);
            if(selected==Kick2)
            {
                var torso=anim.GetBoneTransform(HumanBodyBones.Spine);
                torso.rotation=Quaternion.AngleAxis(-47f*weight,cam.transform.forward)*torso.rotation;
            }
            return;
        }
        bool useRight=selected==Melee||Vector3.Dot(rightHand.position-leftHand.position,f)>0;
        if(selected==Guard)
        {
            var shoulder=anim.GetBoneTransform(HumanBodyBones.RightUpperArm);
            var opposite=anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            useRight=Vector3.Dot(shoulder.position-opposite.position,cam.transform.right)>0;
        }
        var upper=anim.GetBoneTransform(useRight?HumanBodyBones.RightUpperArm:HumanBodyBones.LeftUpperArm);
        var lower=anim.GetBoneTransform(useRight?HumanBodyBones.RightLowerArm:HumanBodyBones.LeftLowerArm);
        var hand=useRight?rightHand:leftHand;
        var reach=(f*.92f+r*(useRight?.12f:-.12f)+up*.10f).normalized;
        if(selected==Guard)
            reach=(cam.transform.right*.92f+f*.35f+up*.04f).normalized;
        if(selected==Melee)
            reach=(-cam.transform.right*.92f+f*.18f+up*.15f).normalized;
        if(selected==Punch3)
            reach=(cam.transform.right*.92f+f*.29f+up*.09f).normalized;
        var goal=upper.position+reach*(ChainLength(upper,lower,hand)*(selected==Punch3?.98f:.94f));
        SolveTwoBone(upper,lower,hand,goal,-up,(selected==Melee?1f:.91f)*weight);
        if(selected==Melee)
        {
            var freeUpper=anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
            var freeLower=anim.GetBoneTransform(HumanBodyBones.LeftLowerArm);
            var target=freeUpper.position+(cam.transform.right*.71f-up*.62f).normalized*
                ChainLength(freeUpper,freeLower,leftHand)*.91f;
            SolveTwoBone(freeUpper,freeLower,leftHand,target,f,.96f*weight);
        }
        if(selected==Guard)
        {
            guardPalm=hand;
            hand.rotation=Quaternion.Slerp(hand.rotation,Quaternion.LookRotation(f,up),weight*.34f);
            var hips=anim.GetBoneTransform(HumanBodyBones.Hips);
            hips.position-=up*(.085f*weight);
            WidenGuardLeg(HumanBodyBones.LeftUpperLeg,HumanBodyBones.LeftLowerLeg,leftFoot,useRight?-1:1,weight);
            WidenGuardLeg(HumanBodyBones.RightUpperLeg,HumanBodyBones.RightLowerLeg,rightFoot,useRight?1:-1,weight);
            var freeUpper=anim.GetBoneTransform(useRight?HumanBodyBones.LeftUpperArm:HumanBodyBones.RightUpperArm);
            var freeLower=anim.GetBoneTransform(useRight?HumanBodyBones.LeftLowerArm:HumanBodyBones.RightLowerArm);
            var freeHand=useRight?leftHand:rightHand;
            var relaxed=(-cam.transform.right*.59f-up*.72f).normalized;
            SolveTwoBone(freeUpper,freeLower,freeHand,
                freeUpper.position+relaxed*(ChainLength(freeUpper,freeLower,freeHand)*.91f),f,.81f*weight);
        }
    }

    void WidenGuardLeg(HumanBodyBones thighBone,HumanBodyBones shinBone,Transform foot,int side,float weight,float width=.49f)
    {
        var thigh=anim.GetBoneTransform(thighBone);
        var shin=anim.GetBoneTransform(shinBone);
        var root=actor.transform.position;
        var stance=cam.transform.right*(side*width)+cam.transform.forward*(side*width*.265f);
        var ground=root+stance;
        ground.y=root.y+.105f;
        var originalRotation=foot.rotation;
        SolveTwoBone(thigh,shin,foot,ground,actor.transform.forward,.96f*weight);
        foot.rotation=originalRotation;
    }

    static float ChainLength(Transform upper,Transform lower,Transform end)=>
        Vector3.Distance(upper.position,lower.position)+Vector3.Distance(lower.position,end.position);

    static void SolveTwoBone(Transform upper,Transform lower,Transform end,Vector3 goal,Vector3 pole,float weight)
    {
        if(!upper||!lower||!end)return;
        var origin=upper.position;
        float a=Vector3.Distance(origin,lower.position),b=Vector3.Distance(lower.position,end.position);
        if(a<.001f||b<.001f)return;
        var delta=goal-origin;
        float d=Mathf.Clamp(delta.magnitude,Mathf.Abs(a-b)+.001f,a+b-.001f);
        var axis=delta.normalized;
        var plane=Vector3.ProjectOnPlane(pole,axis).normalized;
        if(plane.sqrMagnitude<.01f)return;
        float x=(a*a-b*b+d*d)/(2*d);
        var knee=origin+axis*x+plane*Mathf.Sqrt(Mathf.Max(0,a*a-x*x));
        var upperDelta=Quaternion.FromToRotation(lower.position-origin,knee-origin);
        upper.rotation=Quaternion.Slerp(upper.rotation,upperDelta*upper.rotation,weight);
        var lowerDelta=Quaternion.FromToRotation(end.position-lower.position,goal-lower.position);
        lower.rotation=Quaternion.Slerp(lower.rotation,lowerDelta*lower.rotation,weight);
    }
}

