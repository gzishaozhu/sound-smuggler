using System;

/// <summary>
/// D04-D08 的无场景依赖规则：呼援、声标反制、校音者支援和玩家闪避/拳脚窗口。
/// 表现层可按这些确定性结果播放 UI、动画和音效，不改变结算。
/// </summary>
public static class ArchiveAdvancedEncounterRules
{
    public enum CallState { Idle, Calling, Interrupted, Completed, Expired }
    public enum MarkerResponse { Ignore, Investigate, Redirect, Reject }
    public enum DodgeResult { Unavailable, Started, Invulnerable, Recovery }

    public static CallState TickCall(CallState state, float age, float dt, bool interrupted, bool targetDown)
    {
        if (targetDown) return CallState.Expired;
        if (state == CallState.Idle) return CallState.Idle;
        if (interrupted) return CallState.Interrupted;
        if (state == CallState.Calling && age + dt >= 2.2f) return CallState.Completed;
        if (state == CallState.Completed && age >= 7f) return CallState.Expired;
        return state;
    }

    public static bool CanStartCall(bool hasLineOfSight, bool playerNoisy, bool guardStunned, float cooldown)
    {
        return hasLineOfSight && !playerNoisy && !guardStunned && cooldown <= 0f;
    }

    public static MarkerResponse ResolveMarker(float distance, float intensity, bool sameRoom, bool decoyUsedRecently)
    {
        if (distance > 18f || intensity < .18f) return MarkerResponse.Ignore;
        if (decoyUsedRecently && intensity < .65f) return MarkerResponse.Reject;
        if (sameRoom && intensity >= .72f) return MarkerResponse.Redirect;
        return MarkerResponse.Investigate;
    }

    public static bool CanCalibratorHeal(int health, int sampleMask, float cooldown, bool inRange)
    {
        return inRange && health > 0 && health < 100 && sampleMask != 0 && cooldown <= 0f;
    }

    public static DodgeResult Dodge(float cooldown, float stamina, float age)
    {
        if (cooldown > 0f || stamina < 20f) return DodgeResult.Unavailable;
        if (age < .18f) return DodgeResult.Started;
        if (age < .48f) return DodgeResult.Invulnerable;
        return DodgeResult.Recovery;
    }

    public static bool CanMelee(bool blocked, float cooldown, float distance, bool facing, bool wallBetween)
    {
        return !blocked && cooldown <= 0f && distance <= 2.3f && facing && !wallBetween;
    }

    public static int MeleeDamage(string weapon, bool charged)
    {
        if (weapon == "dagger") return charged ? 34 : 22;
        if (weapon == "sword") return charged ? 48 : 30;
        if (weapon == "pistol") return charged ? 55 : 38;
        return charged ? 20 : 12;
    }
}
