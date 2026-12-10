using UnityEngine;
using SoundSmuggler;

public sealed partial class ZH01JueyingActions
{
    public ZH01PlayerMotor motor;
    public ZH01ActorAnimator driver;
    public ZH01ChapterSession session;
    public bool IsRanged => selected==Ranged;
    bool ready, actionActive;
    float actionEnd;

    public bool TryAttack(int slot, out float duration, out float impactSeconds, out bool damaging)
    {
        duration=impactSeconds=0;damaging=false;
        if(slot<0||slot>13||!ready||actionActive||motor.Swimming)return false;
        int action;
        if(slot<5)action=Punch1+slot;
        else if(slot<9){action=Melee;swordCut=(SwordCut)(slot-5);}
        else if(slot==9)action=Ranged;
        else action=new[]{Guard,Shoulder,Vent,Riposte}[Mathf.Clamp(slot-10,0,3)];
        duration=action==Melee?SwordPlaybackEnd+.15f:action==Guard?3.7f:
            action==Shoulder||action==Vent?3.3f:action==Riposte?RiposteEndTime+.15f:
            System.Array.Find(anim.runtimeAnimatorController.animationClips,c=>c.name==Clips[action]).length;
        actionActive=true;
        actionEnd=Time.time+duration;
        driver.OneShot(StateFor(action),duration,Names[action]);
        Play(action);
        impactSeconds=action==Melee?SwordImpactTime:action==Riposte?RiposteReleaseTime:shotTime;
        damaging=action!=Guard&&action!=Shoulder&&action!=Vent;
        return true;
    }

    public void CancelAction()
    {
        actionActive=false;
        if(ready){Play(0);ClearRuntimeFlashes();}
    }

    void ClearRuntimeFlashes()
    {
        foreach(var flash in flashes)
        {
            if(flash.go)Destroy(flash.go);
            if(flash.material)Destroy(flash.material);
            if(flash.mesh)Destroy(flash.mesh);
        }
        flashes.Clear();
    }

    void OnDestroy()
    {
        ClearRuntimeFlashes();
        if(blade)Destroy(blade.gameObject);
        if(projector)Destroy(projector.gameObject);
        if(target)Destroy(target.gameObject);
        if(targetFace)Destroy(targetFace.gameObject);
        if(comboContactLight)Destroy(comboContactLight.gameObject);
        if(comboRimLight)Destroy(comboRimLight.gameObject);
        if(coolingLight)Destroy(coolingLight.gameObject);
        foreach(var mat in new[]{metal,rose,jade,stage,glow,floor})if(mat)Destroy(mat);
    }
}
