using System.IO;
using UnityEditor;
using UnityEngine;

// A one-shot bridge for an already-open licensed editor. Create ArchiveV26.build-request
// in the project root to run the normal menu build without starting a second editor.
[InitializeOnLoad]
public static class ArchiveAutoBuildOnce
{
    static ArchiveAutoBuildOnce()
    {
        EditorApplication.delayCall += TryRun;
    }

    private static void TryRun()
    {
        string root = Directory.GetParent(Application.dataPath).FullName;
        string marker = Path.Combine(root, "ArchiveV26.build-request");
        if (!File.Exists(marker)) return;

        File.Delete(marker);
        try
        {
            Debug.Log("[ArchiveAutoBuildOnce] Starting ArchiveV26 build from the licensed editor.");
            ArchiveV25Build.BuildTo("ArchiveV26");
            Debug.Log("[ArchiveAutoBuildOnce] ArchiveV26 build completed.");
        }
        catch (System.Exception ex)
        {
            Debug.LogError("[ArchiveAutoBuildOnce] ArchiveV26 build failed: " + ex);
        }
    }
}
