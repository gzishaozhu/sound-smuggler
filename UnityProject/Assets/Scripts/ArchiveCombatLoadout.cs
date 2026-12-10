using System;
namespace SoundSmuggler {
 // Owned by one run. Nothing here writes to the profile.
 public sealed class ArchiveCombatLoadout {
  readonly string melee,ranged,one,two;
  bool usingRanged;
  public string Weapon=>usingRanged?ranged:melee;
  public string Skill(int slot)=>slot==0?one:slot==1?two:null;
  public ArchiveCombatLoadout(ArchiveLoadoutSnapshot source) {
   if(source==null||!source.Valid())throw new ArgumentException("Invalid combat loadout");
   melee=source.melee;ranged=source.ranged;one=source.activeOne;two=source.activeTwo;
  }
  public bool TrySwitch(bool blocked,float recovery) {
   if(blocked||recovery>0||string.IsNullOrEmpty(ranged))return false;
   usingRanged=!usingRanged;return true;
  }
 }
}
