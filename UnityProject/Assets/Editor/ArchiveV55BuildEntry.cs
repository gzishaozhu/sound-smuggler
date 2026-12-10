public static class ArchiveV55BuildEntry {
 public static void Build() {
  ArchiveStorageValidation.Run();ArchiveSettlementValidation.Run();
  ArchiveSnapshotValidation.Run();ArchiveLoadoutValidation.Run();ArchiveDualSlotValidation.Run();
  ArchiveV45BuildEntry.BuildVersion("ArchiveV55");
 }
}
