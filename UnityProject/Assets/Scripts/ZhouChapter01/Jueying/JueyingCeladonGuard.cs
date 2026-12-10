using System.Collections.Generic;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    readonly List<GameObject> crystalEffects30=new List<GameObject>();
    void ClearCrystalEffects30()
    {
        foreach(var effect in crystalEffects30)if(effect)Destroy(effect);
        crystalEffects30.Clear();
    }
    void CreateCrystalEffect30(Transform socket,Vector3 center,bool shoulder,int side)
    {
        var go=new GameObject(shoulder?"Jueying close shoulder crystal aura":"Jueying curved crystal aegis");
        var basis=Quaternion.LookRotation(-CameraNormal(center),cam.transform.up);
        go.AddComponent<JueyingCrystalVfx30>().Initialize(socket,center,basis,shoulder,side);
        crystalEffects30.Add(go);
    }
    void EmitCeladonGuard(Vector3 hand)
    {
        var socket=anim.GetBoneTransform(HumanBodyBones.Hips);
        var center=GuardCenter32();
        CreateCrystalEffect30(socket,center,false,0);
        var aura=new GameObject("Jueying protective body aura32");
        aura.AddComponent<JueyingGuardAura32>().Initialize(actor,3f);
        crystalEffects30.Add(aura);
    }

    Vector3 GuardCenter32()=>actor.transform.position+Vector3.up*1.13f+
        actor.transform.forward*.27f+actor.transform.right*.18f+cam.transform.right*.36f;

    void PoseGuardContact32(float elapsed)
    {
        float raise=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.12f,.62f,elapsed));
        float release=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(shotTime+2.65f,shotTime+3.10f,elapsed));
        float weight=raise*release;
        var upper=anim.GetBoneTransform(HumanBodyBones.RightUpperArm);
        var lower=anim.GetBoneTransform(HumanBodyBones.RightLowerArm);
        var middle=anim.GetBoneTransform(HumanBodyBones.RightMiddleProximal);
        var index=anim.GetBoneTransform(HumanBodyBones.RightIndexProximal);
        var little=anim.GetBoneTransform(HumanBodyBones.RightLittleProximal);
        var contact=GuardCenter32()-cam.transform.right*.29f+Vector3.up*.075f-CameraNormal(GuardCenter32())*.025f;
        var goal=contact-Vector3.up*.065f;
        SolveTwoBone(upper,lower,rightHand,goal,
            -Vector3.up+actor.transform.right*.35f,weight);
        if(middle&&index&&little)
        {
            var fingers=(middle.position-rightHand.position).normalized;
            var across=(index.position-little.position).normalized;
            var normal=Vector3.Cross(across,fingers).normalized;
            var facing=(contact-upper.position).normalized;
            facing=Vector3.ProjectOnPlane(facing,Vector3.up).normalized;
            var target=Quaternion.LookRotation(facing,Vector3.up)*
                Quaternion.Inverse(Quaternion.LookRotation(normal,fingers))*rightHand.rotation;
            rightHand.rotation=Quaternion.Slerp(rightHand.rotation,target,weight);
        }
        guardPalm=rightHand;
        if(capture&&weight>.98f&&!guardContactLogged32)
        {
            guardContactLogged32=true;
            Debug.Log($"JUEYING_GUARD32 rightWristGap={Vector3.Distance(rightHand.position,goal):F4} target={contact}");
        }
    }
    bool guardContactLogged32;
}

