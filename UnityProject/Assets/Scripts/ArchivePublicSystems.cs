using System;
using System.Text;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 void CatalogGuardIllustration(){
  ChoicePaper(craftRoot,"守卫展示底纸",CR(345,16,451,733));
  string id=new[]{"Listener","Hound","Calibrator"}[catalogGuard];
  Rect area=catalogGuard==1?CR(353,170,435,290):CR(353,38,435,652);
  ConceptIllustration(craftRoot,"守卫批准设计图",id,area);
  if(catalogGuard==1){
   Panel(craftRoot,357,29,427,705,new Color(.16f,.10f,.065f)).raycastTarget=false;
   CraftText(craftRoot,"静默猎犬",385,61,371,55,34,craftGold).alignment=TextAnchor.MiddleCenter;
   CraftText(craftRoot,"四足声学追踪器",385,120,371,42,21,craftGold).alignment=TextAnchor.MiddleCenter;
   ConceptIllustration(craftRoot,"猎犬横幅主图","Hound",CR(357,187,427,285));
   CraftText(craftRoot,"声学追踪  /  蓄力扑击  /  声源调查",379,506,381,62,20,craftGold).alignment=TextAnchor.MiddleCenter;
   CraftText(craftRoot,"保持安静，利用掩体切断视线。\n诱饵转移注意，脉冲打断扑击。",384,589,374,95,21,craftGold).alignment=TextAnchor.MiddleCenter;
  }
  string[] keys={"巡听者卡","猎犬卡","未知守卫卡"};
  for(int i=0;i<3;i++){var card=craftRoot.Find(keys[i]);if(card){var r=((RectTransform)card).rect;
   Panel(card,5,5,r.width-10,r.height-10,new Color(.16f,.10f,.065f)).raycastTarget=false;
   ConceptThumbnail(card,new[]{"Listener","Hound","Calibrator"}[i],CR(8,8,r.width-16,r.height-55));
   CraftText(card,new[]{"巡听者","静默猎犬","校音员"}[i],10,r.height-45,r.width-20,36,18,craftGold).alignment=TextAnchor.MiddleCenter;
  }}
 }
 void ConceptThumbnail(Transform parent,string id,Rect box){
  var tex=Resources.Load<Texture2D>("ArchiveUI/V62_"+id+"Concept")??Resources.Load<Texture2D>("ArchiveUI/V61_"+id+"Concept")??Resources.Load<Texture2D>("ArchiveUI/V60_"+id+"Concept");
  if(!tex)return;
  float aspect=box.width/box.height,w=tex.width,h=tex.height;
  if(w/h>aspect)w=h*aspect;else h=w/aspect;
  var saved=craftAtlas;craftAtlas=tex;
  CraftArt(parent,"新守卫缩略图",box,CR(id=="Hound"?0:(tex.width-w)/2,0,w,h));craftAtlas=saved;
 }
 void ConceptIllustration(Transform parent,string name,string id,Rect box){
  var tex=Resources.Load<Texture2D>("ArchiveUI/V62_"+id+"Concept")??Resources.Load<Texture2D>("ArchiveUI/V61_"+id+"Concept")??Resources.Load<Texture2D>("ArchiveUI/V60_"+id+"Concept");
  var rt=Rect(name,parent,box.x,box.y,box.width,box.height);
  if(!tex){CraftText(rt,"设计图未安装",10,10,box.width-20,45,20,craftGold);return;}
  var saved=craftAtlas;craftAtlas=tex;float scale=Mathf.Min(box.width/tex.width,box.height/tex.height);float w=tex.width*scale,h=tex.height*scale;
  CraftArt(rt,"独立概念插画",CR((box.width-w)/2,(box.height-h)/2,w,h),CR(0,0,tex.width,tex.height));craftAtlas=saved;
 }
 void CatalogWeaponIllustration(){
  string[] ids={"Fists","Dagger","Blade","Projector"};
  ChoicePaper(craftRoot,"武器展示底纸",CR(460,99,733,638));
  CraftText(craftRoot,ArchiveLoadout.Name(ArchiveLoadout.Ids[catalogWeapon]),491,119,670,56,32);
  ConceptIllustration(craftRoot,"武器批准设计图",ids[catalogWeapon],CR(476,185,701,467));
  CraftText(craftRoot,"点击「查看设计图」打开完整大图",490,673,670,40,20);
  for(int i=0;i<4;i++){var card=craftRoot.Find("武器卡"+i);if(card){int n=new[]{2,1,3,0}[i];ConceptIllustration(card,"新武器缩略图",ids[n],CR(5,5,230,123));Panel(card,5,128,230,27,new Color(.075f,.041f,.019f)).raycastTarget=false;CraftText(card,ArchiveLoadout.Name(ArchiveLoadout.Ids[n]),8,128,224,26,19,craftGold);}}
 }
 void CatalogWeaponDesignDetails(){
  CatalogArtDialog(ArchiveLoadout.Name(ArchiveLoadout.Ids[catalogWeapon]),new[]{"Fists","Dagger","Blade","Projector"}[catalogWeapon],"武器大图");
 }
 void CatalogArtDialog(string title,string id,string name){
  if(craftModal)Destroy(craftModal.gameObject);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.8f));craftModal=shade.transform;shade.name="设计图大图遮罩";
  ChoicePaper(craftModal,"大图独立铜框",CR(220,45,1232,850));
  CraftText(craftModal,title,264,77,1120,62,32);
  ConceptIllustration(craftModal,name,id,CR(264,153,1144,640));
  CraftControl(craftModal,"关闭详情","关闭 · Esc",CR(1110,818,270,48),()=>{Destroy(craftModal.gameObject);craftModal=null;});
 }
 void CatalogGuardDesignDetails(){
  if(craftModal)Destroy(craftModal.gameObject);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.8f));craftModal=shade.transform;shade.name="设计图大图遮罩";
  ChoicePaper(craftModal,"守卫鉴赏铜框",CR(238,60,1196,820));
  Panel(craftModal,267,90,729,756,new Color(.16f,.10f,.065f)).raycastTarget=false;
  ConceptIllustration(craftModal,"守卫大图",new[]{"Listener","Hound","Calibrator"}[catalogGuard],CR(279,107,705,722));
  CraftText(craftModal,new[]{"巡听者","静默猎犬","校音员"}[catalogGuard],1031,152,354,64,34);
  CraftText(craftModal,new[]{"人形监听机器","四足声学追踪器","中立声学校准服务机"}[catalogGuard],1031,234,354,70,23);
  string body=catalogGuard==0?"视觉巡查\n发现目标后调查并追击。\n\n声压攻击\n利用掩体切断视线。":catalogGuard==1?"声学追踪\n移动噪声会暴露位置。\n\n蓄力扑击\n及时躲避，脉冲打断。\n\n声源调查\n诱饵可转移调查目标。":"恢复生命\n取得采样后按 E 请求支援。\n\n支援条件\n受伤、存活、靠近校音员。\n\n支援冷却\n每次使用后冷却 60 秒。";
  CraftText(craftModal,body,1031,343,354,383,22);
  CraftControl(craftModal,"关闭详情","关闭 · Esc",CR(1031,775,350,54),()=>{Destroy(craftModal.gameObject);craftModal=null;});
 }
 void CatalogSkillDesignDetails(){CatalogArtDialog(catalogSkillNames[catalogSkill],new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo"}[catalogSkill],"技能大图");}
 static string PurchaseMessage(ArchiveV20Progression.PurchaseResult result){
  switch(result){
   case ArchiveV20Progression.PurchaseResult.Purchased:return "购买成功，物品与金币已保存。";
   case ArchiveV20Progression.PurchaseResult.AlreadyProcessed:return "这笔购买已经完成，不会重复扣款。";
   case ArchiveV20Progression.PurchaseResult.AlreadyOwned:return "已经拥有此装备，无需重复购买。";
   case ArchiveV20Progression.PurchaseResult.InsufficientCoins:return "金币不足。可通过完成并撤离关卡获得金币。";
   case ArchiveV20Progression.PurchaseResult.CapacityFull:return "医疗包已达容量上限 3 个。";
   case ArchiveV20Progression.PurchaseResult.SaveFailed:return "存档写入失败；没有扣款，也没有增加物品。";
   default:return "物品或交易编号无效，操作未执行。";
  }
 }
 string CraftInventorySummary(){
  var s=new StringBuilder("武器\n近战："+ArchiveLoadout.Name(Ledger.MeleeWeapon)+"\n远程："+(Ledger.RangedWeapon.Length==0?"未装备":ArchiveLoadout.Name(Ledger.RangedWeapon)));
  s.Append("\n\n技能\n主动一："+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(0))+"\n主动二："+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(1)));
  s.Append("\n被动：轻装 "+(Ledger.HasPassive("light")?"开":"关")+" / 稳握 "+(Ledger.HasPassive("steady")?"开":"关"));
  s.Append("\n\n装备\n");for(int i=0;i<3;i++)s.AppendLine(craftNames[i]+"："+(!Ledger.HasEquipment(craftItems[i])?"未拥有":Ledger.IsEquipped(craftItems[i])?"已装备":"未装备"));
  s.Append("\n消耗品\n医疗包："+Ledger.Medkits+" / 3\n\n预设："+(Ledger.PresetError.Length==0?"可载入 · 包含武器、主动、被动和装备":Ledger.PresetError));
  s.Append("\n\n任务声纹为现场临时资源，成功撤离后才进入永久收藏。关卡中禁止换装，不重置冷却。");return s.ToString();
 }
 void CraftRealItems(){
  CraftPaper(craftRoot,"真实库存底纸",CR(38,750,1052,151));
  for(int i=0;i<4;i++){int n=i;string id=craftItems[i];CraftControl(craftRoot,"真实商品"+i,craftNames[i]+"\n"+(i==3?Ledger.Medkits+" / 3":Ledger.HasEquipment(id)?"已拥有":"未拥有"),CR(60+i*254,774,231,99),()=>{craftItem=n;Show("shop");});}
  foreach(var name in new[]{"装备","升级","锁定","拆解"}){var t=craftRoot.Find(name);if(t)t.GetComponent<Button>().interactable=craftItem<3&&Ledger.HasEquipment(craftItems[craftItem]);}
 }
 void CraftAllEras(){
  for(int i=0;i<3;i++){var old=craftRoot.Find("时代档案"+i);if(old)old.GetComponent<Button>().interactable=false;}
  CraftPaper(craftRoot,"九时代目录底纸",CR(119,126,233,442));
  for(int i=0;i<9;i++){int n=i;CraftControl(craftRoot,"完整时代"+i,(i==craftEra?"当前 · ":"")+V20WorldNames[i],CR(129,133+i*47,213,43),()=>{craftEra=n;Show("progress");});}
 }
 void CraftSongTree(){
  var s=new StringBuilder("正式歌曲目录\n临时采样和测试曲不会成为通行歌曲。\n\n");
  for(int i=0;i<9;i++){
   s.AppendLine(V20WorldNames[i]);
   for(int song=0;song<3;song++){
    s.AppendLine("  曲目 "+(song+1)+" · "+Ledger.SongFragments(V20WorldIds[i],song)+" / 3");
    for(int n=1+song*3;n<=3+song*3;n++){string id=V20WorldIds[i]+"-"+n.ToString("00");string fragment="FRAGMENT-"+id+"-MAIN";s.AppendLine("    "+id+"："+((Ledger.HasFragment(fragment)||Ledger.HasFragment(id+"-MAIN"))?"已归档":"缺失"));}
   }
  }
  s.AppendLine("\n可选收藏："+Ledger.OptionalSounds.Length);foreach(var id in Ledger.OptionalSounds)s.AppendLine(id==BroadcastInquiryRules.OptionalId?"广播 · 维护风声（环境声）":id==BroadcastDeviceRules.Id?"广播 · 继电节拍（设备声）":id);
  CraftDetails("时代歌曲与片段树",s.ToString());
  for(int i=0;i<9;i++){int n=i;CraftControl(craftModal,"片段来源"+i,(i+1).ToString("00"),CR(467+i*55,677,50,23),()=>CraftSource(V20WorldIds[craftEra]+"-"+(n+1).ToString("00")));}
 }
 void CraftSource(string id){
  var catalog=ArchiveContentCatalog.Load();var chapter=Array.Find(catalog.chapters,c=>c.id==id);
  var scene=chapter==null?null:Array.Find(catalog.scenes,s=>s.id==chapter.sceneId);
  string body=id+"\n正式主片段："+((Ledger.HasFragment("FRAGMENT-"+id+"-MAIN")||Ledger.HasFragment(id+"-MAIN"))?"已归档":"缺失")+"\n最佳星级："+Ledger.DisplayStars(id)+"\n\n"+(scene==null?"此章节尚未制作可玩场景，不能跳入不存在的关卡。":"已有原型场景；可进入试玩。原型录音不冒充正式歌曲片段。");
  CraftDetails("片段来源",body,scene==null?(Action)null:()=>{if(CraftSafe())Launch(scene.resource);},"进入来源章节");
 }
 void CraftStemPreview(){
  collectionPlayer.Stop();CraftDetails("三轨合奏 · 原创功能测试曲","这是播放器功能测试曲，不是历史曲目或通关奖励。");
  foreach(var t in craftModal.GetComponentsInChildren<ScrollRect>())t.gameObject.SetActive(false);
  var player=craftModal.gameObject.AddComponent<ArchiveStemPlayer>();player.Initialize();
  var time=CraftText(craftModal,"",467,280,720,42,25);
  for(int i=0;i<3;i++){
   int n=i;CraftText(craftModal,new[]{"旋律轨","低音轨","节奏轨"}[i],467,345+i*71,180,48,23);
   CraftControl(craftModal,"轨道静音"+i,"静音 / 恢复",CR(660,345+i*71,215,48),()=>player.ToggleMute(n));
   CraftControl(craftModal,"轨道独奏"+i,"独奏 / 合奏",CR(900,345+i*71,215,48),()=>player.ToggleSolo(n));
  }
  CraftControl(craftModal,"三轨播放","播放 / 暂停",CR(467,584,270,48),player.Toggle);
  CraftControl(craftModal,"三轨合奏","恢复三轨合奏",CR(780,584,335,48),player.Ensemble);
  var sliderObject=Panel(craftModal,467,651,650,22,new Color(.35f,.28f,.18f));
  var slider=sliderObject.gameObject.AddComponent<Slider>();slider.minValue=0;slider.maxValue=ArchiveStemPlayer.Duration;
  var handle=Panel(sliderObject.transform,0,-5,20,32,craftJade);slider.handleRect=handle.rectTransform;slider.targetGraphic=handle;
  slider.onValueChanged.AddListener(player.Seek);
  player.Bind(time,slider);
 }
}
}
