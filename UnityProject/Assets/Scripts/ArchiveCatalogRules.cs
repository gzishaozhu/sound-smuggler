namespace SoundSmuggler {
 public static class ArchiveCatalogRules {
  // Knowledge is evidence, not a reward for killing. A pulse counter can unlock the final tier.
  public static int GuardKnowledge(ArchiveV20Progression ledger,string id){
   if(id!="modern-listener"&&id!="modern-hound")return 0;
   string counter=id=="modern-listener"?"listener-pulse":"hound-pulse";
   if(ledger.HasCounterEvidence(counter))return 2;
   return ledger.HasObservedGuard(id)?1:0;
  }
 }
}
