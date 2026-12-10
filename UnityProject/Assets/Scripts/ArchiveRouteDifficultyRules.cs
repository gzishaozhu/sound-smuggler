using System;

/// <summary>
/// D14-D18：路由织网、三种通关风格、事件记录和动态难度。所有结果是可复现的，主线永远保留至少一条可达路。
/// </summary>
public static class ArchiveRouteDifficultyRules
{
    public enum PlayStyle { Stealth, Combat, Hybrid }
    public enum RouteState { Open, SoftBlocked, Rerouted, PermanentlyClosed }
    public struct RouteOutcome { public RouteState left; public RouteState right; public bool mainlineReachable; }

    public static RouteOutcome Reroute(int pressure, bool hasAlternate, bool objectiveActive)
    {
        if (!objectiveActive) return new RouteOutcome{left=RouteState.Open,right=RouteState.Open,mainlineReachable=true};
        if (pressure < 2) return new RouteOutcome{left=RouteState.Open,right=hasAlternate?RouteState.SoftBlocked:RouteState.Open,mainlineReachable=true};
        return new RouteOutcome{left=hasAlternate?RouteState.SoftBlocked:RouteState.Open,right=RouteState.Rerouted,mainlineReachable=true};
    }

    public static PlayStyle Classify(int takedowns, int detections, int optionalCount, int clues)
    {
        if (takedowns >= 2 && detections <= 1) return PlayStyle.Hybrid;
        if (takedowns >= 1) return detections >= 3 ? PlayStyle.Combat : PlayStyle.Hybrid;
        return detections <= 1 && optionalCount + clues >= 3 ? PlayStyle.Stealth : PlayStyle.Hybrid;
    }

    public static int Stars(PlayStyle style, int clues, int optionalCount, bool extracted, bool tookDamage)
    {
        if (!extracted) return 0;
        int score=1;
        if (clues>=4) score++;
        if (optionalCount>=2 && (style!=PlayStyle.Combat || !tookDamage)) score++;
        return Math.Min(3,score);
    }

    public static float DifficultyMultiplier(int chapterIndex, int deaths, int bestStars)
    {
        float value=1f+Math.Max(0,chapterIndex-1)*.08f+Math.Min(3,Math.Max(0,deaths))*.04f-Math.Min(2,Math.Max(0,bestStars-1))*.03f;
        return Math.Max(1f,Math.Min(1.35f,value));
    }

    public static bool RecordEvent(string id, string[] known)
    {
        if (String.IsNullOrEmpty(id)||known==null) return false;
        for(int i=0;i<known.Length;i++) if(known[i]==id) return false;
        return true;
    }
}
