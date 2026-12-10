using System;
using System.Collections.Generic;
namespace SoundSmuggler {
 [Serializable] public sealed class ArchiveRunEvidence {
  public List<string> recordings=new List<string>(),guards=new List<string>(),counters=new List<string>();
  public bool extracted;
  public int clueMask;
  public bool cabinetOpened,environmentRecorded,deviceRecorded,deviceUnlocked,trapDisabled;
  public void RecordCompleted(string id){Add(recordings,id);}
  public void GuardObserved(string id){Add(guards,id);}
  public void CounterSucceeded(string id){Add(counters,id);}
  public void RestoreFrom(ArchiveRunEvidence source){
   recordings.Clear();guards.Clear();counters.Clear();extracted=false;clueMask=0;cabinetOpened=false;environmentRecorded=false;deviceRecorded=false;deviceUnlocked=false;trapDisabled=false;
   if(source==null)return;
   clueMask=source.clueMask&15;cabinetOpened=source.cabinetOpened;environmentRecorded=source.environmentRecorded;
   deviceRecorded=source.deviceRecorded;deviceUnlocked=source.deviceUnlocked;trapDisabled=source.trapDisabled;
   if(source.recordings!=null)foreach(var id in source.recordings)RecordCompleted(id);
   if(source.guards!=null)foreach(var id in source.guards)GuardObserved(id);
   if(source.counters!=null)foreach(var id in source.counters)CounterSucceeded(id);
  }
  static void Add(List<string> target,string id){if(!string.IsNullOrEmpty(id)&&!target.Contains(id)){target.Add(id);target.Sort(StringComparer.Ordinal);}}
 }
}
