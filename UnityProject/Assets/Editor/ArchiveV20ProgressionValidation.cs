using System;
using UnityEditor;
using UnityEngine;
using SoundSmuggler;

public static class ArchiveV20ProgressionValidation
{
    [MenuItem("Sound Smuggler/Validate V20 Public Systems")]
    public static void Run()
    {
        var progress = ArchiveV20Progression.NewForTest();
        Assert(progress.Level == 1 && progress.Coins == 0 && !progress.WorldComplete("ZH"), "fresh profile");
        for (int n = 1; n <= 9; n++)
        {
            string id = "ZH-" + n.ToString("00");
            var reward = progress.Complete(id, id + "-MAIN", n == 1 ? new[] { "ZH-01-RHYTHM" } : null, n == 1 ? 3 : 1);
            Assert(reward.saved && reward.firstClear && reward.newFragment, "first clear " + id);
        }
        Assert(progress.WorldComplete("ZH") && !progress.WorldComplete("QI"), "era passage");
        Assert(progress.SongFragments("ZH", 0) == 3 && progress.SongFragments("ZH", 1) == 3 && progress.SongFragments("ZH", 2) == 3, "three songs");
        int before = progress.Coins;
        var replay = progress.Complete("ZH-01", "ZH-01-MAIN", null, 2);
        Assert(replay.saved && !replay.firstClear && !replay.newFragment && progress.Coins == before + 20 && progress.BestStars("ZH-01") == 3, "replay");
        Assert(progress.Buy("recorder_head") && progress.HasEquipment("recorder_head") && !progress.Buy("recorder_head"), "unique equipment");
        Assert(progress.Buy("medkit") && progress.Medkits == 1 && progress.UseMedkit() && progress.Medkits == 0, "consumable");
        var settings = progress.CopyOptions();
        settings.masterVolume = .35f;
        Assert(progress.SetOptions(settings) && Mathf.Approximately(progress.Options.masterVolume, .35f), "options");
        Debug.Log("ARCHIVE_V20_PUBLIC_SYSTEMS_PASS: in-memory profile, 9 fragments, 3 songs, passage, replay, ratings, shop, consumable, options.");
    }

    static void Assert(bool condition, string label)
    {
        if (!condition) throw new Exception("ARCHIVE_V20_PUBLIC_SYSTEMS_FAIL " + label);
    }
}
