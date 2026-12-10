using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    const float SwordStrikeTime = .59f;
    const float SwordEndTime = 1.43f;
    Vector3 swordDirection, swordReferenceRight;

    static readonly Vector4[] SwordShift = {
        Key(0,0,0,0), Key(.22f,.022f,-.03f,-.05f), Key(.37f,.02f,-.045f,-.035f),
        Key(.53f,-.018f,-.07f,.10f), Key(.63f,-.015f,-.077f,.21f),
        Key(.82f,-.023f,-.070f,.17f), Key(1.10f,-.018f,-.04f,.10f), Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SwordPelvis = {
        Key(0,0,0,0), Key(.34f,11,-7,-3), Key(.49f,5,-1,-1), Key(.68f,-8,13,4),
        Key(.87f,-6,8,3), Key(1.13f,-2,1,0), Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SwordTorso = {
        Key(0,0,0,0), Key(.34f,6,-5,-2), Key(.48f,9,-8,-3), Key(.65f,-4,9,1),
        Key(.82f,-4,8,1), Key(1.05f,-3,5,1), Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SwordHand = {
        Key(0,.09f,-.20f,.32f), Key(.18f,.13f,.045f,.29f), Key(.33f,.15f,.26f,.10f),
        Key(.43f,.13f,.24f,.06f), Key(.50f,.16f,.22f,.22f), Key(.59f,.10f,-.015f,.45f),
        Key(.70f,-.02f,-.27f,.39f), Key(.81f,-.04f,-.34f,.25f),
        Key(1.02f,.065f,-.32f,.26f), Key(1.31f,.09f,-.20f,.32f)
    };
    static readonly Vector4[] SwordAngles = {
        Key(0,12,39,0), Key(.22f,13,76,-8), Key(.38f,11,105,-12), Key(.46f,10,101,-11),
        Key(.53f,8,65,-6), Key(.59f,3,11,0), Key(.68f,-4,-39,5),
        Key(.79f,-9,-54,9), Key(.95f,-6,-40,5), Key(1.16f,10,14,0), Key(SwordEndTime,12,39,0)
    };

    void PoseSword(float time)
    {
        CaptureActionStance();
        BindSwordGrip();
        time *= SwordTempo;
        if (swordCut != SwordCut.Vertical)
        {
            PoseSweepingSword(time);
            return;
        }
        var torso = Motion(time,SwordTorso);
        PoseSwordBody(Motion(time,SwordShift), Motion(time,SwordPelvis), torso, time);
        PoseSwordFeet(time,new Vector3(-.02f,0,.24f));
        PoseActionArm(true, Motion(time,SwordHand), new Vector3(.67f,-.76f,.05f), 1f);
        PoseSwordGuardHand(time);

        SetSwordDirection(Motion(time,SwordAngles));
    }

    void SetSwordDirection(Vector3 angles)
    {
        var yaw = Quaternion.AngleAxis(angles.x,Vector3.up);
        var horizontal = yaw * motionForward;
        swordReferenceRight = yaw * motionRight;
        float elevation = angles.y * Mathf.Deg2Rad;
        swordDirection = (horizontal * Mathf.Cos(elevation) + Vector3.up * Mathf.Sin(elevation)).normalized;
    }
}



