using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 Font catalogTypeface;
 void CatalogCleanPanels(string page){
  var original=craftAtlas;var clean=Resources.Load<Texture2D>("ArchiveUI/V44_"+(page=="skills"?"Skills":page=="armory"?"Armory":"Bestiary")+"Clean");
  if(!clean)return;craftAtlas=clean;
  if(page=="skills"){CraftArt(craftRoot,"连续技能详情纸",CR(1017,146,581,580),CR(1017,146,581,580));CraftArt(craftRoot,"连续技能槽纸",CR(337,754,734,137),CR(337,754,734,137));}
  else if(page=="armory"){CraftArt(craftRoot,"连续武器详情纸",CR(1196,168,439,566),CR(1196,168,439,566));CraftArt(craftRoot,"空装备槽",CR(472,761,446,126),CR(472,761,446,126));}
  else{
   CraftArt(craftRoot,"连续守卫档案纸",CR(925,111,654,592),CR(925,111,654,592));
   CraftArt(craftRoot,"守卫名签",CR(802,84,62,299),CR(802,84,62,299));
   CraftArt(craftRoot,"守卫铭牌",CR(594,764,144,33),CR(594,764,144,33));
  }
  craftAtlas=original;
 }
 Text CatalogText(string text,Rect box,int size=21,bool bold=false,Color? color=null){
  if(!catalogTypeface)catalogTypeface=Font.CreateDynamicFontFromOSFont(new[]{"KaiTi","STKaiti","SimSun"},28);
  var t=CraftText(craftRoot,text,box.x,box.y,box.width,box.height,size,color??craftInk);t.font=catalogTypeface;t.fontStyle=bold?FontStyle.Bold:FontStyle.Normal;return t;
 }
 ArchiveModelPreview CatalogPreview(string path,Rect box,bool weapon,string clip="Idle",Transform parent=null){
  var rt=Rect("可旋转模型预览",parent?parent:craftRoot,box.x,box.y,box.width,box.height);
  var preview=rt.gameObject.AddComponent<ArchiveModelPreview>();preview.Initialize(path,weapon,clip);return preview;
 }
 void CatalogTraining(string path,bool weapon,string clip){
  if(craftModal)Destroy(craftModal.gameObject);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.80f));shade.name="演示遮罩";craftModal=shade.transform;
  CraftPaper(craftModal,"演示底纸",CR(310,92,1052,755));
  CraftText(craftModal,"模型动作预览 · 可拖动旋转",350,118,900,48,29);
  var preview=CatalogPreview(path,CR(357,180,670,545),weapon,clip,craftModal);
  CraftText(craftModal,weapon?"武器动态展示\n\n拖动：旋转\n播放：循环挥动\n暂停：停在当前姿态\n\n此处不消耗资源，\n不改变关卡进度。":"角色骨骼动作\n\n拖动：旋转\n播放：循环动作\n暂停：检查姿态\n\n当前模型与关卡\n共用同一份资源。",1060,206,255,455,22);
  CraftControl(craftModal,"演示播放暂停","播放 / 暂停",CR(360,755,205,48),preview.Toggle);
  CraftControl(craftModal,"演示重新开始","重新开始",CR(598,755,205,48),preview.Restart);
  CraftControl(craftModal,"关闭详情","关闭",CR(1080,755,215,48),()=>{Destroy(craftModal.gameObject);craftModal=null;});
 }
 void CatalogGuardData(){
  if(catalogEra!=8){
   var empty=Panel(craftRoot,165,95,1460,730,new Color(.075f,.065f,.045f,.98f));empty.raycastTarget=true;
   CatalogText(catalogEras[catalogEra]+" · 守卫档案尚未开放",CR(340,250,1080,90),38,true,craftGold);
   CatalogText("此时代尚无已接入的守卫。\n不会以现代守卫冒充本时代内容。\n左侧选择「现代」可查阅目前的真实条目。",CR(340,360,1080,180),27,false,craftGold);
   foreach(string id in new[]{"巡听者卡","猎犬卡","未知守卫卡","查看演示","守卫行为0","守卫行为1","守卫行为2"}){var t=craftRoot.Find(id);if(t)t.GetComponent<Button>().interactable=false;}
   return;
  }
  if(catalogGuard==2){CatalogCalibratorData();return;}
  string name=catalogGuard==0?"巡听者":"静默猎犬";
  CatalogText(name,CR(810,119,50,260),40,true);CatalogText(name,CR(610,769,131,31),24,true);
  CatalogGuardIllustration();
  CatalogGuardBehaviorCards();
  CatalogOutline(catalogGuard==0?CR(175,105,137,158):CR(175,274,137,217));
  string guardId=catalogGuard==0?"modern-listener":"modern-hound";
  int knowledge=ArchiveCatalogRules.GuardKnowledge(Ledger,guardId);
  string[] headings={knowledge==2?"背景档案 · 反制已验证":knowledge==1?"背景档案 · 已实地观察":"背景档案 · 资料预览","感知方式","已知技能","反制方法"};int[] ys={133,269,383,573};
  for(int i=0;i<4;i++)CatalogText(headings[i],CR(1018,ys[i],275,40),25,true);
  CatalogText(catalogEra==8?(catalogGuard==0?"巡听者是现代档案监管单位，以视觉与声音线索巡查。\n失去目标后只搜索最后已知位置。":"四足声学追踪器，负责近距离追踪与扑击。\n依据可见目标与移动噪声行动。"):catalogEras[catalogEra]+"代守卫尚未开放，以下为现代档案。",CR(955,180,570,63),20);
  CatalogText(catalogGuard==0?"以视线和最后已知声源判断位置。\n墙体阻隔视线；诱饵无法替代眼前可见的玩家。":"移动噪声会暴露位置。\n轻装熟练、静步与隔振靴可以降低移动噪声。",CR(955,310,590,53),19);
  string[] names=catalogGuard==0?new[]{"视觉巡查","声压攻击","呼援扫描"}:new[]{"声学追踪","蓄力扑击","声源调查"};
  string[] desc=catalogGuard==0?new[]{"周期巡逻；依视线与声音调查。","近身蓄力后攻击，可退开或格挡。","尚未接入协同呼援。"}:new[]{"依据视线与近处移动噪声追踪。","近身蓄力扑击，可被脉冲中断。","转向可听到的诱饵和分身位置。"};
  for(int i=0;i<3;i++){CatalogText(names[i],CR(1037,432+i*42,113,29),20,true);CatalogText(knowledge>0?desc[i]:"实地观察并撤离后记录行为资料。",CR(1172,433+i*42,363,29),18);}
  CatalogText("断开视线",CR(1037,620,115,31),20,true);CatalogText("利用掩体脱离，勿在眼前使用诱饵。",CR(1172,620,365,31),18);
  CatalogText("打断攻击",CR(1037,663,115,31),20,true);CatalogText(knowledge==2?"脉冲反制已验证；不要求击杀。":"用脉冲成功反制并撤离，补充记录。",CR(1172,663,365,31),18);
 }
 void CatalogWeaponData(){
  string id=ArchiveLoadout.Ids[catalogWeapon];bool owned=Ledger.HasWeapon(id);bool equipped=Ledger.MeleeWeapon==id||Ledger.RangedWeapon==id;
  ArchiveResolvedStats stats;string error;bool valid=ArchiveLoadoutResolver.TryBuildLedger(Ledger,out stats,out error);
  CatalogWeaponIllustration();
  var designButton=craftRoot.Find("武器训练");if(designButton){ApprovedArt(designButton,"大图按钮底纸",ApprovedTexture("Profile",true),CR(0,0,213,80),CR(1116,716,263,66),false,false,24,true);CraftText(designButton,"查看设计图",22,19,175,42,24,craftGold);}
  CatalogOutline(CR(12,180+catalogWeapon*116,145,105));
  CatalogText(ArchiveLoadout.Name(id),CR(1220,178,400,64),42,true);
  CatalogText(catalogWeapon==2?"一刀开阵，万响俱寂。":"以声护身，循迹寻音。",CR(1230,247,363,35),21);
  string[] labels={"攻击方式","噪声","伤害 / 距离","收招","获取来源"};
  string[] values={catalogWeapon==2?"重劈":catalogWeapon==3?"声束直射":"近身单击",catalogWeapon==1?"中":"高",ArchiveLoadout.Damage(id)+" / "+ArchiveLoadout.Reach(id)+"米",ArchiveLoadout.Cooldown(id)+" 秒",owned?"已解锁":"首次通关奖励"};
  for(int i=0;i<5;i++){CatalogText(labels[i],CR(1271,293+i*42,173,32),21,true);CatalogText(values[i],CR(1450,293+i*42,165,32),21);}
  CraftPaper(craftRoot,"清空旧动作演示区",CR(1210,514,420,143));
  CatalogText("属性比较",CR(1220,522,282,32),23,true);
  CraftControl(craftRoot,"武器数值比较","与当前槽位比较",CR(1230,570,375,44),()=>{
   string current=id=="projector"?Ledger.RangedWeapon:Ledger.MeleeWeapon;
   if(string.IsNullOrEmpty(current)){CraftDetails("远程槽为空","当前没有远程武器。\n候选："+ArchiveLoadout.Name(id)+"\n伤害 "+ArchiveLoadout.Damage(id)+" · 距离 "+ArchiveLoadout.Reach(id)+" 米");return;}
   CraftDetails("同槽位对比",ArchiveLoadout.Name(current)+" → "+ArchiveLoadout.Name(id)+"\n伤害："+ArchiveLoadout.Damage(current)+" → "+ArchiveLoadout.Damage(id)+"\n距离："+ArchiveLoadout.Reach(current)+" → "+ArchiveLoadout.Reach(id)+" 米\n前摇："+ArchiveLoadout.Windup(current)+" → "+ArchiveLoadout.Windup(id)+" 秒\n收招："+ArchiveLoadout.Cooldown(current)+" → "+ArchiveLoadout.Cooldown(id)+" 秒\n\n此页只比较，不扣金币、不更换装备。\n武器升级尚未开放，不提供虚假升级按钮。");
  });
  CatalogText(!valid?"配装异常，请重新配置":equipped?"当前已装备":owned?"点击装备 · 关卡内不可换装":"完成任意一章可解锁",CR(1230,684,379,33),22);
   CatalogText("近战槽",CR(515,760,170,32),22,true,craftGold);CatalogText("远程槽",CR(765,760,160,32),22,true,craftGold);
  string melee=ArchiveLoadout.Name(Ledger.MeleeWeapon);
   CatalogText(melee,CR(505,815,170,50),24,false,craftGold);CatalogText(Ledger.RangedWeapon=="projector"?"声束发射器":"未装备",CR(740,815,166,50),23,false,craftGold);
  craftRoot.Find("武器装备").GetComponent<Button>().interactable=owned&&Ledger.Healthy;
 }
 string CatalogSkillInfo(){
  return new[]{
   "隐身持续 5 秒；采样或攻击解除。\n冷却 20 秒，不提供无敌。",
   "持续 6 秒，降低速度与被发现距离。\n冷却 16 秒，适合穿越巡逻区。",
   "向前投放声源，最多 6 米，遇墙停下。\n需要采样；冷却 8 秒，不消耗收藏。",
   "打断蓄力，令巡听者失衡 4 秒。\n需要采样；线圈装备可缩短冷却。",
   "开启 1 秒格挡，抵消一次伤害。\n成功后近处巡听者失衡 2 秒。",
   "在前方投放持续 5 秒的发声分身。\n需要采样；可见玩家仍优先被追踪。"}[catalogSkill];
 }
 void CatalogSkillData(){
  CatalogText(catalogSkillNames[catalogSkill],CR(1047,159,474,47),36,true);
  CatalogText(new[]{"匿身静默，绕过耳目。","敛声行走，穿过巡逻。","借回声转移守卫注意。","以杂音破序，使机械之心短暂失衡。","以共振护身，把握反击时机。","留下回响，从另一条路脱离。"}[catalogSkill],CR(1049,204,507,29),20);
  ConceptIllustration(craftRoot,"技能批准设计图",new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo"}[catalogSkill],CR(1055,240,506,186));
  var designButton=craftRoot.Find("技能训练");if(designButton){ApprovedArt(designButton,"技能设计图按钮",ApprovedTexture("Profile",true),CR(0,0,259,65),CR(1116,716,263,66),false,false,24,true);CraftText(designButton,"查看设计图",28,15,203,35,24,craftGold);}
  CatalogOutline(catalogNodes[catalogSkill]);
  CatalogText(CatalogSkillInfo(),CR(1055,482,513,56),21);
  string[] ranges={"自身","自身","前方6米","半径7米","自身","前方5米"},cds={"20秒","16秒","8秒","10秒","12秒","18秒"};
  ArchiveResolvedStats previewStats;string previewError;
  if(ArchiveLoadoutResolver.TryBuildLedger(Ledger,out previewStats,out previewError))cds[3]=previewStats.pulseCooldown.ToString("0.#")+"秒";
  CatalogText("范围",CR(1122,585,91,27),20,true);CatalogText(ranges[catalogSkill],CR(1122,611,96,26),20);
  CatalogText("遮挡",CR(1298,585,110,27),20,true);CatalogText(catalogSkill==0||catalogSkill==1||catalogSkill==4?"自身生效":"不能穿墙",CR(1298,611,123,26),19);
  CatalogText("冷却",CR(1497,585,94,27),20,true);CatalogText(cds[catalogSkill],CR(1497,611,91,26),20);
  ArchiveResolvedStats stats;string error;bool valid=ArchiveLoadoutResolver.TryBuildLedger(Ledger,out stats,out error);
  CatalogText(valid?Ledger.SkillUnlockHint(catalogSkillIds[catalogSkill]):"配装冲突 · 重新选择技能",CR(1230,670,333,52),19);
  craftRoot.Find("装备技能").GetComponent<Button>().interactable=Ledger.Healthy&&Ledger.HasSkill(catalogSkillIds[catalogSkill]);
  for(int i=0;i<2;i++){
   string id=Ledger.ActiveSkill(i);int index=System.Array.IndexOf(catalogSkillIds,id);var r=catalogNodes[index];
   CraftArt(craftRoot,"主动技能图标"+i,CR(385+i*180,791,77,65),CR(r.x+9,r.y+9,r.width-18,99));
   CatalogText((i==0?"主动一 · ":"主动二 · ")+ArchiveBindings.Label(i==0?"active1":"active2"),CR(373+i*181,761,168,28),20,true);
   CatalogText(ArchiveV20Progression.SkillName(id),CR(385+i*181,865,166,29),21);
  }
  for(int i=0;i<2;i++){
   bool enabled=Ledger.HasPassive(i==0?"light":"steady");
   var icon=CraftArt(craftRoot,"被动图标"+i,CR(736+i*181,791,75,64),i==0?CR(738,794,73,59):CR(918,794,73,59));icon.color=enabled?Color.white:new Color(.45f,.45f,.45f);
   CatalogText(i==0?"被动一":"被动二",CR(729+i*181,761,170,28),20,true);
   CatalogText((i==0?"轻装":"稳握")+(enabled?" · 已启用":" · 未启用"),CR(730+i*181,865,171,29),21);
  }
  CatalogOutline(CR(374+catalogSlot*181,786,93,73));
  // Description comes from the selected node; all six active skills now have executable rules.
 }
}
}
