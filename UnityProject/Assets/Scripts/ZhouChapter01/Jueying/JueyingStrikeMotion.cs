using System.Collections;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Vector3 previousStrikePosition;
    bool sampledStrikePosition;
    Transform strikeSocket;
    Vector3 strikeTravel;
    bool riposteDartFired;
    int motionFrame;
    int ShowcaseFrameCount=>selected==Guard?132:selected==Shoulder||selected==Vent?99:90;

    void ResetStrikeMotion()
    {
        ClearCrystalEffects30();


        guardContactLogged32=false;
        ResetSwordSilk();
        strikeSocket=null;
        strikeTravel=Vector3.zero;
        riposteDartFired=false;
        precisionParryEmitted=false;
        actionStanceReady=false;
        sampledSwordTip=false;
        hasBladeCenterTip=false;
        minimumEdgeAlignment=1f;
        edgeSamples=0;
        motionFrame=0;
        strikeBeatCursor=0;
        sampledStrikePosition=false;
    }

    void UpdateStrikeMotion(float elapsed)
    {
        if(muted||selected<Punch1||selected>Riposte)return;
        if(selected==Riposte)
        {
            UpdateRiposteAction(elapsed);
            return;
        }
        if(selected==Guard)return;
        if(selected==Kick1||selected==Punch2)return;
        bool kick=selected==Kick1||selected==Kick2;
        float peak=selected==Punch3&&elapsed>shotTime+.20f?.95f:shotTime;
        float phase=elapsed-peak;
        if(phase<-.17f||phase>.045f)
        {
            sampledStrikePosition=false;
            strikeSocket=null;
            return;
        }
        var socket=kick?(rightFoot.position.y>=leftFoot.position.y?rightFoot:leftFoot):
            (LeadingHand()==rightHand.position?rightHand:leftHand);
        var position=kick?BootContact(socket):socket.position;
        float distance=(position-previousStrikePosition).magnitude;
        if(sampledStrikePosition&&socket==strikeSocket&&distance>.009f&&distance<.30f)
        {
            strikeTravel=Vector3.Lerp(strikeTravel,(position-previousStrikePosition).normalized,.42f);
            float gain=Mathf.SmoothStep(0,1,Mathf.InverseLerp(-.17f,-.035f,phase));
            var points=new[]{previousStrikePosition,position};
            bool sweep=selected==Punch2||selected==Kick2;
            Line(points,new Color(1.3f,.24f,.19f,.65f*gain),sweep?.079f:.045f,sweep?.15f:.095f,Vector3.zero);
            Line(points,new Color(1.55f,.91f,.52f,.85f*gain),.017f,.09f,Vector3.zero);
        }
        strikeSocket=socket;
        previousStrikePosition=position;
        sampledStrikePosition=true;
    }

    Vector3 BootContact(Transform foot)
    {
        var toe=anim.GetBoneTransform(foot==rightFoot?HumanBodyBones.RightToes:HumanBodyBones.LeftToes);
        return toe?toe.position:foot.position+cam.transform.right*.095f;
    }

}
