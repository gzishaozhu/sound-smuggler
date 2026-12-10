using UnityEditor;

public static class ArchiveV26Build
{
    [MenuItem("Sound Smuggler/Validate and Build Archive V26")]
    public static void Build()
    {
        ArchiveV20ProgressionValidation.Run();
        ArchiveV25Build.BuildTo("ArchiveV26");
    }
}
