using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 void SkillPager(string id,bool enabled){
  var t=craftRoot.Find(id);if(!t)return;
  var button=t.GetComponent<Button>();
  bool previous=id=="上一页";
  bool mirror=previous==enabled;
  var texture=craftAtlas;
  Rect src=enabled?CR(645,688,128,38):CR(357,688,123,38);
  var skin=Rect("原稿分页底",t,0,0,128,38).gameObject.AddComponent<RawImage>();
  skin.texture=texture;skin.raycastTarget=false;
  skin.uvRect=new Rect((mirror?src.xMax:src.x)/1672,1-src.yMax/941,(mirror?-src.width:src.width)/1672,src.height/941);
  var original=t.GetComponent<Image>();original.color=Color.clear;
  button.transition=Selectable.Transition.None;button.interactable=enabled;
  ApprovedText(t,"按钮题字",id,CR(previous?29:12,1,86,32),20,enabled?craftGold:new Color(.44f,.31f,.19f),false,TextAnchor.MiddleCenter);
 }
 void SkillEquipReceipt(SixEntry e,bool ok){
  OpenDetailCard(CR(468,284,736,373),"技能系统 / 主动槽 "+(sixSlot+1),ok?"已装入主动槽":"未能装入技能");
  var icon=SixTexture(e.img);
  if(icon)SkillDisc(craftModal,"装配技能图标",icon,CR(510,425,120,120));
  DetailText("装配结果技能",e.name,CR(658,424,495,45),30,DetailInk,true);
  DetailText("装配结果槽位",ok?"主动槽 "+(sixSlot+1)+"   ·   "+(sixSlot==0?"F":"R"):"原技能配置未改变",
   CR(659,476,490,39),22,DetailJade);
  DetailRule(503,568,666);
 }
 void ShopMasthead(){
  var box=CR(342,104,511,79);
  ApprovedArt(craftRoot,"商城木匾",ApprovedTexture("Profile",true),box,CR(1116,716,263,66),false,true,24,true);
  FaithfulText("商 城",box,45,true,TextAnchor.MiddleCenter).name="商城标题";
 }
 void ShopTab(string id,Rect box,string label,bool selected){
  ApprovedArt(craftRoot,"商城页签底_"+id,ApprovedTexture("Profile",true),box,
   selected?CR(1040,607,416,96):CR(1116,716,263,66),false,true,21,true);
  ShopLabel(label,box,29,true);
 }
 void ShopCleanPaper(Rect box){
  ApprovedArt(craftRoot,"商城干净纸面",ApprovedTexture("Profile",true),box,CR(928,586,99,193));
 }
 void ShopArt(SixEntry e,Rect box,bool detail){
  if(faithfulCategory==1){
   int last=e.id.LastIndexOf('_');
   var reference=last<0?null:AtlasView(e.id.Substring(0,last),"front");
   if(reference){GuardFit(craftRoot,"商城角色透明图",reference,box);return;}
  }
  if(faithfulCategory==2){
   var art=SixTexture(e.img);
   float d=Mathf.Min(box.height,box.width);
   SkillDisc(craftRoot,"商城技能图标",art,CR(box.center.x-d/2,box.center.y-d/2,d,d),1.14f);return;
  }
  if(faithfulCategory==0&&AtlasView(AtlasWeaponKey(e.id),"front")){
   FaithfulWeaponImage(e,box);return;
  }
  FaithfulImage(e,box,false,false);
 }
 void ShopProductCard(SixEntry e,Rect box,bool selected){
  bool live=craftItems.Contains(e.id);
  if(faithfulCategory==0){
   FaithfulArmoryCardBase(SixTexture("ArchiveSixPages/armoryCardInterior_v1"),box);
   ShopArt(e,CR(box.x+15,box.y+14,box.width-30,76),false);
   var label=CR(box.x+12,box.y+87,box.width-24,29);
   ApprovedArt(craftRoot,"商城武器名牌",ApprovedTexture("Profile",true),label,CR(1116,716,263,66),false,true,12,true);
   ShopLabel(e.name,label,19,true);
   ShopLabel(live?ArchiveV20Progression.Price(e.id)+" 金币":"仅供预览",CR(box.x+18,box.y+112,box.width-36,23),16,true);
  }else{
   ShopCleanPaper(box);
   bool role=faithfulCategory==1;
   Rect art=role?CR(box.x+11,box.y+9,109,123):CR(box.x+14,box.y+29,77,77);
   ShopArt(e,art,false);
   float x=box.x+(role?113:98),w=box.xMax-x-14;
   ShopLabel(e.name,CR(x,box.y+31,w,35),23,false);
   ShopLabel(role?"角色":e.kind,CR(x,box.y+66,w,29),17,false);
   ShopLabel("仅供预览",CR(x,box.y+95,w,27),16,false);
  }
  SixFrame(box,FaithfulCard("shop",selected?0:1));
 }
 void ShopLabel(string title,Rect box,int size,bool gold){
  var label=FaithfulText(title,box,size,gold,TextAnchor.MiddleCenter);
  label.resizeTextForBestFit=true;label.resizeTextMinSize=13;label.resizeTextMaxSize=size;
 }
 void ShopProductDetail(SixEntry e){
  Rect paper=CR(1093,130,541,669);
  ShopCleanPaper(paper);
  string group=faithfulCategory==1?"角色":faithfulCategory==2?"技能":e.kind;
  bool live=craftItems.Contains(e.id);
  FaithfulText(group,CR(1122,158,468,28),20);
  var title=FaithfulText(e.name,CR(1120,190,469,64),38);title.resizeTextForBestFit=true;title.resizeTextMinSize=22;title.resizeTextMaxSize=38;
  var line=Panel(craftRoot,1122,259,463,1,new Color(.42f,.28f,.14f,.45f));line.raycastTarget=false;
  if(faithfulCategory==1){
   var studio=SixTexture("ArchiveSixPages/bestiaryStageClean_v1");
   if(studio)ApprovedArt(craftRoot,"商城角色展台",studio,CR(1123,275,229,355),CR(793,127,281,535));
   ShopArt(e,CR(1129,284,217,331),true);
   FaithfulText("角色档案",CR(1374,304,205,35),25);
   FaithfulText("本页可预览造型。",CR(1374,354,205,68),21);
  }else{
   ShopArt(e,CR(1131,274,444,218),true);
   FaithfulText(string.IsNullOrEmpty(e.owner)?e.kind:"所属角色："+e.owner,CR(1127,506,450,46),24);
  }
  float y=faithfulCategory==1?445:563;
  float x=faithfulCategory==1?1374:1127;
  FaithfulText(live?"售价："+ArchiveV20Progression.Price(e.id)+" 金币":"未开放购买",CR(x,y,1590-x,40),22);
  FaithfulText("余额："+Ledger.Coins+" 金币",CR(x,y+45,1590-x,41),19);
 }
}
}
