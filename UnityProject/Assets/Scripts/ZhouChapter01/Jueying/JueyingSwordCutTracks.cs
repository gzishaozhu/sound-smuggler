using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    static readonly Vector4[] SweepShift = {
        Key(0,0,0,0),Key(.24f,.035f,-.045f,-.055f),Key(.43f,.025f,-.082f,.015f),
        Key(.61f,-.035f,-.075f,.21f),Key(.81f,-.027f,-.055f,.16f),
        Key(1.09f,-.016f,-.03f,.10f),Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SweepPelvis = {
        Key(0,0,0,0),Key(.30f,27,-5,-3),Key(.43f,17,0,-2),Key(.60f,-19,6,4),
        Key(.77f,-34,7,6),Key(1.01f,-19,4,3),Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SweepTorso = {
        Key(0,0,0,0),Key(.32f,24,-4,-4),Key(.45f,18,0,-2),Key(.64f,-20,8,5),
        Key(.80f,-23,5,5),Key(1.07f,-9,1,2),Key(SwordEndTime,0,0,0)
    };
    static readonly Vector4[] SweepHand = {
        Key(0,.09f,-.20f,.32f),Key(.26f,.31f,-.02f,.17f),Key(.43f,.32f,-.015f,.19f),
        Key(.54f,.24f,.03f,.43f),Key(.63f,-.09f,.01f,.48f),Key(.74f,-.30f,-.09f,.35f),
        Key(.87f,-.27f,-.16f,.30f),Key(1.15f,.08f,-.29f,.24f),Key(1.32f,.09f,-.20f,.32f)
    };
    static readonly Vector4[] SweepAngles = {
        Key(0,12,39,0),Key(.29f,99,13,-15),Key(.43f,111,9,-8),
        Key(.54f,39,5,0),Key(.64f,-51,3,5),Key(.79f,-99,-8,10),
        Key(.95f,-79,-9,8),Key(1.18f,-10,20,0),Key(SwordEndTime,12,39,0)
    };
    static readonly Vector4[] BackhandHand = {
        Key(0,.09f,-.20f,.32f),Key(.28f,-.29f,.00f,.36f),Key(.43f,-.26f,.01f,.37f),
        Key(.54f,-.13f,.015f,.50f),Key(.64f,.30f,-.055f,.39f),Key(.76f,.34f,-.13f,.22f),
        Key(.89f,.34f,-.20f,.18f),Key(1.18f,.12f,-.32f,.22f),Key(1.32f,.09f,-.20f,.32f)
    };
    static readonly Vector4[] BackhandAngles = {
        Key(0,12,39,0),Key(.27f,-75,16,10),Key(.44f,-104,13,10),
        Key(.54f,-38,5,0),Key(.64f,50,-5,-6),Key(.76f,109,-13,-10),
        Key(.91f,91,-14,-8),Key(1.20f,34,19,0),Key(SwordEndTime,12,39,0)
    };
    static readonly Vector4[] SpinTurn = {
        Key(0,0,0,0),Key(.29f,-26,-3,1),Key(.42f,-17,1,3),Key(.53f,70,6,6),
        Key(.65f,212,9,6),Key(.78f,328,11,3),Key(.94f,368,6,2),
        Key(1.11f,362,1,0),Key(SwordEndTime,360,0,0)
    };
    static readonly Vector4[] SpinAngles = {
        Key(0,12,39,0),Key(.30f,18,25,5),Key(.42f,35,20,0),Key(.52f,130,15,0),
        Key(.63f,258,11,0),Key(.71f,346,9,0),Key(.79f,401,0,5),
        Key(.94f,425,-8,6),Key(1.14f,399,17,0),Key(SwordEndTime,372,39,0)
    };
    static readonly Vector4[] SpinHand = {
        Key(0,.09f,-.20f,.32f),Key(.32f,.20f,-.07f,.24f),Key(.46f,.32f,.01f,.21f),
        Key(.65f,.38f,.02f,.27f),Key(.75f,.37f,-.02f,.36f),
        Key(.87f,.26f,-.16f,.30f),Key(1.11f,.12f,-.29f,.20f),Key(1.32f,.09f,-.20f,.32f)
    };
    void PoseSweepingSword(float time)
    {
        if (swordCut == SwordCut.Spin)
        {
            var turn = Motion(time,SpinTurn);
            var torso = new Vector3(12f * Mathf.Sin(turn.x * Mathf.Deg2Rad),4f * RiposteEase(.28f,.52f,time),-2f * RiposteEase(.28f,.52f,time));
            PoseSwordBody(Motion(time,SweepShift),turn,torso,time,true);
            var yaw = Quaternion.AngleAxis(turn.x,Vector3.up);
            PoseSwordSpinFeet(time,turn.x);
            PoseActionArm(true,yaw*Motion(time,SpinHand),yaw*new Vector3(.78f,-.68f,.18f),1f);
            PoseSwordGuardHand(time);
            SetSwordDirection(Motion(time,SpinAngles));
            return;
        }

        bool backhand = swordCut == SwordCut.Backhand;
        float side = backhand ? -1 : 1;
        var shift = Motion(time,SweepShift);
        var pelvis = Motion(time,SweepPelvis);
        var chest = Motion(time,SweepTorso);
        shift.x *= side;
        pelvis.x *= side*.82f;
        pelvis.z *= side;
        chest.x *= side*.72f;
        chest.z *= side*.60f;
        PoseSwordBody(shift,pelvis,chest,time);
        PoseSwordFeet(time,new Vector3(-.02f,0,.22f));
        PoseActionArm(true,Motion(time,backhand?BackhandHand:SweepHand),new Vector3(.68f,-.80f,.10f),1f);
        PoseSwordGuardHand(time);
        SetSwordDirection(Motion(time,backhand?BackhandAngles:SweepAngles));
    }
}






