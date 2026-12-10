using System;

/// <summary>
/// E01a–E03c 的动画选择与交互时序规则。资源没有对应片段时由表现层回退到兼容片段，
/// 但移动速度、落地和装备动作的判定保持可测试且不依赖 Animator 状态机。
/// </summary>
public static class ArchiveAnimationRules
{
    public enum Locomotion { Idle, Walk, Run, Jump }
    public enum WeaponPhase { Equip, Primary, Heavy, Reload, Holster }

    public static Locomotion LocomotionFor(float horizontalSpeed, bool grounded)
    {
        if (!grounded) return Locomotion.Jump;
        if (horizontalSpeed >= 3.2f) return Locomotion.Run;
        if (horizontalSpeed >= 0.12f) return Locomotion.Walk;
        return Locomotion.Idle;
    }

    public static string ClipName(Locomotion locomotion, bool hasRunClip)
    {
        if (locomotion == Locomotion.Run && !hasRunClip) return "Walk";
        return locomotion.ToString();
    }

    public static bool CanUseHandheld(bool firstPerson, bool recording, bool aiming)
    {
        return firstPerson && (recording || aiming);
    }

    public static bool InteractionEndsWithoutLock(float elapsed, float duration, bool interrupted)
    {
        return interrupted || elapsed >= Math.Max(0.05f, duration);
    }

    public static string WeaponClip(string weaponId, WeaponPhase phase)
    {
        string id=(weaponId??"fists").ToLowerInvariant();
        if (id=="sword"||id=="大刀") return phase==WeaponPhase.Heavy?"HeavySlash":phase==WeaponPhase.Primary?"SwordSlash":phase==WeaponPhase.Equip?"SwordEquip":"SwordHolster";
        if (id=="pistol"||id=="枪") return phase==WeaponPhase.Primary?"PistolFire":phase==WeaponPhase.Reload?"PistolReload":phase==WeaponPhase.Equip?"PistolEquip":"PistolHolster";
        if (id=="dagger"||id=="匕首") return phase==WeaponPhase.Primary?"DaggerStab":phase==WeaponPhase.Equip?"DaggerEquip":"DaggerHolster";
        return phase==WeaponPhase.Primary?"FistStrike":phase==WeaponPhase.Heavy?"FistKick":"Idle";
    }

    public static string GuardClip(ArchiveGuardEncounterRules.GuardKind kind, ArchiveGuardEncounterRules.GuardState state)
    {
        if (state==ArchiveGuardEncounterRules.GuardState.Stunned) return "Hurt";
        if (state==ArchiveGuardEncounterRules.GuardState.Chase) return kind==ArchiveGuardEncounterRules.GuardKind.SilentHound?"PounceReady":"AttackReady";
        if (state==ArchiveGuardEncounterRules.GuardState.Search||state==ArchiveGuardEncounterRules.GuardState.Investigate) return "Listen";
        return state==ArchiveGuardEncounterRules.GuardState.Patrol?"Walk":"Idle";
    }

    public static string CalibratorClip(bool supporting, bool interacting)
    {
        return supporting&&interacting?"Interact":"Idle";
    }
}
