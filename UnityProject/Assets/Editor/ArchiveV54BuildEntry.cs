public static class ArchiveV54BuildEntry {
 public static void Build() {
  ArchiveStorageValidation.Run();
  ArchiveSettlementValidation.Run();
  ArchiveSnapshotValidation.Run();
  ArchiveLoadoutValidation.Run();
  ArchiveDualSlotValidation.Run();
  ArchiveV45BuildEntry.BuildVersion("ArchiveV54");
 }
}
