public static class ArchiveV53BuildEntry {
    public static void Build() {
        ArchiveStorageValidation.Run();
        ArchiveSettlementValidation.Run();
        ArchiveSnapshotValidation.Run();
        ArchiveLoadoutValidation.Run();
        ArchiveV45BuildEntry.BuildVersion("ArchiveV53");
    }
}
