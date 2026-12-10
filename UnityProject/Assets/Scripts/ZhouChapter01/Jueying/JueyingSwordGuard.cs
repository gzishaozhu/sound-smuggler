using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    static readonly Vector3 SwordLeadStance = new Vector3(-.045f,0,.045f);
    static readonly Vector3 SwordRearStance = new Vector3(.045f,0,-.10f);
    Quaternion swordChestRest, swordLeftWristRest;
    Vector3 swordChestForward, swordChestRight;

    void CaptureSwordCoordination()
    {
        var chest=anim.GetBoneTransform(HumanBodyBones.Chest);
        swordChestRest=chest.rotation;
        swordChestForward=motionForward;
        swordChestRight=motionRight;
        swordLeftWristRest=leftHand.localRotation;

        // Start the feet below their own hips instead of retaining the idle pose's
        // narrow foot placement when the pelvis is lowered.
        var rightHip=anim.GetBoneTransform(HumanBodyBones.RightUpperLeg).position;
        var leftHip=anim.GetBoneTransform(HumanBodyBones.LeftUpperLeg).position;
        rightPlant=new Vector3(rightHip.x,rightPlant.y,rightHip.z);
        leftPlant=new Vector3(leftHip.x,leftPlant.y,leftHip.z);
    }

    static readonly Vector4[] SwordLeftArm = {
        Key(0,-.04f,-.13f,.26f),
        Key(.25f,-.075f,-.10f,.31f),
        Key(.43f,-.12f,-.14f,.27f),
        Key(.60f,-.23f,-.21f,.08f),
        Key(.77f,-.25f,-.23f,.04f),
        Key(.98f,-.075f,-.18f,.23f),
        Key(1.25f,-.04f,-.13f,.26f),
        Key(SwordEndTime,-.04f,-.13f,.26f)
    };

    void PoseSwordBody(Vector3 shift, Vector3 pelvis, Vector3 chest, float time, bool spinning=false)
    {
        // Keep the pelvis high and let the hips lead the shoulder rotation.
        float drive=RiposteEase(.33f,.57f,time);
        float recover=RiposteEase(.78f,1.35f,time);
        shift.y=.012f*(drive-recover);
        shift.x*=.38f;
        shift.z*=.42f;
        pelvis.y*=.38f;
        chest.y*=.64f;
        chest.z*=.72f;
        PoseActionBody(shift,pelvis,chest,spinning ? -chest.x*.48f : -(pelvis.x+chest.x)*.60f);
    }

    void PoseSwordFeet(float time, Vector3 stride)
    {
        var leadStep=ActionStep(time,.23f,.46f,1.04f,1.34f,stride*.44f);
        var rearStep=ActionStep(time,.64f,.88f,1.13f,1.40f,stride*.22f);
        float pivot=Motion(time,swordCut==SwordCut.Vertical?SwordPelvis:SweepPelvis).x;
        if(swordCut==SwordCut.Backhand)pivot=-pivot*.66f;
        pivot=Mathf.Clamp(pivot,-22f,22f);
        var knee=Quaternion.AngleAxis(pivot,Vector3.up)*motionForward;
        float lift=RiposteEase(.29f,.48f,time)*(1-RiposteEase(.60f,.84f,time));
        float leadToe=6f*Mathf.Sin(Mathf.PI*RiposteEase(.23f,.46f,time));
        float rearToe=-8f*lift;
        RaiseSwordPelvis(SwordLeadStance+leadStep,SwordRearStance+rearStep);
        PoseActionFoot(false,SwordLeadStance+leadStep,1f,knee-motionRight*.07f,
            Quaternion.AngleAxis(leadToe,motionRight)*
            Quaternion.AngleAxis(pivot*.40f,Vector3.up)*leftPlantRotation);
        PoseActionFoot(true,SwordRearStance+rearStep,1f,knee+motionRight*.10f,
            Quaternion.AngleAxis(rearToe,motionRight)*
            Quaternion.AngleAxis(pivot*.65f,Vector3.up)*rightPlantRotation);
    }

    void PoseSwordSpinFeet(float time,float angle)
    {
        var hips=anim.GetBoneTransform(HumanBodyBones.Hips);
        var center=actor.transform.position;
        var yaw=Quaternion.AngleAxis(angle,Vector3.up);
        var rightBase=rightPlant+ActionOffset(SwordRearStance);
        var leftBase=leftPlant+ActionOffset(SwordLeadStance);
        var drive=RiposteEase(.36f,.73f,time);
        center+=motionForward*(.15f*drive);
        var rightTarget=center+yaw*(rightBase-actor.transform.position);
        var leftTarget=center+yaw*(leftBase-actor.transform.position);
        rightTarget.y=rightPlant.y+.045f*Mathf.Sin(Mathf.PI*RiposteEase(.42f,.72f,time));
        leftTarget.y=leftPlant.y+.035f*Mathf.Sin(Mathf.PI*RiposteEase(.32f,.54f,time));
        var rightStep=rightTarget-rightPlant;
        var leftStep=leftTarget-leftPlant;
        Vector3 Coordinates(Vector3 value)=>new Vector3(Vector3.Dot(value,motionRight),
            value.y,Vector3.Dot(value,motionForward));
        RaiseSwordPelvis(Coordinates(leftStep),Coordinates(rightStep));
        PoseActionFoot(true,Coordinates(rightStep),1f,yaw*motionForward,yaw*rightPlantRotation);
        PoseActionFoot(false,Coordinates(leftStep),1f,yaw*motionForward,yaw*leftPlantRotation);
    }

    void RaiseSwordPelvis(Vector3 leftOffset, Vector3 rightOffset)
    {
        float AvailableRise(bool right, Vector3 offset)
        {
            var upper=anim.GetBoneTransform(right?HumanBodyBones.RightUpperLeg:HumanBodyBones.LeftUpperLeg);
            var lower=anim.GetBoneTransform(right?HumanBodyBones.RightLowerLeg:HumanBodyBones.LeftLowerLeg);
            var foot=right?rightFoot:leftFoot;
            var target=(right?rightPlant:leftPlant)+ActionOffset(offset);
            float reach=ChainLength(upper,lower,foot)*.992f;
            var delta=upper.position-target;
            float level=delta.x*delta.x+delta.z*delta.z;
            return Mathf.Sqrt(Mathf.Max(0,reach*reach-level))-delta.y;
        }

        float rise=Mathf.Min(AvailableRise(false,leftOffset),AvailableRise(true,rightOffset));
        anim.GetBoneTransform(HumanBodyBones.Hips).position+=Vector3.up*Mathf.Clamp(rise,-.045f,.13f);
    }

    void PoseSwordGuardHand(float time)
    {
        var chest=anim.GetBoneTransform(HumanBodyBones.Chest);
        var bodyDelta=chest.rotation*Quaternion.Inverse(swordChestRest);
        var forward=bodyDelta*swordChestForward;
        var right=bodyDelta*swordChestRight;
        var upper=anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
        var lower=anim.GetBoneTransform(HumanBodyBones.LeftLowerArm);
        // The elbow opens behind the chest rotation and folds back during recovery.
        // Its path changes length as well as direction to avoid a locked guard pose.
        var offset=Motion(Mathf.Max(0,time-.075f),SwordLeftArm);
        float side=swordCut==SwordCut.Backhand ? -.70f : 1f;
        offset.x*=side;
        var target=upper.position+right*offset.x+Vector3.up*offset.y+forward*offset.z;
        float elbowOpen=RiposteEase(.35f,.62f,time)*(1-RiposteEase(.79f,1.10f,time));
        var pole=-right*(.48f+.29f*elbowOpen)-Vector3.up*.65f+forward*.12f;
        var collar=anim.GetBoneTransform(HumanBodyBones.LeftShoulder);
        if(collar)
        {
            var shoulderTurn=Quaternion.AngleAxis(-7f*elbowOpen,Vector3.up);
            collar.rotation=shoulderTurn*collar.rotation;
        }
        SolveTwoBone(upper,lower,leftHand,target,pole,1f);
        // Keep the wrist aligned with the forearm while the elbow follows the chest.
        leftHand.localRotation=swordLeftWristRest;
        var fingers=anim.GetBoneTransform(HumanBodyBones.LeftMiddleProximal);
        if(fingers)
        {
            var fingerAxis=fingers.position-leftHand.position;
            var forearmAxis=leftHand.position-lower.position;
            leftHand.rotation=Quaternion.FromToRotation(fingerAxis,forearmAxis)*leftHand.rotation;
        }
    }
}


