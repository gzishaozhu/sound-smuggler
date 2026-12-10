using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    const float RiposteParryTime = .33f;
    const float RiposteReleaseTime = .63f;
    const float RiposteEndTime = 1.53f;
    Transform RiposteLeadHand => rightHand;
    Transform RiposteParryHand => leftHand;

    static float RiposteEase(float from,float to,float time) =>
        Mathf.SmoothStep(0,1,Mathf.InverseLerp(from,to,time));

    static readonly Vector4[] RiposteShift = {
        Key(0,0,0,0), Key(.32f,-.025f,-.044f,-.018f), Key(.47f,-.017f,-.05f,-.015f),
        Key(.63f,.021f,-.045f,.115f), Key(.75f,.025f,-.037f,.101f),
        Key(.98f,.012f,-.025f,.066f), Key(1.30f,0,-.01f,.012f), Key(RiposteEndTime,0,0,0)
    };
    static readonly Vector4[] RipostePelvis = {
        Key(0,0,0,0), Key(.33f,8,0,1), Key(.47f,12,1,0),
        Key(.63f,-14,3,-2), Key(.75f,-10,2,-1), Key(1.10f,-3,0,0), Key(RiposteEndTime,0,0,0)
    };
    static readonly Vector4[] RiposteTorso = {
        Key(0,0,0,0), Key(.33f,6,-2,1), Key(.47f,9,-2,0),
        Key(.63f,-9,5,-2), Key(.75f,-6,3,-1), Key(1.10f,0,0,0), Key(RiposteEndTime,0,0,0)
    };
    static readonly Vector4[] RiposteParry = {
        Key(0,-.04f,-.32f,.08f), Key(.19f,.13f,-.07f,.23f), Key(.30f,.15f,.03f,.30f),
        Key(.37f,-.09f,.06f,.34f), Key(.49f,-.08f,-.05f,.26f),
        Key(.65f,.01f,-.11f,.20f), Key(.95f,.01f,-.12f,.21f), Key(1.46f,-.04f,-.32f,.08f)
    };
    static readonly Vector4[] RiposteCounter = {
        Key(0,.04f,-.32f,.08f), Key(.25f,-.02f,-.14f,.22f), Key(.46f,.05f,-.18f,.14f),
        Key(.54f,.035f,-.13f,.21f), Key(RiposteReleaseTime,-.065f,-.045f,.54f),
        Key(.70f,-.055f,-.045f,.48f), Key(.87f,.015f,-.105f,.23f),
        Key(1.06f,.01f,-.14f,.22f), Key(1.46f,.04f,-.32f,.08f)
    };

    void PoseRiposte(float time)
    {
        CaptureActionStance();
        float weight = RiposteEase(0,.17f,time) * (1 - RiposteEase(1.23f,RiposteEndTime,time));
        var torso = Motion(time,RiposteTorso);
        var pelvis = Motion(time,RipostePelvis);
        PoseActionBody(Motion(time,RiposteShift), pelvis, torso, -(pelvis.x + torso.x) * .85f);
        var step = ActionStep(time,.41f,.59f,1.00f,1.36f,new Vector3(.035f,0,.18f));
        step.y *= .55f;
        PoseActionFoot(false, Vector3.zero, weight, footRotation:leftPlantRotation);
        PoseActionFoot(true, step, weight, footRotation:rightPlantRotation);
        PoseActionArm(false, Motion(time,RiposteParry), new Vector3(-.40f,-1,.07f), weight);
        PoseActionArm(true, Motion(time,RiposteCounter), new Vector3(.29f,-1,.08f), weight);
        float wristDrive = RiposteEase(.49f,.61f,time) * (1 - RiposteEase(.69f,.88f,time));
        var wrist = RiposteLeadHand;
        var fingers = anim.GetBoneTransform(HumanBodyBones.RightMiddleProximal);
        if (fingers)
        {
            var aim = ActionOffset(new Vector3(-.09f,.02f,1));
            var align = Quaternion.FromToRotation(fingers.position - wrist.position, aim);
            wrist.rotation = Quaternion.Slerp(wrist.rotation, align * wrist.rotation, .65f * wristDrive);
        }
    }
}

