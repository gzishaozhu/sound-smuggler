using UnityEditor;

public static class ArchiveV52BuildEntry {
    public static void Build() {
        ArchiveStorageValidation.Run();
        ArchiveSettlementValidation.Run();
        ArchiveSnapshotValidation.Run();
        ArchiveLoadoutValidation.Run();
        ArchiveV45BuildEntry.BuildVersion("ArchiveV52");
    }
}
