using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 static readonly Color DetailInk=new Color(.19f,.12f,.075f);
 static readonly Color DetailMuted=new Color(.38f,.26f,.16f);
 static readonly Color DetailJade=new Color(.10f,.31f,.29f);
 Text DetailText(string id,string value,Rect box,int size,Color color,bool heading=false,TextAnchor align=TextAnchor.MiddleLeft){
  return ApprovedText(craftModal,id,value,box,size,color,heading,align);
 }
 void DetailRule(float x,float y,float width){
  Panel(craftModal,x,y,width,1,new Color(.44f,.29f,.13f,.44f)).raycastTarget=false;
 }
 void OpenDetailCard(Rect box,string context,string title){
  if(craftModal){craftModal.gameObject.SetActive(false);Destroy(craftModal.gameObject);}
  var shade=Panel(craftRoot,0,0,1672,941,new Color(.025f,.018f,.014f,.65f));
  shade.gameObject.name="详情遮罩";craftModal=shade.transform;
  ChoicePaper(craftModal,"详情纸卷",box);
  DetailText("详情来源",context,CR(box.x+34,box.y+22,box.width-68,29),18,DetailJade,true);
  DetailText("详情标题",title,CR(box.x+33,box.y+53,box.width-66,58),36,DetailInk,true);
  DetailRule(box.x+34,box.y+119,box.width-68);
  CraftControl(craftModal,"关闭详情","关闭 · Esc",CR(box.xMax-182,box.yMax-59,148,38),()=>{
   Destroy(craftModal.gameObject);craftModal=null;
  });
 }
 void SkillDetailCard(string title,string source,string type,string description,Texture2D icon,bool player,bool configured=false){
  OpenDetailCard(CR(430,271,812,399),source,title);
  if(icon)SkillDisc(craftModal,"完整设计图",icon,CR(471,420,162,162),player?1.16f:1f);
  int left=icon?668:477;
  DetailText("技能类别",type,CR(left,412,1195-left,32),19,DetailJade,true);
  var body=DetailText("技能说明正文",description,CR(left,451,1195-left,120),24,DetailInk,false,TextAnchor.UpperLeft);
  body.resizeTextForBestFit=true;body.resizeTextMinSize=17;body.resizeTextMaxSize=24;
  DetailRule(465,596,741);
  if(player)DetailText("技能接入状态",configured?"已接入关卡 · 配置后生效":"仅供查阅 · 尚未接入关卡",CR(471,610,490,35),18,DetailMuted);
 }
 void LoadoutDetailCard(bool ranged){
  OpenDetailCard(CR(380,196,912,549),"武器库 / 当前配装",ranged?"远程槽":"近战槽");
  string melee=ArchiveLoadout.Name(Ledger.MeleeWeapon);
  string range=string.IsNullOrEmpty(Ledger.RangedWeapon)?"未装备":ArchiveLoadout.Name(Ledger.RangedWeapon);
  for(int i=0;i<2;i++){
   float x=415+i*430;bool active=(i==1)==ranged;
   var well=Panel(craftModal,x,334,411,86,active?new Color(.12f,.31f,.26f):new Color(.48f,.31f,.16f,.15f));well.raycastTarget=false;
   var color=active?craftGold:DetailInk;
   DetailText("武器槽列"+i,i==0?"近战":"远程",CR(x+19,342,370,25),17,color,true);
   DetailText("武器槽值"+i,i==0?melee:range,CR(x+19,367,370,43),28,color,true);
  }
  DetailText("配装技能","技能",CR(423,437,380,38),24,DetailJade,true);
  DetailText("配装装备","装备与消耗品",CR(852,437,385,38),24,DetailJade,true);
  string[] skills={"主动一　"+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(0)),"主动二　"+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(1)),
   "轻装　"+(Ledger.HasPassive("light")?"开启":"关闭"),"稳握　"+(Ledger.HasPassive("steady")?"开启":"关闭")};
  for(int i=0;i<4;i++){
   float y=479+40*i;
   DetailRule(423,y,389);DetailRule(852,y,393);
   DetailText("技能项"+i,skills[i],CR(425,y+1,387,38),21,DetailInk);
   string item=i==3?"医疗包　"+Ledger.Medkits+" / 3":craftNames[i]+"　"+(!Ledger.HasEquipment(craftItems[i])?"未拥有":Ledger.IsEquipped(craftItems[i])?"已装备":"未装备");
   DetailText("装备项"+i,item,CR(854,y+1,390,38),21,DetailInk);
  }
  DetailRule(415,650,843);
  DetailText("配装规则","可在大厅更换配装；进入关卡后锁定。",CR(421,672,620,46),18,DetailMuted);
 }
}
}
