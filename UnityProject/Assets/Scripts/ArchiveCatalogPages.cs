using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 int catalogGuard,catalogEra=8,catalogWeapon=2,catalogSkill=3,catalogSlot;
 readonly string[] catalogSkillIds={"cloak","quiet","decoy","pulse","parry","echo"};
 readonly string[] catalogSkillNames={"隐身","静步","诱饵","干扰脉冲","共振格挡","回声分身"};
 readonly string[] catalogEras={"周","秦","汉","隋唐","宋元","明","清","近代","现代"};
 readonly List<Material> catalogMaterials=new List<Material>();
 readonly Rect[] catalogNodes={new Rect(433,251,125,145),new Rect(617,251,121,145),new Rect(794,251,126,145),new Rect(460,457,130,149),new Rect(639,457,125,149),new Rect(810,457,121,149)};
 void CatalogField(string text,Rect r,int size=20){
  var t=CraftText(craftRoot,text,r.x+6,r.y+3,r.width-12,r.height-6,size);t.font=titleFont;
  if(size>=28)t.fontStyle=FontStyle.Bold;
 }
 Image CatalogPaper(Transform parent,string id,Rect r){
  var src=Page=="bestiary"?CR(1080,228,70,14):Page=="armory"?CR(1380,270,70,10):CR(1410,510,70,14);
  var im=CraftArt(parent,id,r,src);
  var shader=Resources.Load<Shader>("ArchiveCatalogPaper");
  if(shader){var m=new Material(shader);m.SetVector("_Crop",new Vector4(src.x/craftAtlas.width,(craftAtlas.height-src.yMax)/craftAtlas.height,src.width/craftAtlas.width,src.height/craftAtlas.height));m.SetVector("_PatchSize",new Vector4(r.width,r.height,0,0));im.material=m;catalogMaterials.Add(m);}
  return im;
 }
 void CatalogOutline(Rect r){
  var color=new Color(.87f,.74f,.50f,.75f);
  Panel(craftRoot,r.x,r.y,r.width,2,color).raycastTarget=false;
  Panel(craftRoot,r.x,r.yMax-2,r.width,2,color).raycastTarget=false;
  Panel(craftRoot,r.x,r.y,2,r.height,color).raycastTarget=false;
  Panel(craftRoot,r.xMax-2,r.y,2,r.height,color).raycastTarget=false;
 }
 void BuildCatalogPage(string page){
  foreach(var s in craftSprites)Destroy(s);craftSprites.Clear();craftModal=null;
  foreach(var m in catalogMaterials)Destroy(m);catalogMaterials.Clear();
  craftAtlas=Resources.Load<Texture2D>("ArchiveUI/V43_"+(page=="bestiary"?"Bestiary":page=="armory"?"Armory":"Skills"));
  craftRoot=Rect("原稿分层交互目录",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672,900f/941,1);
  if(!craftAtlas){Label(craftRoot,"页面资源缺失，请检查安装包",200,200,1000,80);return;}
  var parts=new List<CraftPart>();Action<string,Rect,Action> add=(s,r,a)=>parts.Add(new CraftPart(s,r,a));
  if(page=="bestiary"){
   for(int i=0;i<9;i++){int n=i;add("时代"+i,CR(10,100+i*80,140,75),()=>{catalogEra=n;Show("bestiary");});}
   add("巡听者卡",CR(173,103,141,164),()=>{catalogGuard=0;Show("bestiary");});
   add("猎犬卡",CR(173,272,141,220),()=>{catalogGuard=1;Show("bestiary");});
   add("未知守卫卡",CR(173,495,141,180),()=>{catalogGuard=2;Show("bestiary");});
   for(int i=0;i<3;i++){int n=i;add("守卫行为"+i,CR(870+i*171,756,168,140),()=>CatalogGuardHelp(n));}
   add("查看演示",CR(1390,755,195,76),CatalogGuardDesignDetails);
   add("目录返回",CR(1400,845,212,68),()=>Show(PageReturn));
  }else if(page=="armory"){
   for(int i=0;i<4;i++){int n=i;add("武器分类"+i,CR(10,177+i*116,150,108),()=>{catalogWeapon=n;Show("armory");});}
   for(int i=0;i<4;i++){int n=i;add("武器卡"+i,CR(183,153+i*167,240,160),()=>{catalogWeapon=new[]{2,1,3,0}[n];Show("armory");});}
   add("近战槽",CR(466,750,230,138),()=>{catalogWeapon=0;Show("armory");});
   add("远程槽",CR(701,750,221,138),()=>{catalogWeapon=3;Show("armory");});
   add("武器装备",CR(960,795,220,80),()=>{if(!CraftSafe())return;bool ok=Ledger.EquipWeapon(ArchiveLoadout.Ids[catalogWeapon]);Show("armory");CraftDetails(ok?"装备已保存":"尚未解锁",ok?"进入广播标杆后，鼠标左键使用已装备武器。":"完成任意一章后解锁本批武器。预览不需要解锁，不扣金币。");});
   add("武器训练",CR(1194,795,213,80),CatalogWeaponDesignDetails);
   add("目录返回",CR(1424,795,227,80),()=>Show(PageReturn));
  }else{
   string[] categories={"调查","潜行","控制","战斗"};
   for(int i=0;i<4;i++){int n=i;add("技能分类"+i,CR(80,210+i*103,226,100),()=>{if(n==1){catalogSkill=0;Show("skills");}else if(n==2){catalogSkill=3;Show("skills");}else if(n==3){catalogSkill=4;Show("skills");}else CraftDetails("调查基础能力","观察区域、读取线索、采样、配置音调与终端校准均为基础交互。\n不消耗主动技能槽。六个主动技能可配置到 F/R。\n当前为测试阶段基础开放，时代解锁与学习费用尚未接入。");});}
   for(int i=0;i<6;i++){int n=i;add("技能节点"+i,catalogNodes[i],()=>{catalogSkill=n;Show("skills");});}
   for(int i=0;i<2;i++){int n=i;add("主动槽"+i,CR(370+i*181,758,158,129),()=>{catalogSlot=n;Show("skills");});}
   for(int i=0;i<2;i++){int n=i;add("被动槽"+i,CR(730+i*181,758,156,129),()=>{if(!CraftSafe())return;bool ok=Ledger.TogglePassive(n==0?"light":"steady");Show("skills");if(!ok)CraftDetails("保存失败","原有被动配置保持不变。");}); }
   add("装备技能",CR(1110,748,259,79),CatalogEquipSkill);
   add("技能训练",CR(1110,830,259,65),CatalogSkillDesignDetails);
   add("目录返回",CR(1390,823,253,70),()=>Show(PageReturn));
  }
  var rest=new List<Rect>{CR(0,0,1672,941)};
  foreach(var part in parts)rest=CraftSubtract(rest,part.box);
  foreach(var r in rest)CraftArt(craftRoot,"雕木铜框装饰",r,r);
  foreach(var part in parts){
   var im=CraftArt(craftRoot,part.id,part.box,part.box,true);var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;
   var c=b.colors;c.highlightedColor=new Color(1.13f,1.09f,.98f);c.pressedColor=new Color(.7f,.75f,.7f);c.selectedColor=Color.white;b.colors=c;
   b.onClick.AddListener(()=>{SettingsSound();part.action();});
  }
  CatalogCleanPanels(page);
  if(page=="bestiary")CatalogGuardData();else if(page=="armory")CatalogWeaponData();else CatalogSkillData();
 }
 void LegacyCatalogGuardData(){
  if(catalogGuard!=0)CatalogOutline(CR(175,274,136,217));
  if(catalogEra!=8){CatalogField(catalogEras[catalogEra]+"代守卫尚未制作；当前展示现代档案。",CR(950,177,570,63));CatalogOutline(CR(12,102+catalogEra*80,136,72));}
  if(catalogGuard==1){
   // Distinct portrait and dossier, not a static listener behind a changed title.
   var shade=Panel(craftRoot,345,99,539,751,new Color(.06f,.05f,.04f,.98f));shade.raycastTarget=false;
   CraftArt(craftRoot,"猎犬档案插画",CR(400,188,415,647),CR(185,282,114,181));
   CraftText(craftRoot,"静默猎犬 · 概念外观",426,112,440,54,29,craftGold);
   CatalogField("四足声学追踪器：负责近距离追逐和扑击。\n此处是概念档案，不是当前模型截图。",CR(950,176,610,64));
   CatalogField("使用视线与声源线索，不应隔墙持续锁定玩家。\n复杂协同与气味追踪尚未实现。",CR(950,310,590,45),18);
  }
  CatalogField(catalogGuard==0?"视觉巡查":"四足追逐",CR(1010,428,140,32),18);
  CatalogField(catalogGuard==0?"依据视线及最近声源调查。":"近身追踪与扑击；可被脉冲干扰。",CR(1170,428,365,32),18);
  CatalogField(catalogGuard==0?"近身攻击":"扑击",CR(1010,474,140,29),18);
  CatalogField("当前已接入；复杂蓄力技能待完善。",CR(1170,474,365,29),18);
  CatalogField("呼援扫描",CR(1010,516,140,28),18);
  CatalogField("规划中 · 尚未接入协同呼援。",CR(1170,516,365,28),18);
  CatalogField("干扰脱离",CR(1010,660,140,29),18);
  CatalogField("采样后使用脉冲，趁失衡拉开距离。",CR(1170,660,365,29),18);
  // Original art's play label is replaced: this build offers rules, not a fabricated clip.
  var playCover=Panel(craftRoot,1457,779,115,30,new Color(.06f,.19f,.17f));playCover.raycastTarget=false;
  CraftText(craftRoot,"行为说明",1457,781,118,32,21,craftGold);
 }
 void CatalogGuardHelp(int n){
  CatalogGuardAbilityDetails(n);
 }
 void LegacyCatalogGuardHelp(int n){
  if(catalogGuard==1){CraftDetails(new[]{"声学追踪","蓄力扑击","声源调查"}[n],new[]{"猎犬依据可见玩家和附近移动噪声调查。遮挡视线、静步与隔振靴有助于脱离。","近身蓄力扑击造成15伤害，攻击冷却4秒。退开、格挡或脉冲中断。","收到附近可听声源后调查8秒；诱饵和回声分身可改变调查位置，可见玩家仍优先。"}[n]);return;}
  if(catalogGuard==2){CraftDetails(new[]{"恢复生命","采样前置","支援冷却"}[n],new[]{"靠近校音员并按E可恢复25生命；满生命或倒地不能使用。","必须先取得现场声音采样，不消耗永久歌曲或金币。","一次支援后冷却60秒；暂停时无法使用。校音员是中立单位，不属于击杀目标。"}[n]);return;}
  CraftDetails(new[]{"视觉与调查","攻击与脱离","协同呼援"}[n],new[]{
   "巡听者通过视野和声音发现玩家，丢失视线后调查最后已知位置。\n反制：遮挡视线、安静移动、投放诱饵转移注意。\n这是一份可查阅的规则说明，非录像演示。",
   "当前近战可以击倒巡听者与猎犬。\n脉冲需要先获得采样，并检查距离与遮挡。\n先制造失衡，再近身攻击或脱离。\n更完整的蓄力与招式仍待制作。",
   "呼援扫描属于下一阶段内容，本版尚未实现。\n不会在图谱中把概念技能标为已可用。"}[n]);
 }
 void LegacyCatalogWeaponData(){
  if(catalogWeapon!=2)CatalogOutline(CR(12,180+catalogWeapon*116,145,105));
  // Slot contents and summary are resolved from the same runtime loadout used by gameplay.
  ArchiveResolvedStats resolved;string resolveError;
  bool resolvedOk=ArchiveLoadoutResolver.TryBuildLedger(Ledger,out resolved,out resolveError);
  var slot=Panel(craftRoot,493,795,180,70,new Color(.08f,.06f,.04f,.97f));slot.raycastTarget=false;
  CraftText(craftRoot,"徒手 · 已装备",509,815,174,35,20,craftGold);
  if(catalogWeapon==0){
   var cover=Panel(craftRoot,465,154,694,585,new Color(.07f,.06f,.04f,.98f));cover.raycastTarget=false;
   CraftArt(craftRoot,"徒手图标",CR(688,300,160,214),CR(43,196,56,75));
   CraftText(craftRoot,"徒手近战",675,538,330,55,36,craftGold);
   CatalogField("徒手",CR(1218,171,387,66),42);
   CatalogField("无需购买 · 默认可用",CR(1220,243,385,35));
   string[] rows={"近身单次攻击","会产生声响","暂无独立破盾",resolvedOk?resolved.cooldown.ToString("0.##")+" 秒":"配置无效",resolvedOk?"统一计算器已接入":"配置需要修复"};
   for(int i=0;i<5;i++)CatalogField(rows[i],CR(1451,290+i*42,159,34),18);
  }else{
   CatalogField("设计展示 · 尚未接入战斗",CR(1220,241,385,36),21);
   CatalogField("尚未开放",CR(1450,456,161,39),22);
   if(catalogWeapon!=2)CraftDetails(catalogWeapon==1?"短刃":"远程武器","该分类尚未开放。当前保留重刃设计展示，不代表已拥有或已实现。");
  }
 }
 string LegacyCatalogSkillInfo(){
  return new[]{
   "隐身持续 5 秒，冷却 20 秒。\n采样或攻击会解除；不是永久无敌。",
   "静步持续 6 秒，冷却 16 秒。\n降低移动速度、缩短发现距离。",
   "在前方最多 6 米投放诱饵，冷却 8 秒。\n需要至少一段已采样声音；不消耗收藏。\n遇到墙体时落点停在墙前。",
   "7 米内、无遮挡的巡听者失衡 4 秒。\n冷却 10 秒；脉冲线圈可缩短冷却。\n需要至少一段已采样声音。",
   "共振格挡尚未实现，暂不能装备。",
   "回声分身尚未实现，暂不能装备。"}[catalogSkill];
 }
 void LegacyCatalogSkillData(){
  if(catalogSkill!=3)CatalogOutline(catalogNodes[catalogSkill]);
  ArchiveResolvedStats resolved;string resolveError;bool resolvedOk=ArchiveLoadoutResolver.TryBuildLedger(Ledger,out resolved,out resolveError);
  if(catalogSkill!=3){
   CatalogPaper(craftRoot,"技能预览底纸",CR(1051,237,511,195));
   var node=catalogNodes[catalogSkill];
   CraftArt(craftRoot,"所选技能预览",CR(1240,263,124,126),CR(node.x+7,node.y+7,node.width-14,105));
   CraftText(craftRoot,catalogSkillNames[catalogSkill]+" · 能力图标",1191,397,288,30,21);
  }
  CatalogField(catalogSkillNames[catalogSkill],CR(1045,157,471,44),34);
  CatalogField(catalogSkill<4?(resolvedOk?"已接入 · 统一配装槽":"配装冲突 · 暂不能装备"):"规划中 · 暂不可装备",CR(1045,200,495,28),19);
  CatalogField(CatalogSkillInfo(),CR(1047,477,526,59),17);
  string[] radius={"自身","自身","前方 6 米","半径 7 米","未开放","未开放"};
  string[] cds={"20 秒","16 秒","8 秒","10 秒","未开放","未开放"};
  CatalogField(radius[catalogSkill],CR(1120,607,90,29),18);
  CatalogField(cds[catalogSkill],CR(1492,607,80,29),18);
  CatalogField(catalogSkill==2||catalogSkill==3?"先取得采样；不消耗收藏":"基础技能；高级解锁流程待接入",CR(1227,673,332,31),18);
  if(catalogSkill>=4){CatalogField("未开放",CR(1300,607,100,29),18);CatalogField("后续章节奖励 · 尚未接入",CR(1227,673,332,31),18);}
  for(int i=0;i<2;i++){
   string id=Ledger.ActiveSkill(i);int index=Array.IndexOf(catalogSkillIds,id);
   var r=catalogNodes[index];CraftArt(craftRoot,"已装备图标"+i,CR(382+i*181,788,81,69),CR(r.x+8,r.y+8,r.width-16,100));
   CatalogField(ArchiveV20Progression.SkillName(id),CR(379+i*181,862,149,25),17);
   CatalogField(i==0?"主动一 · F":"主动二 · R",CR(372+i*181,761,151,25),17);
  }
  for(int i=0;i<2;i++)CatalogField("未开放",CR(730+i*181,861,153,26),18);
  CatalogOutline(CR(374+catalogSlot*181,786,93,73));
  var button=craftRoot.Find("装备技能").GetComponent<Button>();button.interactable=catalogSkill<4&&resolvedOk;
 }
 void CatalogEquipSkill(){
  if(!CraftSafe())return;
  bool ok=Ledger.EquipSkill(catalogSlot,catalogSkillIds[catalogSkill]);Show("skills");
  CraftDetails(ok?"配置已保存":"配置未保存",ok?("主动"+(catalogSlot+1)+"已设置为"+catalogSkillNames[catalogSkill]+"。\nF / R 调用对应技能；相同技能会交换槽位。\n关卡内禁止换装，原有冷却不会被重置。"):"存档写入失败，原有配置保持不变。");
 }
}
}
