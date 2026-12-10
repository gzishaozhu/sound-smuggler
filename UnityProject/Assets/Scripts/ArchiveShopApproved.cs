using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 [Serializable] sealed class ShopDescription {public string owner_id,name,description;}
 [Serializable] sealed class ShopDescriptions {public ShopDescription[] entries;}
 ShopDescriptions shopDescriptions;
 int shopSkillFilter;
 int ShopPageSize=>faithfulCategory==1?8:faithfulCategory==2?12:9;
 internal int ShopReviewPageSize=>ShopPageSize;
 internal ArchiveV20Progression ShopReviewLedger=>ArchiveProfiles.IsTest?Ledger:null;
 Texture2D ShopSkin=>SixTexture("ArchiveSixPages/Shop20261116/"+(faithfulCategory==1?"roles":faithfulCategory==2?"skills":"weapons"));
 static string ShopRoleKey(string id){int slash=id.IndexOf('/');if(slash>0)id=id.Substring(0,slash);int last=id.LastIndexOf('_');return last>0?id.Substring(0,last):id;}
 bool ShopLive(SixEntry e)=>e!=null&&ArchiveV20Progression.Price(e.id)>=0;
 int ShopPrice(SixEntry e)=>ShopLive(e)?ArchiveV20Progression.Price(e.id):faithfulCategory==1?1200:faithfulCategory==2?350:600;
 string ShopCost(SixEntry e)=>ShopPrice(e).ToString("N0")+" 金币";
 string ShopAvailability(SixEntry e)=>!ShopLive(e)?"暂未开放购买":e.id=="medkit"?(Ledger.Medkits>=3?"容量已满":"可购买"):Ledger.HasEquipment(e.id)?"已拥有":"可购买";
 bool ShopCanBuy(SixEntry e)=>ShopLive(e)&&(e.id=="medkit"?Ledger.Medkits<3:!Ledger.HasEquipment(e.id));
 Rect ShopCardBox(int i){
  if(faithfulCategory==1)return CR(120+i%4*203,222+i/4*304,189,292);
  if(faithfulCategory==2)return CR(new[]{162,377,592,805}[i%4],new[]{304,500,672}[i/4],166,181);
  return CR(56+i%3*319,297+i/3*172,306,161);
 }
 void ShopPopulate(){
  faithfulItems.Clear();
  IEnumerable<SixEntry> entries=faithfulCategory==1?six.roles:faithfulCategory==2?six.skills:six.weapons;
  if(faithfulCategory==2&&shopSkillFilter>0)entries=entries.Where(e=>e.kind==(shopSkillFilter==1?"主动技能":"被动技能"));
  if(faithfulCategory==0)entries=entries.Concat(craftItems.Select((id,i)=>new SixEntry{id=id,name=craftNames[i],kind=i==3?"消耗品":"装备",info=new[]{"提高收音精度。","降低移动噪声。","改善设备脉冲性能。","恢复生命；最多携带三个。"}[i]}));
  if(faithfulSearch.Length>0)entries=entries.Where(e=>(e.name+" "+e.owner+" "+e.kind).IndexOf(faithfulSearch,StringComparison.OrdinalIgnoreCase)>=0);
  foreach(var e in entries)faithfulItems.Add(new FaithfulItem{data=e});
  faithfulIndex=Mathf.Clamp(faithfulIndex,0,Mathf.Max(0,(faithfulItems.Count-1)/ShopPageSize));
  faithfulSelected=Mathf.Clamp(faithfulSelected,0,Mathf.Max(0,faithfulItems.Count-1));
 }
 bool BuildApprovedShop(){
  if(faithfulPage!="shop"){faithfulPage="shop";faithfulCategory=1;faithfulSelected=faithfulIndex=shopSkillFilter=0;faithfulSearch="";}
  foreach(var s in craftSprites)if(s)Destroy(s);craftSprites.Clear();craftModal=null;
  craftAtlas=ShopSkin;if(!craftAtlas)return false;
  craftRoot=Rect("六页原稿交互_V3",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672,900f/941,1);
  ShopPopulate();
  var parts=new List<CraftPart>();
  parts.Add(new CraftPart("返回大厅",CR(1450,23,204,60),()=>Show(PageReturn)));
  for(int i=0;i<3;i++){
   int tab=i,category=i==0?1:i==1?2:0;
   var box=faithfulCategory==1?CR(97+i*291,146,271,53):faithfulCategory==2?CR(127+i*319,136,289,59):CR(120+i*303,192,276,60);
   parts.Add(new CraftPart("商城类别"+tab,box,()=>{faithfulCategory=category;faithfulIndex=faithfulSelected=0;faithfulSearch="";FaithfulRefresh();}));
  }
  Rect previous=faithfulCategory==1?CR(300,834,154,42):faithfulCategory==2?CR(457,887,173,40):CR(387,849,182,47);
  Rect next=faithfulCategory==1?CR(633,834,161,42):faithfulCategory==2?CR(866,887,174,40):CR(826,849,182,47);
  parts.Add(new CraftPart("上一页",previous,()=>{if(faithfulIndex>0){faithfulIndex--;faithfulSelected=faithfulIndex*ShopPageSize;FaithfulRefresh();}}));
  parts.Add(new CraftPart("下一页",next,()=>{if((faithfulIndex+1)*ShopPageSize<faithfulItems.Count){faithfulIndex++;faithfulSelected=faithfulIndex*ShopPageSize;FaithfulRefresh();}}));
  for(int i=0;i<ShopPageSize;i++){
   int item=faithfulIndex*ShopPageSize+i;if(item>=faithfulItems.Count)break;
   parts.Add(new CraftPart("条目"+i,ShopCardBox(i),()=>{faithfulSelected=item;FaithfulRefresh();}));
  }
  if(faithfulCategory==2)for(int i=0;i<3;i++){
   int filter=i;parts.Add(new CraftPart("商城技能筛选"+i,CR(327+i*205,228,188,48),()=>{shopSkillFilter=filter;faithfulIndex=faithfulSelected=0;FaithfulRefresh();}));
  }
  Rect action=faithfulCategory==1?CR(1300,710,307,81):faithfulCategory==2?CR(1190,761,391,73):CR(1170,780,342,66);
  parts.Add(new CraftPart("购买商品",action,ShopPurchaseApproved));
  // Cut controls out of the decorative plate; products, prices and text below are live UI.
  var remainder=new List<Rect>{CR(0,0,1672,941)};
  var grid=faithfulCategory==1?CR(115,215,808,613):CR(45,289,974,521);
  if(faithfulCategory!=2)remainder=CraftSubtract(remainder,grid);
  foreach(var part in parts)
   if(!part.id.StartsWith("条目",StringComparison.Ordinal))remainder=CraftSubtract(remainder,part.box);
  foreach(var r in remainder)CraftArt(craftRoot,"商城独立装饰",r,r);
  if(faithfulCategory!=2)
   ShopPlate("商城连续木底",grid,faithfulCategory==1?CR(50,228,56,516):CR(45,269,974,24));
  foreach(var part in parts){
   if(part.id.StartsWith("条目",StringComparison.Ordinal))continue;
   var b=FaithfulButton(part.id,part.box,part.box,part.action);
   if(part.id=="上一页"||part.id=="下一页"){
    b.interactable=part.id=="上一页"?faithfulIndex>0:(faithfulIndex+1)*ShopPageSize<faithfulItems.Count;
    b.transition=Selectable.Transition.None;
    if(!b.interactable)b.image.color=new Color(.75f,.71f,.62f);
   }
  }
  if(faithfulCategory==2)for(int i=0;i<3;i++){
   var box=CR(327+i*205,228,188,48);
   var skin=SixTexture("ArchiveSixPages/Shop20261116/weapons");
   ApprovedArt(craftRoot,"商城技能筛选底",skin,box,i==shopSkillFilter?CR(1095,688,499,75):CR(125,393,193,35),false,true,16);
   ShopText("商城技能筛选字",new[]{"全部","主动","被动"}[i],box,27,craftGold);
   // Put each hit surface above its non-raycast decoration.
   var control=craftRoot.Find("商城技能筛选"+i);if(control)control.SetAsLastSibling();
  }
  // Caption exists as real text, without covering the source's engraved title.
  var title=ApprovedText(craftRoot,"商城标题","",CR(340,70,510,70),34,craftGold);title.raycastTarget=false;
  for(int i=0;i<ShopPageSize;i++){
   int item=faithfulIndex*ShopPageSize+i;
   if(item>=faithfulItems.Count){
    if(faithfulCategory!=2)ShopPlate("商城空卡框",ShopCardBox(i),faithfulCategory==1?CR(324,222,189,352):CR(383,303,317,168));
    continue;
   }
   ShopDrawCard(faithfulItems[item].data,ShopCardBox(i),item==faithfulSelected,i);
   var index=item;ShopHotspot("条目"+i,ShopCardBox(i),()=>{faithfulSelected=index;FaithfulRefresh();});
  }
  if(faithfulItems.Count>0)ShopDrawDetail(faithfulItems[faithfulSelected].data,action);
  else{
   ShopText("商城空列表","没有匹配商品\n请清空搜索或更换筛选",CR(210,410,650,170),30,faithfulCategory==2?craftInk:craftGold);
   var buy=craftRoot.Find("购买商品")?.GetComponent<Button>();if(buy)buy.interactable=false;
  }
  int pages=Mathf.Max(1,(faithfulItems.Count+ShopPageSize-1)/ShopPageSize);
  var pageBox=faithfulCategory==1?CR(475,821,142,31):faithfulCategory==2?CR(659,862,176,27):CR(600,832,190,31);
  ShopText("商城页码",(faithfulIndex+1)+" / "+pages,pageBox,20,craftGold);
  ShopSearch();
  ShopCoin("商城余额图标",CR(1110,901,20,20));
  ShopText("商城余额","金币 "+Ledger.Coins+"  ·  "+faithfulItems.Count+" 项",CR(1138,898,282,28),18,craftGold,TextAnchor.MiddleLeft);
  ShopHotspot("购买记录",CR(1443,890,189,36),()=>CraftDetails("购买记录",CraftRecords()));
  ShopText("商城记录题字","购买记录",CR(1443,890,189,36),19,craftGold);
  return true;
 }
 Button ShopHotspot(string id,Rect box,Action action){
  var hit=Panel(craftRoot,box.x,box.y,box.width,box.height,Color.clear);hit.name=id;hit.raycastTarget=true;
  var b=SetupApprovedButton(hit,action);b.transition=Selectable.Transition.None;return b;
 }
 Text ShopText(string id,string text,Rect box,int size,Color color,TextAnchor align=TextAnchor.MiddleCenter){
  var t=ApprovedText(craftRoot,id,text,box,size,color,false,align);t.raycastTarget=false;
  t.resizeTextForBestFit=true;t.resizeTextMinSize=Mathf.Min(size,15);t.resizeTextMaxSize=size;
  t.horizontalOverflow=HorizontalWrapMode.Wrap;return t;
 }
 void ShopPlate(string id,Rect box,Rect source){CraftArt(craftRoot,id,box,source).raycastTarget=false;}
 void ShopCoin(string id,Rect box){
  var holder=Rect(id,craftRoot,box.x,box.y,box.width,box.height);
  var face=holder.gameObject.AddComponent<ArchiveRoundedImage>();face.radius=1000;face.raycastTarget=false;
  holder.gameObject.AddComponent<Mask>().showMaskGraphic=false;
  var atlas=ApprovedTexture("Lobby");
  if(atlas)ApprovedArt(holder,"铜钱图标",atlas,CR(0,0,box.width,box.height),CR(1510,31,35,35));
 }
 void ShopPriceLabel(string id,SixEntry e,Rect box,int size,Color color){
  float d=Mathf.Round(size*.95f), w=Mathf.Min(box.width-8,d+size*(ShopPrice(e)>=1000?5.65f:4.45f));
  float x=box.center.x-w/2;
  ShopCoin(id+"图标",CR(x,box.center.y-d/2,d,d));
  ShopText(id,ShopCost(e),CR(x+d+5,box.y,w-d-5,box.height),size,color,TextAnchor.MiddleLeft).horizontalOverflow=HorizontalWrapMode.Overflow;
 }
 void ShopDrawCard(SixEntry e,Rect box,bool selected,int slot){
  if(faithfulCategory==1){
   ShopPlate("商城角色卡框",box,selected?CR(120,222,189,352):CR(324,222,189,352));
   var art=AtlasView(ShopRoleKey(e.id),"front");
   if(art)GuardFit(craftRoot,"商城角色透明图",art,CR(box.x+14,box.y+10,box.width-28,box.height-83));
   else ShopText("角色图待交付","参考图未交付",CR(box.x+14,box.y+35,box.width-28,box.height-120),20,craftInk);
   var name=CR(box.x+18,box.yMax-79,box.width-36,34);
   // Use the approved weapon plaque as one seamless reusable engraved component.
   ApprovedArt(craftRoot,"商城角色名牌",SixTexture("ArchiveSixPages/Shop20261116/weapons"),name,CR(125,393,193,35),false,true,12,true);
   ShopText("商城角色名称",e.name,name,22,craftGold);
   ShopPriceLabel("商城角色价格",e,CR(box.x+8,box.yMax-43,box.width-16,31),20,craftInk);
  }else if(faithfulCategory==2){
   // Match the inside of the fixed copper frame, not the larger card hit area.
   // Crop the reference art's own rim so the shop frame is the only visible rim.
   SkillDisc(craftRoot,"商城技能图标",SixTexture(e.img),CR(box.x+7,box.y+6,152,152),1.25f);
   if(selected){var ring=Rect("商城技能选中细环",craftRoot,box.x+6,box.y+5,154,154).gameObject.AddComponent<ArchiveSkillSelectionRing>();ring.raycastTarget=false;ring.color=craftGold;}
   var price=CR(box.x+8,box.y+154,150,27);
   ApprovedArt(craftRoot,"商城技能价牌",craftAtlas,price,CR(171,460,155,32),false,true,10,true);
   ShopPriceLabel("商城技能价格",e,price,19,craftGold);
  }else{
   ShopPlate("商城武器卡框",box,selected?CR(54,303,321,168):CR(383,303,321,168));
   var art=AtlasView(AtlasWeaponKey(e.id),"front");
   if(art)GuardFit(craftRoot,"商城武器透明图",art,CR(box.x+15,box.y+9,box.width-30,84));
   else if(!ShopLive(e))FaithfulWeaponImage(e,CR(box.x+15,box.y+9,box.width-30,84));
   else ShopText("商城物资图","物资",CR(box.x+15,box.y+9,box.width-30,70),30,craftGold);
   ShopText("商城武器名牌",e.name,CR(box.center.x-97,box.y+86,194,34),20,craftGold);
   ShopPriceLabel("商城武器价格",e,CR(box.center.x-78,box.y+123,156,29),19,craftGold);
  }
 }
 string ShopDescriptionFor(SixEntry e){
  if(shopDescriptions==null){var json=Resources.Load<TextAsset>("ArchiveSixPages/Shop20261116/descriptions");shopDescriptions=json?JsonUtility.FromJson<ShopDescriptions>(json.text):new ShopDescriptions();}
  return shopDescriptions.entries?.FirstOrDefault(s=>s.name==e.name&&s.owner_id==ShopRoleKey(e.id))?.description??e.info??"";
 }
 void ShopDrawDetail(SixEntry e,Rect action){
  Color ink=craftInk;bool live=ShopLive(e);
  if(faithfulCategory==1){
   var art=AtlasView(ShopRoleKey(e.id),"front");if(art)GuardFit(craftRoot,"商城角色详情",art,CR(1023,227,230,474));
   ShopText("商城商品名称",e.name,CR(1295,166,312,66),49,ink);
   ShopText("商城商品类别","商品类型：出战角色",CR(1316,274,282,41),26,ink);
   ShopText("商城商品包含","包含：角色外观与档案",CR(1316,354,282,43),25,ink);
   ShopText("商城商品状态","购买条件：待开放",CR(1316,433,282,40),25,ink);
   ShopPriceLabel("商城商品售价",e,CR(1321,586,269,49),39,craftGold);
   ShopText("商城价格性质","价格示意 · 不扣金币",CR(1320,640,279,32),20,craftGold);
  }else if(faithfulCategory==2){
   SkillDisc(craftRoot,"商城技能详情",SixTexture(e.img),CR(1258,155,194,194),1.25f);
   ShopText("商城商品名称",e.name,CR(1261,365,217,50),40,ink);
   ShopText("商城商品类别","类型："+e.kind,CR(1240,435,338,40),27,ink);
   ShopText("商城商品所属","所属角色："+e.owner,CR(1240,499,338,40),27,ink);
   ShopText("商城商品状态","实装状态：待接入",CR(1240,566,338,39),26,ink);
   ShopPriceLabel("商城商品售价",e,CR(1190,676,287,47),37,craftGold);
   ShopText("商城价格性质","价格示意",CR(1480,683,116,35),21,craftGold);
   ShopHotspot("商城技能说明",CR(1113,148,505,475),()=>CraftDetails(e.name,ShopDescriptionFor(e)+"\n\n此为模型对话提供的设计说明，不代表该效果已经接入战斗。"));
  }else{
   ShopText("商城商品名称",e.name,CR(1085,187,500,71),46,ink);
   var art=AtlasView(AtlasWeaponKey(e.id),"front");
   if(art)GuardFit(craftRoot,"商城武器详情",art,CR(1094,295,494,126));
   else if(!live)FaithfulWeaponImage(e,CR(1094,295,494,126));
   else ShopText("商城物资说明",e.info,CR(1102,308,473,95),27,craftGold);
   // These two labels are part of the clean source skin; replace them together.
   ShopPlate("商城类型标签净底",CR(1166,473,351,43),CR(1166,670,351,14));
   var typeTag=CR(1168,476,168,37);var stateTag=CR(1355,476,160,37);
   ApprovedArt(craftRoot,"商城类型牌",craftAtlas,typeTag,CR(125,393,193,35),false,true,12,true);
   ApprovedArt(craftRoot,"商城状态牌",craftAtlas,stateTag,CR(125,393,193,35),false,true,12,true);
   ShopText("商城物品类型",e.kind,typeTag,24,craftGold);
   ShopText("商城预览状态",live?ShopAvailability(e):"仅供预览",stateTag,23,craftGold);
   ShopText("商城商品类别","类型："+e.kind,CR(1175,532,419,39),27,ink);
   ShopText("商城商品所属",live?"携带容量："+(e.id=="medkit"?Ledger.Medkits+" / 3":"永久升级"):"所属角色："+e.owner,CR(1175,579,419,39),26,ink);
   ShopText("商城商品状态",live?ShopAvailability(e):"战斗状态：待接入",CR(1175,626,419,39),26,ink);
   ShopPriceLabel("商城商品售价",e,CR(1190,698,264,52),38,craftGold);
   ShopText("商城价格性质",live?"正式价格":"价格示意",CR(1460,703,119,36),22,craftGold);
  }
  bool buy=ShopCanBuy(e);
  var button=craftRoot.Find("购买商品")?.GetComponent<Button>();if(button){button.interactable=buy;button.transition=Selectable.Transition.None;}
  ShopText("商城购买状态",live?(buy?"购买商品":ShopAvailability(e)):"暂未开放购买",action,faithfulCategory==1?29:31,live?craftGold:new Color(.82f,.79f,.72f));
 }
 void ShopSearch(){
  var r=Rect("目录搜索",craftRoot,42,895,300,32);var image=r.gameObject.AddComponent<Image>();image.color=new Color(.06f,.035f,.018f,.82f);
  var input=r.gameObject.AddComponent<InputField>();input.characterLimit=32;input.targetGraphic=image;
  input.textComponent=ApprovedText(r,"商品搜索文字","",CR(12,0,274,32),19,craftGold);
  input.placeholder=ApprovedText(r,"商品搜索提示","搜索名称 / 所属角色…",CR(12,0,274,32),19,new Color(.7f,.59f,.43f));
  input.SetTextWithoutNotify(faithfulSearch);input.onEndEdit.AddListener(value=>{if(value==faithfulSearch)return;faithfulSearch=value.Trim();faithfulIndex=faithfulSelected=0;FaithfulRefresh();});
 }
 void ShopPurchaseApproved(){
  var selected=FaithfulCurrent();if(selected==null||!ShopCanBuy(selected.data)||!CraftSafe())return;
  var e=selected.data;string transaction=Guid.NewGuid().ToString("N");
  CraftDetails("确认购买",e.name+"\n价格："+ShopCost(e)+"\n余额："+Ledger.Coins+" 金币\n确认后保存；取消不扣款。",()=>{
   var result=Ledger.Purchase(e.id,transaction);FaithfulRefresh();CraftDetails("购买结果",PurchaseMessage(result));
  },"确认购买");
 }
}
}
