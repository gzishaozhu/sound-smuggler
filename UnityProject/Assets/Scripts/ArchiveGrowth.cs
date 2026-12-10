using System;
namespace SoundSmuggler {
 public sealed partial class ArchiveV20Progression {
  public bool HasSkill(string id)=>ValidSkill(id)&&(id!="parry"&&id!="echo"||data.legacySkills.Contains(id)||id=="parry"&&Level>=2||id=="echo"&&(data.chapters.Count>=3||AnySongComplete));
  public bool AnySongComplete {get{foreach(var w in ArchiveContentCatalog.Load().worlds)for(int n=0;n<3;n++)if(SongFragments(w.id,n)==3)return true;return false;}}
  public string SkillUnlockHint(string id)=>HasSkill(id)?"已解锁 · 免费装备":id=="parry"?"等级 2 解锁 · 无需购买":"完成 3 个不同章节或收齐 1 首歌曲 · 免费解锁";
  // One read model for all growth sources. Coins are optional purchasing power, never an era gate.
  public bool GrowthCondition(string kind,string id,int amount){
   switch(kind){case "level":return Level>=amount;case "coins":return Coins>=amount;
    case "chapter":return DisplayStars(id)>0;case "song":return SongFragments(id,amount)==3;
    case "era":return WorldComplete(id);default:return false;}
  }
 }
}
