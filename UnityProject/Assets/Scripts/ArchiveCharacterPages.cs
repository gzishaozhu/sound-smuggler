using System;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
 public sealed partial class ArchiveFrontEnd
 {
  [Serializable] sealed class CharacterDossier
  {
   public string id,name,group,position,overview,melee,ranged,look,story;
   public string[] active,passive;
   public int clips;
   public CharacterDossier VisualVariant(string key,string title,int count){var c=(CharacterDossier)MemberwiseClone();c.id=key;c.name=title;c.clips=count;return c;}
  }
  [Serializable] sealed class CharacterCatalog { public CharacterDossier[] characters; }
  const string CurrentChapterActor="PC2080_F06";
  CharacterDossier[] characterRoster;
  static readonly string[] featured={"PC2080_F06","PC2080_F06_V03","PC2080_F07","PC2080_F09","PC2080_F10","PCF_X05"};
  string characterId="PC2080_F06",characterSearch="";
  int characterTab,characterPage,characterFilter;
  bool characterReferenceView;
  Transform characterGrid,characterDetails,characterPreview;
  Texture2D characterParchment,characterReference,characterCleanStage;
  Sprite characterCircleMask;
  Material characterMatte;
  Material characterThumbMatte;
  Material characterStageBlend,characterGearPaper;
  readonly System.Collections.Generic.Dictionary<Texture2D,Material> characterPortraitMasks=new System.Collections.Generic.Dictionary<Texture2D,Material>();
  Material characterCopperFrame,characterStageFloor;
  static readonly Vector3[] coverCrops={new Vector3(.500f,.224f,0),new Vector3(.500f,.214f,0),new Vector3(.506f,.209f,0),new Vector3(.498f,.211f,0),new Vector3(.500f,.219f,0),new Vector3(.508f,.216f,0)};
  readonly Color characterBlack=new Color(.045f,.039f,.035f);
  readonly Color characterPaper=new Color(.89f,.80f,.64f),characterJade=new Color(.045f,.29f,.28f),characterWood=new Color(.18f,.12f,.075f);

  Button CharacterHotspot(Transform parent,string name,Rect box,Action action)
  {
   var target=Rect(name,parent,box.x,box.y,box.width,box.height).gameObject.AddComponent<Image>();
   target.color=new Color(1,1,1,.008f);
   var button=SetupApprovedButton(target,action);
   return button;
  }
  void BuildCharacterArchive()
  {
   if(characterRoster==null){var json=Resources.Load<TextAsset>("CharacterArchive/Catalog");characterRoster=json?JsonUtility.FromJson<CharacterCatalog>(json.text)?.characters:null;}
   if(characterRoster!=null&&!characterRoster.Any(r=>r.id=="PC2080_F06_V03")){
    var baseRole=characterRoster.FirstOrDefault(r=>r.id=="PC2080_F06");
    if(baseRole!=null){var alternate=baseRole.VisualVariant("PC2080_F06_V03","玦影 v03",49);baseRole.name="玦影 v02";characterRoster=characterRoster.Concat(new[]{alternate}).ToArray();}
   }
   approvedRoot=Rect("角色档案",root,0,0,1672,941);approvedRoot.localScale=new Vector3(1600f/1672,900f/941,1);
   var art=characterReference=Resources.Load<Texture2D>("CharacterArchive/Reference");
   characterCleanStage=Resources.Load<Texture2D>("CharacterArchive/StageClean");
   characterParchment=Resources.Load<Texture2D>("ArchiveUI/V35_GoalPaper");
   if(art)ApprovedArt(approvedRoot,"角色档案设计底图",art,new Rect(0,0,1672,941),new Rect(0,0,1672,941));
   CharacterHotspot(approvedRoot,"返回大厅",new Rect(1452,12,195,54),()=>Show("lobby"));
   if(characterRoster==null||characterRoster.Length==0){ApprovedText(approvedRoot,"档案缺失","角色档案未载入",new Rect(600,360,470,100),32,Color.white);return;}
   var searchBack=CharacterPaper(approvedRoot,new Rect(82,135,418,38));searchBack.raycastTarget=true;
   var search=searchBack.gameObject.AddComponent<InputField>();search.targetGraphic=searchBack;search.characterLimit=24;
   search.textComponent=ApprovedText(searchBack.transform,"搜索文字","",new Rect(12,0,390,38),20,approvedInk);
   search.placeholder=ApprovedText(searchBack.transform,"搜索提示","搜索角色、分组或定位",new Rect(12,0,390,38),20,new Color(.39f,.31f,.22f));search.placeholder.raycastTarget=false;
   search.SetTextWithoutNotify(characterSearch);search.onValueChanged.AddListener(s=>{characterSearch=s;characterPage=0;DrawCharacterGrid();});
   characterGrid=Rect("三列角色卡",approvedRoot,54,184,454,535);
   characterPreview=Rect("角色预览层",approvedRoot,550,0,595,941);
   characterDetails=Rect("档案标签内容",approvedRoot,1187,118,444,745);
   DrawCharacterGrid();DrawCharacterDetails();
  }
  void ClearCharacterSection(Transform t){foreach(Transform c in t){c.gameObject.SetActive(false);Destroy(c.gameObject);}}
  Image CharacterPaper(Transform p,Rect box)
  {
   return characterParchment?ApprovedArt(p,"连续纸纹",characterParchment,box,new Rect(226,136,1175,690)):
    Panel(p,box.x,box.y,box.width,box.height,characterPaper);
  }
  void CharacterRule(Transform p,float x,float y,float width)
  {var rule=Rect("墨金分隔线",p,x,y,width,1).gameObject.AddComponent<Image>();rule.color=new Color(.46f,.32f,.15f,.58f);rule.raycastTarget=false;}
  bool DrawReferencePortrait(Transform parent,CharacterDossier c,Rect dst)
  {
   int index=Array.IndexOf(new[]{"PCF04","PCF02","PCF03","PCF06"},c.id);
   if(index<0||!characterReference)return false;
   int[] x={61,210,361,58};int y=index==3?473:244;
   // Keep the reference card's original portrait proportions and its nameplate.
   ApprovedArt(parent,"原稿头像卡",characterReference,dst,new Rect(x[index],y,136,211));
   return true;
  }
  Sprite CharacterCircle()
  {
   if(characterCircleMask)return characterCircleMask;
   const int n=96;var tex=new Texture2D(n,n,TextureFormat.RGBA32,false);
   tex.name="角色技能圆形遮罩";tex.wrapMode=TextureWrapMode.Clamp;
   var pixels=new Color32[n*n];
   for(int y=0;y<n;y++)for(int x=0;x<n;x++){
    float dx=x-(n-1)*.5f,dy=y-(n-1)*.5f;
    byte alpha=(byte)(255*Mathf.Clamp01(n*.5f-Mathf.Sqrt(dx*dx+dy*dy)));
    pixels[y*n+x]=new Color32(255,255,255,alpha);
   }
   tex.SetPixels32(pixels);tex.Apply(false,true);
   return characterCircleMask=Sprite.Create(tex,new Rect(0,0,n,n),new Vector2(.5f,.5f));
  }
  void CharacterSkillMedallion(Transform parent,CharacterDossier c,int i,Rect box)
  {
   var rim=Rect("铜边技能圆章",parent,box.x,box.y,box.width,box.height).gameObject.AddComponent<Image>();
   rim.sprite=CharacterCircle();rim.color=new Color(.50f,.32f,.15f);rim.raycastTarget=false;
   var mask=Rect("技能图案圆形裁切",rim.transform,2,2,box.width-4,box.height-4).gameObject.AddComponent<Image>();
   mask.sprite=CharacterCircle();mask.raycastTarget=false;mask.gameObject.AddComponent<Mask>().showMaskGraphic=false;
   CharacterArt(mask.transform,c,"Skill"+i,new Rect(-1,-1,box.width-2,box.height-2));
  }
  void CharacterTabStrip(Transform p,string[] tabs)
  {
   CharacterPaper(p,new Rect(0,127,444,49));
   CharacterRule(p,5,174,434);
   for(int i=0;i<tabs.Length;i++){
    int n=i;bool selected=i==characterTab;
    var tile=Rect(tabs[i],p,4+i*88,132,83,37).gameObject.AddComponent<ArchiveCharacterBezel>();
    tile.cut=selected?12:8;
    tile.upper=selected?new Color(.08f,.31f,.29f):new Color(.83f,.74f,.60f);
    tile.lower=selected?new Color(.035f,.16f,.16f):new Color(.74f,.64f,.48f);
    tile.edge=selected?new Color(.77f,.60f,.34f):new Color(.65f,.53f,.35f);
    tile.carved=selected;
    SetupApprovedButton(tile,()=>{characterTab=n;DrawCharacterDetails();});
    ApprovedText(tile.transform,"标签文字",tabs[i],new Rect(0,0,83,37),22,selected?approvedGold:approvedInk,false,TextAnchor.MiddleCenter).raycastTarget=false;
   }
  }
  Button CharacterButton(Transform p,string caption,Rect r,Action action,bool selected=false,bool enabled=true)
  {
   var plate=characterReference;
   var image=plate?ApprovedArt(p,caption,plate,r,selected?new Rect(1236,796,339,64):new Rect(1203,736,195,48),true,false,24,true):
    Panel(p,r.x,r.y,r.width,r.height,selected?characterJade:characterWood);
   if(image is ArchiveCarvedButtonImage carved)carved.ornate=true;
   if(plate){
    var patch=new Rect(r.width*.24f,r.height*.25f,r.width*.52f,r.height*.49f);
    ApprovedArt(image.transform,"原稿牌匾文字区",plate,patch,selected?new Rect(1270,810,60,35):new Rect(1231,749,34,22));
   }
   image.name=caption;
   var b=SetupApprovedButton(image,action,enabled);
   ApprovedText(image.transform,"按钮文字",caption,new Rect(3,0,r.width-6,r.height),20,approvedGold,false,TextAnchor.MiddleCenter).raycastTarget=false;
   return b;
  }
  Button CharacterPreviewButton(string caption,Rect box,Action action,bool selected=false,bool enabled=true)
  {
   var plaque=Rect(caption,characterPreview,box.x,box.y,box.width,box.height).gameObject.AddComponent<ArchiveCharacterBezel>();
   plaque.carved=true;
   plaque.cut=13;
   if(selected){plaque.upper=new Color(.13f,.39f,.36f);plaque.lower=new Color(.05f,.21f,.21f);}
   var button=SetupApprovedButton(plaque,action,enabled);
   ApprovedText(plaque.transform,"预览操作文字",caption,new Rect(6,0,box.width-12,box.height),21,approvedGold,false,TextAnchor.MiddleCenter).raycastTarget=false;
   return button;
  }
  void CharacterArt(Transform p,CharacterDossier c,string asset,Rect rect,bool crop=false,bool matte=false)
  {
   bool alternate=c.id=="PC2080_F06_V03";
   string path="CharacterArchive/"+(alternate?"PC2080_F06":c.id)+"/"+(alternate&&asset=="Portrait"?"PortraitV03":asset);
   bool onStage=matte&&!crop;
   var cutout=onStage?Resources.Load<Texture2D>(path+"Stage"):null;
   var tex=cutout?cutout:Resources.Load<Texture2D>(path);if(!tex)return;
   var im=Rect(asset,p,rect.x,rect.y,rect.width,rect.height).gameObject.AddComponent<RawImage>();im.texture=tex;im.raycastTarget=false;
   float aspect=(float)tex.width/tex.height,target=rect.width/rect.height;
   int coverIndex=Array.IndexOf(featured,c.id);
   if(crop){
    var framing=coverIndex>=0?coverCrops[coverIndex]:new Vector3(.50f,.185f,0);
    float h=Mathf.Min(framing.y,aspect/target),w=target*h/aspect;
    im.uvRect=new Rect(Mathf.Clamp(framing.x-w*.5f,0,1-w),1-h-framing.z,w,h);
   }
   else if(aspect>target){float h=rect.width/aspect;im.rectTransform.sizeDelta=new Vector2(rect.width,h);im.rectTransform.anchoredPosition=new Vector2(rect.x,-rect.y-(rect.height-h)*.5f);}
   else {float w=rect.height*aspect;im.rectTransform.sizeDelta=new Vector2(w,rect.height);im.rectTransform.anchoredPosition=new Vector2(rect.x+(rect.width-w)*.5f,-rect.y);}
   // These five archive photos already have graded charcoal backgrounds; retaining
   // the original photograph avoids keying away dark hair or metallic shadows.
   bool charcoalSource=coverIndex>=0&&c.id!="PCF_X05";
   if(matte&&crop&&c.id=="PCF_X05"){
    if(!characterThumbMatte){var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");if(shader){characterThumbMatte=new Material(shader);characterThumbMatte.SetFloat("_Thumbnail",1);}}
    if(characterThumbMatte)im.material=characterThumbMatte;
   }else if(onStage){
    if(!cutout){
     if(!characterPortraitMasks.TryGetValue(tex,out var material)){
      var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");
      if(shader){material=new Material(shader);material.SetFloat("_Thumbnail",7);material.SetTexture("_StageMask",ArchivePortraitStage.CreateMask(tex,c.id));characterPortraitMasks.Add(tex,material);}
     }
     if(material)im.material=material;
    }
   }else if(matte&&!charcoalSource){if(!characterMatte){var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");if(shader)characterMatte=new Material(shader);}if(characterMatte)im.material=characterMatte;}
   if(asset.StartsWith("Gear",StringComparison.Ordinal)){
    if(!characterGearPaper){var shader=Resources.Load<Shader>("CharacterArchive/GearPaper");if(shader)characterGearPaper=new Material(shader);}
    if(characterGearPaper)im.material=characterGearPaper;
   }
  }
  void DrawCharacterGrid()
  {
   ClearCharacterSection(characterGrid);
   CharacterPaper(characterGrid,new Rect(-8,0,462,535)).raycastTarget=false;
   string[] filters={"全部","当前接入","仅预览"};
   for(int i=0;i<3;i++){int n=i;CharacterButton(characterGrid,filters[i],new Rect(15+i*145,3,136,38),()=>{characterFilter=n;characterPage=0;DrawCharacterGrid();},i==characterFilter);}
   string query=characterSearch.Trim();
   var matches=OrderedCharacterRoster().Where(c=>(characterFilter==0||(c.id==CurrentChapterActor)==(characterFilter==1))&&(query.Length==0||(c.name+" "+c.group+" "+c.position+" "+c.id).IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0)).ToArray();
   int pages=Mathf.Max(1,(matches.Length+5)/6);characterPage=Mathf.Clamp(characterPage,0,pages-1);
   int count=Mathf.Min(6,matches.Length-characterPage*6);
   for(int i=0;i<count;i++){
    var c=matches[characterPage*6+i];int x=4+i%3*151,y=58+i/3*229;
    var card=Rect(c.name,characterGrid,x,y,137,211).gameObject.AddComponent<ArchiveCharacterBezel>();card.cut=8;
    card.edge=c.id==characterId?new Color(.92f,.74f,.43f):new Color(.67f,.50f,.27f);
    card.upper=new Color(.16f,.15f,.14f);card.lower=characterBlack;
    if(!DrawReferencePortrait(card.transform,c,new Rect(4,4,129,203))){
     CharacterArt(card.transform,c,"Portrait",new Rect(5,5,127,163),true,true);
     ApprovedText(card.transform,"角色名",c.name,new Rect(3,171,131,36),21,approvedGold,true,TextAnchor.MiddleCenter);
    }
    DrawCharacterCardFrame(card.transform,c.id==characterId);
    SetupApprovedButton(card,()=>{characterId=c.id;characterReferenceView=false;DrawCharacterGrid();DrawCharacterDetails();});
   }
   if(matches.Length==0)ApprovedText(characterGrid,"无搜索结果","没有符合条件的角色",new Rect(10,166,434,70),26,approvedInk,false,TextAnchor.MiddleCenter);
   CharacterButton(characterGrid,"上一页",new Rect(5,512,114,32),()=>{characterPage--;DrawCharacterGrid();},false,characterPage>0);
   ApprovedText(characterGrid,"页码",$"{characterPage+1} / {pages} · {matches.Length} 款",new Rect(120,512,213,32),20,approvedInk,false,TextAnchor.MiddleCenter);
   CharacterButton(characterGrid,"下一页",new Rect(335,512,114,32),()=>{characterPage++;DrawCharacterGrid();},false,characterPage+1<pages);
  }
  System.Collections.Generic.IEnumerable<CharacterDossier> OrderedCharacterRoster()
  {return characterRoster.OrderBy(c=>{int rank=Array.IndexOf(featured,c.id);return rank<0?featured.Length:rank;});}
  internal (string id,string name)[] CharacterArchiveReviewRoster()
  {return OrderedCharacterRoster().Select(c=>(c.id,c.name)).ToArray();}
  internal string CharacterArchiveReviewSelection=>characterId;
  internal int CharacterArchiveReviewTab=>characterTab;
  void DrawCharacterCardFrame(Transform parent,bool selected)
  {
   if(!characterReference)return;
   if(!characterCopperFrame){
    var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");if(!shader)return;
    characterCopperFrame=new Material(shader);characterCopperFrame.SetFloat("_Thumbnail",4);
    characterCopperFrame.SetVector("_FrameCrop",new Vector4(210f/1672,(941f-456)/941,136f/1672,212f/941));
   }
   float gutter=0;
   var bounds=((RectTransform)parent).rect;
   var frame=Rect(selected?"金箔选中雕花边框":"铜金雕花边框",parent,-gutter,-gutter,bounds.width+gutter*2,bounds.height+gutter*2).gameObject.AddComponent<RawImage>();
   frame.texture=characterReference;frame.material=characterCopperFrame;frame.raycastTarget=false;
   if(selected){var mark=Rect("选中金箔角饰",parent,0,0,bounds.width,bounds.height).gameObject.AddComponent<ArchiveFocusAccent>();mark.raycastTarget=false;}
  }
  void DrawCharacterDetails()
  {
   ClearCharacterSection(characterDetails);ClearCharacterSection(characterPreview);
   var c=characterRoster.FirstOrDefault(r=>r.id==characterId)??characterRoster[0];
   bool connected=c.id==CurrentChapterActor;
   if(!connected||characterReferenceView){
    if(characterCleanStage){
     if(!characterStageBlend){var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");if(shader){characterStageBlend=new Material(shader);characterStageBlend.SetFloat("_Thumbnail",3);}}
     if(characterStageBlend){
      var stage=Rect("无人雨夜档案馆",characterPreview,-550,0,1672,941).gameObject.AddComponent<RawImage>();
      stage.texture=characterCleanStage;stage.material=characterStageBlend;stage.raycastTarget=false;
      CharacterArt(characterPreview,c,"Portrait",new Rect(7,19,581,847),false,true);
     }
    }
   }
   if(characterCleanStage){
    if(!characterStageFloor){var shader=Resources.Load<Shader>("CharacterArchive/PortraitMatte");if(shader){characterStageFloor=new Material(shader);characterStageFloor.SetFloat("_Thumbnail",6);}}
    if(characterStageFloor){
     var floor=Rect("连续展台地板",characterPreview,-550,0,1672,941).gameObject.AddComponent<RawImage>();
     floor.texture=characterCleanStage;floor.material=characterStageFloor;floor.raycastTarget=false;
    }
   }
   CharacterPreviewButton("原画",new Rect(76,873,126,40),()=>{characterReferenceView=false;DrawCharacterDetails();},connected&&!characterReferenceView,connected);
   CharacterPreviewButton("参考图",new Rect(218,873,146,40),()=>{characterReferenceView=true;DrawCharacterDetails();},!connected||characterReferenceView);
   CharacterPreviewButton("重置预览",new Rect(380,873,132,40),()=>{characterReferenceView=false;DrawCharacterDetails();});
   var panel=characterDetails;
   CharacterPaper(panel,new Rect(0,174,444,494)).raycastTarget=false;
   if(!connected){
    CharacterPaper(panel,new Rect(5,8,257,79)).raycastTarget=false;
    ApprovedText(panel,"角色名称",c.name,new Rect(14,8,414,62),47,approvedInk,true);
    CharacterPaper(panel,new Rect(9,85,275,27)).raycastTarget=false;
    ApprovedText(panel,"角色组别",c.group+" · "+c.position,new Rect(17,76,412,33),21,approvedInk);
   }
   string[] tabs={"概览","技能","配装","外观","故事"};
   CharacterTabStrip(panel,tabs);
   if(characterTab==0){
    var firstSentence=c.story.Split('。')[0]+"。";
    CharacterCopy(panel,"人物背景",firstSentence,179,72);
    CharacterCopy(panel,"定位 · "+c.position,c.overview,252,74);
    CharacterRule(panel,14,331,416);
    ApprovedText(panel,"主动技能","主动技能",new Rect(8,339,184,31),23,approvedInk,true);
    ApprovedText(panel,"被动技能","被动技能",new Rect(243,339,182,31),23,approvedInk,true);
    for(int i=0;i<4;i++)CharacterSkillMedallion(panel,c,i,new Rect(new[]{6,109,239,342}[i],374,90,90));
    CharacterRule(panel,14,477,416);
    ApprovedText(panel,"配装预览标题","武器配置",new Rect(10,485,411,31),23,approvedInk,true);
    CharacterGearSlot(panel,c,0,new Rect(6,525,210,82),false);
    CharacterGearSlot(panel,c,1,new Rect(226,525,210,82),false);
    CharacterButton(panel,"查看技能",new Rect(14,622,197,43),()=>{characterTab=1;DrawCharacterDetails();});
    CharacterButton(panel,"查看配装",new Rect(233,622,197,43),()=>{characterTab=2;DrawCharacterDetails();});
   }else if(characterTab==1){
    for(int i=0;i<4;i++){
     string skill=i<2?c.active[i]:c.passive[i-2];int y=184+i*119;
     CharacterSkillMedallion(panel,c,i,new Rect(10,y+12,75,75));
     int split=skill.IndexOf('：');string title=split<0?skill:skill.Substring(0,split);string description=split<0?"":skill.Substring(split+1);
     ApprovedText(panel,"技能名称"+i,(i<2?"主动 · ":"被动 · ")+title,new Rect(96,y+5,335,32),24,approvedInk,true);
     var copy=ApprovedText(panel,"技能说明"+i,description,new Rect(96,y+40,335,64),20,approvedInk,false,TextAnchor.UpperLeft);
     copy.resizeTextForBestFit=true;copy.resizeTextMinSize=16;copy.resizeTextMaxSize=20;
     if(i<3)CharacterRule(panel,14,y+111,416);
    }
   }else if(characterTab==2){
    for(int i=0;i<2;i++){
     int y=190+i*199;CharacterGearSlot(panel,c,i,new Rect(8,y,427,182),true);
    }
    CharacterButton(panel,"打开武器库",new Rect(91,621,262,42),()=>Show("armory"));
   }else if(characterTab==3){
    DrawCharacterAppearance(panel,c);
   }else{
    DrawCharacterStory(panel,c);
   }
   var note=characterTab==1?"专属技能提案 · 尚未启用":connected?"当前出战 · 绯月梅妃":"仅预览 · 尚未接入出战";
   var badge=new Rect(47,680,342,62);
   if(characterReference){
    // Use the original CTA art as a status plate; replace the baked action wording.
    ApprovedArt(panel,"原稿底部牌匾",characterReference,badge,new Rect(1234,796,342,62));
    ApprovedArt(panel,"状态文字底纹",characterReference,new Rect(109,693,223,34),new Rect(1266,810,70,34));
    ApprovedText(panel,"出战状态",note,badge,22,approvedGold,false,TextAnchor.MiddleCenter);
   }else CharacterButton(panel,note,badge,()=>{},connected,false);
  }
  void DrawCharacterAppearance(Transform panel,CharacterDossier c)
  {
   ApprovedText(panel,"外观标题","外观图鉴",new Rect(15,185,258,46),31,approvedInk,true);
   ApprovedText(panel,"外观说明","预览不改变属性",new Rect(268,193,160,30),18,approvedInk,false,TextAnchor.MiddleRight);
   CharacterRule(panel,16,237,412);
   var looks=c.id.StartsWith("PC2080_F06",StringComparison.Ordinal)
    ?characterRoster.Where(r=>r.id=="PC2080_F06"||r.id=="PC2080_F06_V03").ToArray():new[]{c};
   for(int i=0;i<looks.Length;i++){
    var look=looks[i];bool current=look.id==c.id;
    var card=Rect("外观："+look.name,panel,23+i*205,254,190,221).gameObject.AddComponent<ArchiveCharacterBezel>();
    card.cut=8;card.edge=current?new Color(.92f,.74f,.43f):new Color(.68f,.51f,.30f);
    CharacterArt(card.transform,look,"Portrait",new Rect(5,5,180,162),true,true);
    DrawCharacterCardFrame(card.transform,current);
    ApprovedText(card.transform,"外观名称",looks.Length>1?look.name:"归档外观",new Rect(8,170,174,28),22,approvedGold,false,TextAnchor.MiddleCenter).raycastTarget=false;
    ApprovedText(card.transform,"预览状态",current?"当前预览":"点击预览",new Rect(8,195,174,20),16,approvedGold,false,TextAnchor.MiddleCenter).raycastTarget=false;
    if(looks.Length>1)SetupApprovedButton(card,()=>{characterId=look.id;characterReferenceView=false;DrawCharacterGrid();DrawCharacterDetails();});
    else card.raycastTarget=false;
   }
   if(looks.Length==1){
    ApprovedText(panel,"外观档名",c.name,new Rect(238,263,179,44),24,approvedInk,true);
    CharacterRule(panel,238,313,178);
    var type=ApprovedText(panel,"外观归类",c.group,new Rect(238,325,179,63),20,approvedInk,false,TextAnchor.UpperLeft);
    type.resizeTextForBestFit=true;type.resizeTextMinSize=17;type.resizeTextMaxSize=20;
    ApprovedText(panel,"外观数量","已归档外观  1 款",new Rect(238,398,179,34),18,approvedInk);
   }
   string details=looks.Length>1?(c.look??"").Replace("；v03","；\nv03"):c.look;
   CharacterCopy(panel,"造型细节",details,492,111);
   CharacterRule(panel,16,611,412);
   ApprovedText(panel,"动画归档",c.clips>0?$"动画归档  {c.clips} 段 · 暂不支持播放":"暂无动画归档",new Rect(16,622,412,33),19,approvedInk);
  }
  void DrawCharacterStory(Transform panel,CharacterDossier c)
  {
   ApprovedText(panel,"人物故事标题","人物纪事",new Rect(15,185,261,49),31,approvedInk,true);
   ApprovedText(panel,"故事来源","剧情工作稿",new Rect(270,195,157,31),18,approvedInk,false,TextAnchor.MiddleRight);
   CharacterRule(panel,16,238,412);
   var sentences=(c.story??"").Split(new[]{'。'},StringSplitOptions.RemoveEmptyEntries);
   int count=Mathf.Min(3,sentences.Length);
   if(count==0){ApprovedText(panel,"故事未归档","暂无人物纪事",new Rect(17,268,407,40),24,approvedInk);return;}
   if(count>1)Panel(panel,38,280,1,126*(count-1),new Color(.45f,.34f,.19f,.65f)).raycastTarget=false;
   for(int i=0;i<count;i++){
    int y=261+i*126;
    var marker=Rect("纪事页码",panel,20,y,37,37).gameObject.AddComponent<Image>();
    marker.sprite=CharacterCircle();marker.color=characterJade;marker.raycastTarget=false;
    ApprovedText(marker.transform,"页码",(i+1).ToString("00"),new Rect(0,0,37,37),18,approvedGold,false,TextAnchor.MiddleCenter);
    string paragraph=(i==count-1?string.Join("。",sentences.Skip(i)):sentences[i])+"。";
    var text=ApprovedText(panel,"纪事正文",paragraph,new Rect(75,y+3,345,103),24,approvedInk,false,TextAnchor.UpperLeft);
    text.resizeTextForBestFit=true;text.resizeTextMinSize=17;text.resizeTextMaxSize=24;
    if(i<count-1)CharacterRule(panel,75,y+110,345);
   }
  }
  void CharacterGearSlot(Transform p,CharacterDossier c,int i,Rect box,bool details)
  {
   var slot=Rect("统一纸底武器槽",p,box.x,box.y,box.width,box.height).gameObject.AddComponent<ArchiveCharacterBezel>();
   slot.upper=new Color(.76f,.68f,.56f);slot.lower=new Color(.70f,.61f,.49f);slot.edge=new Color(.59f,.47f,.32f);slot.cut=7;slot.raycastTarget=false;
   string label=i==0?"近战":"远程／工具";
   if(details)label+=" · "+(i==0?c.melee:c.ranged);
   ApprovedText(slot.transform,"武器槽名称",label,new Rect(12,4,box.width-24,28),details?21:18,approvedInk,true);
   CharacterArt(slot.transform,c,"Gear"+i,new Rect(10,29,box.width-20,box.height-33));
  }
  void CharacterCopy(Transform p,string title,string value,int y,int h)
  {
   ApprovedText(p,title,title,new Rect(16,y,411,31),23,approvedInk,true);
   var t=ApprovedText(p,title+"正文",value,new Rect(16,y+35,411,h-35),24,approvedInk,false,TextAnchor.UpperLeft);
   t.resizeTextForBestFit=true;t.resizeTextMinSize=18;t.resizeTextMaxSize=24;
  }
 }
}
