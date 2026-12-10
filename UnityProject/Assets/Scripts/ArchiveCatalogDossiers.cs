using UnityEngine;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 void CatalogGuardBehaviorCards(){
  string[] labels=GuardAbilityNames[catalogGuard];
  for(int i=0;i<3;i++){
   var card=craftRoot.Find("守卫行为"+i);if(!card)continue;
   ChoicePaper(card,"行为卡底纸",CR(1,1,166,138));
   ConceptIllustration(card,"对应角色技能图",GuardAbilityIds[catalogGuard][i],CR(12,7,144,96));
   CraftText(card,labels[i],13,93,144,32,16).alignment=TextAnchor.MiddleCenter;
   if(catalogGuard==0&&i==2)CraftText(card,"规划中",114,8,49,24,12,craftGold).alignment=TextAnchor.MiddleCenter;
  }
  var view=craftRoot.Find("查看演示");if(view){ApprovedArt(view,"大图按钮",ApprovedTexture("Profile",true),CR(0,0,195,76),CR(1116,716,263,66),false,false,24,true);CraftText(view,"查看设计图",19,18,157,40,22,craftGold);}
 }
 void CatalogCalibratorData(){
  CatalogGuardIllustration();CatalogGuardBehaviorCards();CatalogOutline(CR(175,497,137,176));
  CatalogText("校音员",CR(810,119,50,260),40,true);CatalogText("校音员",CR(610,769,131,31),24,true);
  string[] headings={"背景档案 · 中立支援","互动条件","支援能力","使用限制"};int[] ys={133,269,383,573};
  for(int i=0;i<4;i++)CatalogText(headings[i],CR(1018,ys[i],370,40),25,true);
  CatalogText("负责声学维护与现场支援的校音机器人。\n不追逐玩家，也不是战斗或击杀目标。",CR(955,180,570,63),20);
  CatalogText("取得现场采样后，靠近并按 E 请求支援。\n需要处于存活、受伤且未暂停的状态。",CR(955,310,590,53),19);
  string[] names={"恢复生命","采样前置","支援冷却"};string[] desc={"恢复25生命，不超过100生命上限。","持有现场采样，不消耗永久收藏。","使用后冷却60秒，期间不能再次使用。"};
  for(int i=0;i<3;i++){CatalogText(names[i],CR(1037,432+i*42,113,29),20,true);CatalogText(desc[i],CR(1172,433+i*42,363,29),18);}
  CatalogText("不能使用",CR(1037,620,115,31),20,true);CatalogText("满生命、倒地、无采样或距离过远。",CR(1172,620,365,31),18);
  CatalogText("中立支援",CR(1037,663,115,31),20,true);CatalogText("无需击杀守卫，不扣金币和歌曲。",CR(1172,663,365,31),18);
 }
}
}
