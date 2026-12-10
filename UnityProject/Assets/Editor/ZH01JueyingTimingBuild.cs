using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;

public static class ZH01JueyingTimingBuild
{
    public static void Build()
    {
        const string target = "D:/SoundSmuggler_Validation/Builds/ZH01_JueyingTiming";
        Directory.CreateDirectory(target);
        bool previousFrameTiming = PlayerSettings.enableFrameTimingStats;
        try
        {
            PlayerSettings.enableFrameTimingStats = true;
            var result = BuildPipeline.BuildPlayer(
                new[] { "Assets/Scenes/ArchiveMenu.unity", "Assets/Scenes/ZhouChapter01.unity" },
                target + "/ZH01_JueyingTiming.exe", BuildTarget.StandaloneWindows64, BuildOptions.None);
            if (result.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException("Jueying timing build failed: " + result.summary.result);
        }
        finally
        {
            PlayerSettings.enableFrameTimingStats = previousFrameTiming;
        }
        UnityEngine.Debug.Log("ZH01_JUEYING_TIMING_BUILD_OK");
    }
}
