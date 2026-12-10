using System;

/// <summary>
/// D02-D06 的确定性遭遇规则。把“看见玩家就永远追踪”拆成感知、调查、追击、失去目标、回 patrol，
/// 供巡听者与静默猎犬共用；Unity 表现层只负责播放动画和声音，不改变这些判定。
/// </summary>
public static class ArchiveGuardEncounterRules
{
    public enum GuardKind { Listener, SilentHound, Calibrator }
    public enum GuardState { Patrol, Suspicious, Investigate, Chase, Search, Recover, Stunned }
    public struct Context
    {
        public float distance;
        public float noise;          // 0..1, 录音/奔跑/攻击带来的声源强度
        public float lineOfSight;    // 0..1, 障碍遮挡后的可见度
        public float scent;          // 0..1, 猎犬专用的残留轨迹
        public bool playerHidden;
        public bool playerInSafeZone;
        public bool hasRecentClue;
        public float stateAge;
    }

    public static GuardState Step(GuardKind kind, GuardState state, Context c, float dt)
    {
        float detect = Detection(kind, c);
        if (state == GuardState.Stunned) return c.stateAge >= 1.8f ? GuardState.Search : state;
        if (c.playerInSafeZone) return GuardState.Recover;
        if (!c.playerHidden && c.lineOfSight >= 0.9f && c.distance <= 10f) return GuardState.Chase;
        if (detect >= 0.78f) return GuardState.Chase;
        if (detect >= 0.42f) return state == GuardState.Chase ? GuardState.Search : GuardState.Investigate;
        if (state == GuardState.Investigate && c.hasRecentClue) return GuardState.Search;
        if (state == GuardState.Search) return c.stateAge >= 2.2f ? GuardState.Recover : state;
        if (state == GuardState.Recover) return c.stateAge >= 1f ? GuardState.Patrol : state;
        return state == GuardState.Chase ? GuardState.Search : GuardState.Patrol;
    }

    public static float Detection(GuardKind kind, Context c)
    {
        float value = 0f;
        switch (kind)
        {
            case GuardKind.Listener:
                value = c.noise * 0.62f + c.lineOfSight * 0.38f;
                break;
            case GuardKind.SilentHound:
                value = c.scent * 0.55f + c.noise * 0.30f + c.lineOfSight * 0.15f;
                break;
            case GuardKind.Calibrator:
                value = c.lineOfSight * 0.55f + (c.hasRecentClue ? 0.25f : 0f) + c.noise * 0.20f;
                break;
        }
        if (c.playerHidden) value *= kind == GuardKind.SilentHound ? 0.72f : 0.35f;
        if (c.distance > 18f) value *= 0.45f;
        else if (c.distance > 10f) value *= 0.72f;
        return Math.Max(0f, Math.Min(1f, value));
    }

    public static bool CanAttack(GuardKind kind, GuardState state, float distance, bool playerInSafeZone)
    {
        if (playerInSafeZone || state != GuardState.Chase) return false;
        return kind == GuardKind.SilentHound ? distance <= 2.4f : distance <= 2f;
    }

    public static int AttackDamage(GuardKind kind, bool charged)
    {
        if (kind == GuardKind.SilentHound) return charged ? 24 : 12;
        if (kind == GuardKind.Calibrator) return charged ? 18 : 8;
        return charged ? 16 : 10;
    }
}
