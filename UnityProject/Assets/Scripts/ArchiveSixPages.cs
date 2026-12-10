using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 [Serializable] public class SixEntry {public string id,name,kind,owner,img,era,chapters,info,worldId;public int[] parts;}
 [Serializable] public class SixWorld {public string id,name;}
 [Serializable] public class SixCatalog {public SixWorld[] worlds;public SixEntry[] roles,skills,weapons,guards,songs;}
 SixCatalog six;int sixEra=8,sixPageIndex,sixSelected,sixSong,sixCategory,sixSlot,sixRecordTab;string sixQuery="",sixLastPage="";
 List<SixEntry> sixVisible=new List<SixEntry>();
 readonly Dictionary<string,Texture2D> sixTextures=new Dictionary<string,Texture2D>();
 Texture2D SixTexture(string path){
  if(string.IsNullOrEmpty(path))return null;
  Texture2D t;
  if(!sixTextures.TryGetValue(path,out t)){
   t=Resources.Load<Texture2D>(path);
   // Completed views can be delivered as loose PNGs without regenerating the
   // world's enormous asset bundles. Only validated guard-view basenames load.
   const string prefix="ArchiveSixPages/cards/guardViews/";
   if(!t&&path.StartsWith(prefix,StringComparison.Ordinal)){
    string id=path.Substring(prefix.Length);
    if(System.Text.RegularExpressions.Regex.IsMatch(id,@"^E0[1-9]_NPC0[1-9]_(front|back|left|right)$")){
     string file=System.IO.Path.Combine(Application.streamingAssetsPath,"GuardAtlasViews",id+".png");
     try{
      if(System.IO.File.Exists(file)&&new System.IO.FileInfo(file).Length<32*1024*1024){
       var png=new Texture2D(2,2,TextureFormat.RGBA32,false);
       if(png.LoadImage(System.IO.File.ReadAllBytes(file),true)){
        png.name=id;png.wrapMode=TextureWrapMode.Clamp;t=png;
       }else Destroy(png);
      }
     }catch(System.IO.IOException e){Debug.LogWarning("Guard view unavailable: "+id+" "+e.Message);}
    }
   }
   sixTextures[path]=t;
  }
  return t;
 }
 bool BuildSixPage(string page){
  if(!new[]{"collection","progress","armory","skills","bestiary","shop"}.Contains(page))return false;
  if(six==null){var data=Resources.Load<TextAsset>("ArchiveSixPages/catalog");if(!data)return false;six=JsonUtility.FromJson<SixCatalog>(data.text);}
  if(sixLastPage!=page){sixLastPage=page;sixPageIndex=0;sixQuery="";sixSelected=page=="armory"?2:page=="skills"?4:0;sixCategory=page=="shop"?2:0;}
  foreach(var s in craftSprites)Destroy(s);craftSprites.Clear();craftModal=null;
  craftAtlas=SixTexture("ArchiveSixPages/"+page);
  if(!craftAtlas)return false;
  craftRoot=Rect("六页原稿交互_V3",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672,900f/941,1);
  var pieces=new List<CraftPart>();
  Action<string,Rect,Action> add=(id,r,a)=>pieces.Add(new CraftPart(id,r,a));
  add("返回大厅",CR(1440,20,214,66),()=>Show(PageReturn));
  if(page=="collection")for(int i=0;i<9;i++){int n=i;add("时代"+i,CR(74,287+i*47,300,46),()=>{sixEra=n;Show(page);});}
  if(page=="bestiary")for(int i=0;i<9;i++){int n=i;add("时代"+i,CR(57+i*79,150,77,52),()=>{sixEra=n;sixPageIndex=0;sixSelected=0;Show(page);});}
  if(page=="shop")for(int i=0;i<3;i++){int n=i;add("商城类别"+i,CR(140+i*300,189,255,52),()=>{sixCategory=n;sixPageIndex=0;sixSelected=0;Show(page);});}
  if(page=="skills"){
   for(int i=0;i<3;i++){int n=i;add("技能类别"+i,CR(225+i*158,194,155,48),()=>{sixCategory=n;sixPageIndex=0;sixSelected=0;Show(page);});}
   add("所属角色筛选",CR(690,195,186,46),()=>SixOwnerDialog());
  }
  if(page=="progress")for(int i=0;i<3;i++){int n=i;add("记录页签"+i,CR(406+i*297,623,275,48),()=>{sixRecordTab=n;Show(page);});}
  // Separate decorative fragments and visible controls, not a full-screen screenshot with hotspots.
  var remainder=new List<Rect>{CR(0,0,1672,941)};
  foreach(var piece in pieces)remainder=CraftSubtract(remainder,piece.box);
  foreach(var r in remainder)CraftArt(craftRoot,"原稿装饰",r,r);
  foreach(var piece in pieces){
   var im=CraftArt(craftRoot,piece.id,piece.box,piece.box,true);
   var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;var colors=b.colors;colors.selectedColor=Color.white;b.colors=colors;b.onClick.AddListener(()=>{SettingsSound();piece.action();});
  }
  if(page=="collection")SixCollection();
  else if(page=="progress")SixProgress();
  else SixDirectory(page);
  return true;
 }
 void SixPaper(Rect r){
  ApprovedArt(craftRoot,"连续底纸",ApprovedTexture("Profile",true),r,CR(950,360,200,40));
 }
 Text SixText(string value,Rect r,int size=21,bool gold=false){var t=CraftText(craftRoot,value,r.x,r.y,r.width,r.height,size,gold?craftGold:craftInk);if(!catalogTypeface)catalogTypeface=Font.CreateDynamicFontFromOSFont(new[]{"KaiTi","STKaiti","SimSun"},28);t.font=catalogTypeface;return t;}
 void SixButton(string id,string value,Rect r,Action action,bool enabled=true){
  var im=ApprovedArt(craftRoot,id,ApprovedTexture("Profile",true),r,CR(1116,716,263,66),true,true,15,true);var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.interactable=enabled;b.navigation=new Navigation{mode=Navigation.Mode.None};
  var colors=b.colors;colors.selectedColor=Color.white;colors.disabledColor=new Color(.65f,.65f,.65f);b.colors=colors;
  // Text-free skin: captions remain real text, with no labels baked beneath them.
  var text=CraftText(im.transform,value,10,0,r.width-20,r.height,Mathf.Min(22,(int)(r.height*.46f)),craftGold);text.font=catalogTypeface?catalogTypeface:bodyFont;text.alignment=TextAnchor.MiddleCenter;
  b.onClick.AddListener(()=>{SettingsSound();action();});
 }
 void SixArt(SixEntry x,Rect r){
  var texture=SixTexture(x.img);if(!texture)return;
  bool round=Page=="skills"&&r.height<200;
  if(round){
   float size=Mathf.Min(r.width,r.height);r=CR(r.center.x-size/2,r.center.y-size/2,size,size);
   var ring=Panel(craftRoot,r.x-3,r.y-3,r.width+6,r.height+6,craftGold);((ArchiveRoundedImage)ring).radius=1000;ring.raycastTarget=false;
  }
  var im=Rect("设计图_"+x.id,craftRoot,r.x,r.y,r.width,r.height).gameObject.AddComponent<RawImage>();im.texture=texture;im.raycastTarget=false;
  var fit=im.gameObject.AddComponent<AspectRatioFitter>();fit.aspectMode=AspectRatioFitter.AspectMode.FitInParent;fit.aspectRatio=(float)texture.width/texture.height;
  // Fit inside a dedicated parent so AspectRatioFitter never resizes the whole page.
  var holder=Rect("图片容器",craftRoot,r.x,r.y,r.width,r.height);im.transform.SetParent(holder,false);im.rectTransform.anchoredPosition=Vector2.zero;
  im.rectTransform.pivot=new Vector2(.5f,.5f);
  if(round){var mask=holder.gameObject.AddComponent<ArchiveRoundedImage>();mask.radius=1000;mask.raycastTarget=false;holder.gameObject.AddComponent<Mask>().showMaskGraphic=false;}
  if(round){float ratio=(float)texture.width/texture.height;fit.aspectRatio=1;if(ratio>1)im.uvRect=new Rect((1-1/ratio)/2,0,1/ratio,1);else im.uvRect=new Rect(0,(1-ratio)/2,1,ratio);}
 }
 void SixFrame(Rect dst,Rect src){
  const float edge=12;
  foreach(int row in new[]{0,1,2})foreach(int col in new[]{0,1,2}){
   if(row==1&&col==1)continue;
   float sx=col==0?src.x:col==1?src.x+edge:src.xMax-edge;
   float sy=row==0?src.y:row==1?src.y+edge:src.yMax-edge;
   float sw=col==1?src.width-edge*2:edge,sh=row==1?src.height-edge*2:edge;
   float dx=col==0?dst.x:col==1?dst.x+edge:dst.xMax-edge;
   float dy=row==0?dst.y:row==1?dst.y+edge:dst.yMax-edge;
   CraftArt(craftRoot,"原稿卡片铜框",CR(dx,dy,col==1?dst.width-edge*2:edge,row==1?dst.height-edge*2:edge),CR(sx,sy,sw,sh));
  }
 }
 bool SixFragment(int chapter){string id=six.worlds[sixEra].id+"-"+chapter.ToString("00")+"-MAIN";return Ledger.HasFragment(id)||Ledger.HasFragment("FRAGMENT-"+id);}
 void SixCollection(){
  for(int i=0;i<9;i++){
   SixPaper(CR(110,297+i*47,231,31));SixText((i==sixEra?"当前 · ":"")+six.worlds[i].name,CR(119,300+i*47,220,28),23);
  }
  SixPaper(CR(460,209,710,130));SixText(six.worlds[sixEra].name+" · 三首歌曲",CR(471,216,650,50),37);
  SixText("每首由三个主片段组成 · 录音撤离后归档",CR(472,280,690,40),23);
  for(int song=0;song<3;song++){
   int current=song;
   SixButton("选择曲目"+song,"第"+(song+1)+"首",CR(510,397+song*115,134,58),()=>{sixSong=current;Show("collection");});
   for(int part=0;part<3;part++){
    int chapter=song*3+part+1;
    var token=CraftArt(craftRoot,"主片段"+chapter,CR(682+part*156,378+song*115,94,94),CR(682+part*156,378+song*115,94,94),true);
    var captureChapter=chapter;token.gameObject.AddComponent<Button>().onClick.AddListener(()=>CraftSource(six.worlds[sixEra].id+"-"+captureChapter.ToString("00")));
    if(SixFragment(chapter))SixText("已归档",CR(682+part*156,438+song*115,100,28),18);
   }
  }
  SixPaper(CR(1248,304,353,395));SixText("第"+(sixSong+1)+"首 · 片段来源",CR(1258,313,337,41),25);
  int count=0;for(int i=0;i<3;i++){int n=sixSong*3+i+1;bool found=SixFragment(n);if(found)count++;SixText("片段"+(i+1)+"：第"+n+"章 · "+(found?"已归档":"缺失"),CR(1258,365+i*47,334,40),22);}
  SixText(count+"/3 主片段\n"+(count==3?"片段已齐 · 正式音源待制作":"集齐本曲三个片段后合成"),CR(1258,546,333,92),22);
  SixButton("试听归档","暂无正式片段音源",CR(275,779,194,50),()=>{},false);
  SixButton("测试合奏","播放器测试",CR(703,779,195,50),CraftStemPreview);
  SixButton("合成歌曲","正式音源待制作",CR(1136,779,185,50),()=>{},false);
  SixButton("收藏来源","查看来源",CR(1346,779,166,50),()=>CraftSource(six.worlds[sixEra].id+"-"+(sixSong*3+1).ToString("00")));
 }
 void SixProgress(){
  SixPaper(CR(480,218,308,187));SixText(string.IsNullOrEmpty(profile)?"访客档案":profile,CR(488,220,295,39),26);
  SixText("等级   "+Ledger.Level+"\n经验   "+Ledger.LevelXP+" / "+Ledger.NextLevelXP+"\n金币   "+Ledger.Coins,CR(491,265,295,136),27);
  var fill=Panel(craftRoot,327,464,441*Mathf.Clamp01((float)Ledger.LevelXP/Ledger.NextLevelXP),9,craftJade);fill.raycastTarget=false;
  for(int era=0;era<9;era++){int n=era;SixButton("时代通行"+era,six.worlds[era].name+" · "+(era==0||Ledger.WorldComplete(six.worlds[era-1].id)?"已开放":"歌曲未齐"),CR(894+era%3*222,227+era/3*119,193,42),()=>{sixEra=n;CraftDetails(six.worlds[n].name+" · 时代通行",CraftPassage());});}
  SixPaper(CR(212,694,1281,132));
  string body;
  if(sixRecordTab==2)body=Ledger.RewardHistory.Length==0?"暂无奖励记录":string.Join("    ",Ledger.RewardHistory.Reverse().Take(4).Select(x=>"经验 +"+x.reward.xp+" · 金币 +"+x.reward.coins));
  else body=Ledger.Records.Length==0?"暂无通关记录":string.Join("    ",Ledger.Records.Take(5).Select(x=>x.id+" · "+(sixRecordTab==0?x.bestStars+"星":x.clears+"次")));
  SixText(body,CR(235,726,1220,83),25);
  SixButton("全部记录","查看全部记录",CR(1270,802,220,38),()=>CraftDetails("档案记录",CraftRecords()));
 }
 string sixOwner="";
 void SixOwnerDialog(){
  CraftDetails("所属角色筛选","选择角色后查看该角色的技能。");
  foreach(var scroll in craftModal.GetComponentsInChildren<ScrollRect>())scroll.gameObject.SetActive(false);
  for(int i=-1;i<six.roles.Length;i++){int n=i;var r=CR(467+(i+1)%4*177,267+(i+1)/4*51,166,44);CraftControl(craftModal,"角色筛选"+i,i<0?"全部角色":six.roles[i].name,r,()=>{sixOwner=n<0?"":six.roles[n].name;sixPageIndex=0;sixSelected=0;Show("skills");});}
 }
 List<SixEntry> SixEntries(string page){
  IEnumerable<SixEntry> entries;
  if(page=="bestiary")entries=six.guards.Where(x=>x.era==six.worlds[sixEra].id);
  else if(page=="armory")entries=six.weapons;
  else if(page=="skills")entries=six.skills.Where(x=>(sixCategory==0||x.kind==(sixCategory==1?"主动技能":"被动技能"))&&(sixOwner==""||x.owner==sixOwner));
  else entries=sixCategory==0?six.roles:sixCategory==1?six.skills:six.weapons;
  if(page=="shop"&&sixCategory==2)entries=new[]{new SixEntry{id="recorder_head",name="精密拾音头",kind="装备"},new SixEntry{id="quiet_boots",name="隔振靴",kind="装备"},new SixEntry{id="pulse_coil",name="脉冲线圈",kind="装备"},new SixEntry{id="medkit",name="医疗包",kind="消耗品"}}.Concat(entries);
  if(page=="skills"&&sixCategory!=2&&sixOwner=="")entries=catalogSkillIds.Select((id,i)=>new SixEntry{id=id,name=catalogSkillNames[i],kind="已实装技能",info=SixSkillDescription(i),img="ArchiveUI/V61_"+new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo"}[i]+"Concept"}).Concat(entries);
  if(page=="armory")entries=ArchiveLoadout.Ids.Select((id,i)=>new SixEntry{id=id,name=ArchiveLoadout.Name(id),kind="已实装武器",img="ArchiveUI/V60_"+new[]{"Fists","Dagger","Blade","Projector"}[i]+"Concept"}).Concat(entries);
  if(sixQuery.Length>0)entries=entries.Where(x=>(x.name+" "+x.owner+" "+x.id).IndexOf(sixQuery,StringComparison.OrdinalIgnoreCase)>=0);
  return entries.ToList();
 }
 string SixSkillDescription(int index){int old=catalogSkill;catalogSkill=index;string value=CatalogSkillInfo();catalogSkill=old;return value;}
 void SixDirectory(string page){
  var all=SixEntries(page);int columns=page=="bestiary"?3:4,per=columns*3,total=Mathf.Max(1,(all.Count+per-1)/per);
  sixPageIndex=Mathf.Clamp(sixPageIndex,0,total-1);sixSelected=Mathf.Clamp(sixSelected,0,Mathf.Max(0,all.Count-1));
  sixVisible=all.Skip(sixPageIndex*per).Take(per).ToList();
  Rect grid=page=="bestiary"?CR(50,224,724,586):page=="skills"?CR(224,255,659,423):page=="armory"?CR(61,215,937,461):CR(49,329,996,450);
  bool dark=page=="armory";float cw=grid.width/columns,ch=grid.height/3;
  // One visible skin per card. The directory is rebuilt from catalog data on every filter/page change.
  for(int i=0;i<per;i++){
   int absolute=sixPageIndex*per+i;var r=CR(grid.x+i%columns*cw+3,grid.y+i/columns*ch+3,cw-8,ch-8);
   var bg=Panel(craftRoot,r.x,r.y,r.width,r.height,dark?new Color(.08f,.055f,.025f):new Color(.89f,.81f,.65f));bg.raycastTarget=false;
   Rect frame=page=="armory"?CR(308,215,228,154):page=="shop"?CR(48,328,255,143):page=="bestiary"?CR(300,223,231,185):CR(222,259,139,137);
   if(page!="skills")SixFrame(r,frame);
   if(i>=sixVisible.Count)continue;
   var x=sixVisible[i];bool selected=sixSelected==absolute;
   if(!string.IsNullOrEmpty(x.img))SixArt(x,CR(r.x+7,r.y+5,r.width-14,r.height-42));
   else SixText(x.name,CR(r.x+10,r.y+18,r.width-20,r.height-55),22,dark);
   SixButton("条目"+i,x.name,CR(r.x+2,r.yMax-39,r.width-4,37),()=>{sixSelected=absolute;Show(page);});
   if(selected){var outline=Panel(craftRoot,r.x+3,r.y+3,r.width-6,2,craftJade);outline.raycastTarget=false;}
  }
  float py=page=="skills"?688:page=="bestiary"?817:page=="armory"?687:807;
  var strip=Panel(craftRoot,grid.x,py-2,grid.width,44,page=="skills"?new Color(.86f,.76f,.59f):new Color(.075f,.052f,.027f));strip.raycastTarget=false;
  SixButton("上一页","上一页",CR(grid.x+grid.width*.23f,py,155,36),()=>{sixPageIndex--;Show(page);},sixPageIndex>0);
  SixButton("下一页","下一页",CR(grid.x+grid.width*.64f,py,155,36),()=>{sixPageIndex++;Show(page);},sixPageIndex+1<total);
  SixText((sixPageIndex+1)+" / "+total+" · "+all.Count+"项",CR(grid.x+grid.width*.42f,py+3,180,30),19,dark||page=="shop"||page=="bestiary");
  if(page=="bestiary")for(int i=0;i<9;i++)SixButton("时代筛选"+i,six.worlds[i].name,CR(57+i*79,150,77,52),()=>{sixEra=i;},false);
  // Rebind the era controls with correctly captured indices.
  if(page=="bestiary")for(int i=0;i<9;i++){int n=i;var tr=craftRoot.Find("时代筛选"+i);var b=tr.GetComponent<Button>();b.interactable=true;b.onClick.RemoveAllListeners();b.onClick.AddListener(()=>{sixEra=n;sixSelected=0;sixPageIndex=0;Show(page);});}
  Rect sr=page=="armory"?CR(76,158,460,32):page=="shop"?CR(80,263,353,34):page=="bestiary"?CR(52,110,490,28):CR(226,738,590,28);
  var field=Panel(craftRoot,sr.x,sr.y,sr.width,sr.height,new Color(.11f,.085f,.045f));var input=field.gameObject.AddComponent<InputField>();
  input.textComponent=CraftText(field.transform,"",5,0,sr.width-10,sr.height,18,craftGold);
  input.placeholder=CraftText(field.transform,"搜索名称 / 所属角色",5,0,sr.width-10,sr.height,18,craftGold);input.SetTextWithoutNotify(sixQuery);
  input.onEndEdit.AddListener(v=>{sixQuery=v;sixPageIndex=0;sixSelected=0;Show(page);});
  if(all.Count>0)SixEntryDetails(page,all[sixSelected]);else{SixPaper(CR(1100,250,470,390));SixText("没有符合筛选条件的条目",CR(1110,270,450,75),29);}
 }
 void SixEntryDetails(string page,SixEntry x){
  Rect box=page=="skills"?CR(949,211,576,455):page=="bestiary"?CR(1110,138,503,701):page=="armory"?CR(1076,168,523,530):CR(1110,143,503,648);
  SixPaper(box);SixText(x.name,CR(box.x+12,box.y+9,box.width-25,58),37);
  bool image=!string.IsNullOrEmpty(x.img)&&page!="skills"&&page!="bestiary";
  if(image)SixArt(x,CR(box.x+20,box.y+70,box.width-40,205));
  string content=x.info;
  if(page=="bestiary")content=x.kind+"\n"+x.chapters+"\n\n"+x.info+"\n\n"+(x.era=="MOD"?"现代守卫现场观察后解锁行为记录。":"角色资料 · 行为接入以章节为准");
  else if(page=="shop")content=x.kind+"\n"+(x.owner??"")+"\n"+(craftItems.Contains(x.id)?"售价 "+ArchiveV20Progression.Price(x.id)+" 金币\n当前金币 "+Ledger.Coins:"角色专属内容\n商品价格与解锁条件尚未配置");
  else if(page=="armory")content=ArchiveLoadout.Ids.Contains(x.id)?"已实装武器\n伤害 "+ArchiveLoadout.Damage(x.id)+" · 距离 "+ArchiveLoadout.Reach(x.id)+"米\n"+(Ledger.HasWeapon(x.id)?"已解锁":"完成章节解锁"):x.kind+" · "+x.owner+"\n已有设计资料\n专属攻击逻辑尚未接入";
  else if(!ArchiveV20Progression.ValidSkill(x.id))content=x.kind+" · "+x.owner+"\n已有设计资料\n专属技能效果尚未接入";
  SixText(content??"",CR(box.x+15,box.y+(image?289:90),box.width-30,page=="skills"?238:box.height-(image?297:99)),22);
  if(page=="bestiary"){
   var t=Panel(craftRoot,792,130,274,694,new Color(.055f,.042f,.029f));t.raycastTarget=false;
   SixArt(x,CR(798,140,262,565));
   SixButton("守卫行为档案","查看完整档案",CR(798,741,260,50),()=>CraftDetails(x.name,x.kind+"\n"+x.chapters+"\n"+x.info));
  }else if(page=="armory"){
   SixButton("武器装备",ArchiveLoadout.Ids.Contains(x.id)?"装备":"尚未接入",CR(1071,770,267,60),()=>{if(!CraftSafe())return;bool ok=Ledger.EquipWeapon(x.id);Show(page);CraftDetails(ok?"已装备":"未装备",ok?CraftInventorySummary():"尚未解锁，未修改配装。");},ArchiveLoadout.Ids.Contains(x.id)&&Ledger.HasWeapon(x.id));
   SixButton("查看参考图","查看设计图",CR(1374,770,244,60),()=>CraftDetails(x.name,x.kind+"\n"+x.owner));
   foreach(var slot in new[]{0,1}){int n=slot;SixButton("武器槽"+n,(n==0?"近战：":"远程：")+ArchiveLoadout.Name(n==0?Ledger.MeleeWeapon:Ledger.RangedWeapon),CR(536+n*245,757,224,81),()=>CraftDetails("当前配装",CraftInventorySummary()));}
  }else if(page=="skills"){
   SixButton("装备技能","装入主动槽 "+(sixSlot+1),CR(1233,550,280,58),()=>{if(!CraftSafe())return;bool ok=Ledger.EquipSkill(sixSlot,x.id);Show(page);CraftDetails(ok?"技能已配置":"无法配置",ok?CraftInventorySummary():"原配置保持不变。");},ArchiveV20Progression.ValidSkill(x.id)&&Ledger.HasSkill(x.id));
   SixButton("技能说明","查看说明",CR(949,550,266,58),()=>CraftDetails(x.name,x.info??"尚未接入战斗逻辑。"));
   for(int i=0;i<2;i++){int n=i;SixButton("主动槽"+i,"主动"+(i+1)+" · "+ArchiveV20Progression.SkillName(Ledger.ActiveSkill(i)),CR(214+i*330,778,310,56),()=>{sixSlot=n;Show(page);});}
   for(int i=0;i<2;i++){int n=i;SixButton("被动槽"+i,(i==0?"轻装":"稳握")+" · "+(Ledger.HasPassive(i==0?"light":"steady")?"启用":"关闭"),CR(890+i*320,778,300,56),()=>{if(CraftSafe())Ledger.TogglePassive(n==0?"light":"steady");Show(page);});}
  }else{
   bool live=craftItems.Contains(x.id);
   SixButton("购买商品",live?"购买 · "+ArchiveV20Progression.Price(x.id)+"金币":"待开放",CR(1172,696,365,67),()=>{
    if(!CraftSafe())return;
    string transaction=Guid.NewGuid().ToString("N");
    CraftDetails("确认购买",x.name+"\n价格 "+ArchiveV20Progression.Price(x.id)+" 金币\n当前金币 "+Ledger.Coins,()=>{var result=Ledger.Purchase(x.id,transaction);Show(page);CraftDetails("购买结果",PurchaseMessage(result));},"确认购买");
   },live&&Ledger.Healthy);
   SixButton("购买记录","购买与奖励记录",CR(1258,810,282,40),()=>CraftDetails("奖励与库存",CraftRecords()+"\n"+CraftInventorySummary()));
  }
 }
}

public sealed class ArchiveSixPagesReview:MonoBehaviour {
 static bool Click(Button button){
  if(!button||!button.IsInteractable()||!EventSystem.current)return false;
  Canvas.ForceUpdateCanvases();
  var rt=(RectTransform)button.transform;
  var canvas=button.GetComponentInParent<Canvas>().rootCanvas;
  var camera=canvas.renderMode==RenderMode.ScreenSpaceOverlay?null:canvas.worldCamera;
  var e=new PointerEventData(EventSystem.current){position=RectTransformUtility.WorldToScreenPoint(camera,rt.TransformPoint(rt.rect.center)),button=PointerEventData.InputButton.Left};
  var hits=new List<RaycastResult>();EventSystem.current.RaycastAll(e,hits);
  if(hits.Count==0||ExecuteEvents.GetEventHandler<IPointerClickHandler>(hits[0].gameObject)!=button.gameObject){
   Debug.LogError("SIX_HIT expected="+button.name+" position="+e.position+" top="+(hits.Count==0?"none":hits[0].gameObject.name));return false;
  }
  return ExecuteEvents.Execute(button.gameObject,e,ExecuteEvents.pointerClickHandler);
 }
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Boot(){if(Environment.GetCommandLineArgs().Contains("-sixpagesreview")){var go=new GameObject("六页验收");DontDestroyOnLoad(go);go.AddComponent<ArchiveSixPagesReview>();}}
 IEnumerator Start(){
  yield return new WaitForSecondsRealtime(3);
  // Startup settings can override the player command-line dimensions.
  // Apply a review-only size after startup and require the actual render size.
  var requested=Environment.GetCommandLineArgs().FirstOrDefault(a=>a.StartsWith("-sixpages-size=",StringComparison.Ordinal));
  if(requested!=null){
   var size=requested.Substring("-sixpages-size=".Length).Split('x');
   if(size.Length!=2||!int.TryParse(size[0],out int width)||!int.TryParse(size[1],out int height)||width<800||height<450){
    Debug.LogError("SIX_REVIEW_FAIL invalid requested size "+requested);Application.Quit(2);yield break;
   }
   Screen.SetResolution(width,height,FullScreenMode.Windowed);
   yield return new WaitForSecondsRealtime(1);
   if(Screen.width!=width||Screen.height!=height){
    Debug.LogError("SIX_REVIEW_FAIL actual size "+Screen.width+"x"+Screen.height+" expected "+width+"x"+height);Application.Quit(2);yield break;
   }
  }
  var front=ArchiveFrontEnd.Instance;
  if(!front){Debug.LogError("SIX_REVIEW_FAIL no frontend");Application.Quit(2);yield break;}
  string output=Path.Combine(Application.dataPath,"../SixPagesReview-"+Screen.width+"x"+Screen.height);Directory.CreateDirectory(output);
  var list=new[]{"collection","progress","armory","skills","bestiary","shop"};
  var lobbyLabels=new[]{"声音收藏","档案与等级","武器库","技能系统","守卫图谱","商城"};
  var proof=new List<string>();
  front.Show("lobby");yield return null;
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"lobby.png"));yield return null;
  var roles=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="角色档案"&&b.interactable);
  if(!roles){Debug.LogError("SIX_REVIEW_FAIL lobby character entry");Application.Quit(2);yield break;}
  if(!Click(roles)){Debug.LogError("SIX_REVIEW_FAIL hit lobby character entry");Application.Quit(2);yield break;}yield return null;
  var roster=front.CharacterArchiveReviewRoster();
  var baseRoster=roster.Where(x=>x.id!="PC2080_F06_V03").ToArray();
  if(front.Page!="characters"||baseRoster.Length!=24||roster.Select(x=>x.id).Distinct().Count()!=roster.Length){
   Debug.LogError("SIX_REVIEW_FAIL character roster base="+baseRoster.Length+" total="+roster.Length);Application.Quit(2);yield break;
  }
  for(int i=0;i<roster.Length;i++){
   if(i>0&&i%6==0){
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="下一页"))){Debug.LogError("SIX_REVIEW_FAIL character pagination");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();yield return null;
   }
   if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name==roster[i].name))){
    Debug.LogError("SIX_REVIEW_FAIL character card "+roster[i].id);Application.Quit(2);yield break;
   }
   yield return new WaitForEndOfFrame();yield return null;
   if(front.CharacterArchiveReviewSelection!=roster[i].id){
    Debug.LogError("SIX_REVIEW_FAIL wrong character binding "+roster[i].id);Application.Quit(2);yield break;
   }
   int expectedTab=0;
   foreach(string tab in new[]{"概览","技能","配装","外观","故事"}){
   var control=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name==tab&&b.interactable);
   if(!control){Debug.LogError("SIX_REVIEW_FAIL character tab "+tab);Application.Quit(2);yield break;}
   if(!Click(control)){Debug.LogError("SIX_REVIEW_FAIL hit character tab "+tab);Application.Quit(2);yield break;}yield return null;
   if(front.CharacterArchiveReviewTab!=expectedTab++||front.CharacterArchiveReviewSelection!=roster[i].id){Debug.LogError("SIX_REVIEW_FAIL wrong character tab "+roster[i].id+" "+tab);Application.Quit(2);yield break;}
   yield return new WaitForEndOfFrame();
   if(i==0||i==roster.Length-1)ScreenCapture.CaptureScreenshot(Path.Combine(output,"character-"+roster[i].id+"-"+tab+".png"));
   yield return null;
   }
  }
  var roleBack=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="返回大厅"&&b.interactable);
  if(!roleBack){Debug.LogError("SIX_REVIEW_FAIL character exit");Application.Quit(2);yield break;}
  if(!Click(roleBack)){Debug.LogError("SIX_REVIEW_FAIL hit character return");Application.Quit(2);yield break;}yield return null;
  if(front.Page!="lobby"){Debug.LogError("SIX_REVIEW_FAIL character return");Application.Quit(2);yield break;}
  proof.Add("lobby: 24 original cards plus "+(roster.Length-24)+" variant(s); five verified tabs for each card; return to lobby");
  for(int index=0;index<list.Length;index++){
   string page=list[index];
   var entry=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name==lobbyLabels[index]&&b.interactable);
   if(!Click(entry)){Debug.LogError("SIX_REVIEW_FAIL lobby entry "+page);Application.Quit(2);yield break;}
   yield return new WaitForSecondsRealtime(.8f);yield return new WaitForEndOfFrame();
   if(front.Page!=page){Debug.LogError("SIX_REVIEW_FAIL wrong lobby route "+page);Application.Quit(2);yield break;}
   if(!GameObject.Find("六页原稿交互_V3")){Debug.LogError("SIX_REVIEW_FAIL "+page);Application.Quit(2);yield break;}
   if(FindObjectsOfType<Button>().Any(b=>b.gameObject.name=="档案导航"||b.gameObject.name=="声音收藏")){Debug.LogError("SIX_REVIEW_FAIL obsolete navigation "+page);Application.Quit(2);yield break;}
   if(page=="collection"&&FindObjectsOfType<Button>().Count(b=>b.name.StartsWith("主片段"))!=9){Debug.LogError("SIX_REVIEW_FAIL song structure");Application.Quit(2);yield break;}
   var next=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="下一页");
   if(next&&next.interactable){
    int oldIndex=front.FaithfulPageIndex;int pageSize=page=="shop"?front.ShopReviewPageSize:page=="bestiary"?9:12;
    if(!Click(next)){Debug.LogError("SIX_REVIEW_FAIL hit next "+page);Application.Quit(2);yield break;}
    // Show rebuilds the canvas. Wait for the new graphics to be rendered
    // before raycasting them, as a real second click necessarily does.
    yield return new WaitForEndOfFrame();yield return null;
    int expected=(oldIndex+1)*pageSize<front.FaithfulItemCount?oldIndex+1:oldIndex;
    if(front.FaithfulPageIndex!=expected){Debug.LogError("SIX_REVIEW_FAIL next data binding "+page);Application.Quit(2);yield break;}
    var previous=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="上一页");
    if(!previous||!previous.interactable){Debug.LogError("SIX_REVIEW_FAIL pagination "+page);Application.Quit(2);yield break;}
    if(!Click(previous)){Debug.LogError("SIX_REVIEW_FAIL hit previous "+page);Application.Quit(2);yield break;}yield return new WaitForEndOfFrame();yield return null;
   }
   ScreenCapture.CaptureScreenshot(Path.Combine(output,page+".png"));yield return new WaitForSecondsRealtime(.5f);
   var card=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="条目1");
   if(card){
    string before=front.FaithfulSelection;if(!Click(card)){Debug.LogError("SIX_REVIEW_FAIL hit directory card "+page);Application.Quit(2);yield break;}yield return null;
    if(front.FaithfulSelection==before){Debug.LogError("SIX_REVIEW_FAIL selection "+page);Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,page+"-selected.png"));yield return new WaitForSecondsRealtime(.3f);
    var detail=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name==(page=="armory"?"查看参考图":page=="skills"?"技能说明":page=="bestiary"?"守卫行为档案":"购买商品"));
    if(detail&&detail.IsInteractable()){
     if(!Click(detail)){Debug.LogError("SIX_REVIEW_FAIL hit detail "+page);Application.Quit(2);yield break;}yield return null;
     if(!FindObjectsOfType<Button>().Any(b=>b.name=="关闭详情")){Debug.LogError("SIX_REVIEW_FAIL detail "+page);Application.Quit(2);yield break;}
     if(!Click(FindObjectsOfType<Button>().First(b=>b.name=="关闭详情"))){Debug.LogError("SIX_REVIEW_FAIL hit close "+page);Application.Quit(2);yield break;}yield return null;
    }
   }
   if(page=="armory"){
    for(int slot=0;slot<2;slot++){
     if(!Click(GameObject.Find("武器槽"+slot)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL open loadout "+slot);Application.Quit(2);yield break;}
     yield return null;
     if(!GameObject.Find("武器槽值"+slot)||!GameObject.Find("装备项3")){Debug.LogError("SIX_REVIEW_FAIL loadout contents "+slot);Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"armory-slot"+slot+".png"));yield return null;
     if(!Click(GameObject.Find("关闭详情")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL close loadout "+slot);Application.Quit(2);yield break;}
     yield return null;
    }
    var search=GameObject.Find("目录搜索")?.GetComponent<InputField>();
    if(!search){Debug.LogError("SIX_REVIEW_FAIL armory cutout search");Application.Quit(2);yield break;}
    search.onEndEdit.Invoke("音匕·瓷柄");yield return null;
    if(FindObjectsOfType<RawImage>().Count(i=>i.texture&&i.texture.name=="PC2080_F01_WP01_front")<2){
     Debug.LogError("SIX_REVIEW_FAIL armory cutout bindings");Application.Quit(2);yield break;
    }
    if(GameObject.Find("武器装备")?.GetComponent<Button>()?.IsInteractable()!=false||
       GameObject.Find("操作状态_武器装备")?.GetComponent<Text>()?.text!="仅供查看"){
     Debug.LogError("SIX_REVIEW_FAIL design-only weapon action state");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"armory-cutout.png"));yield return null;
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="查看参考图"))){Debug.LogError("SIX_REVIEW_FAIL open original weapon sheet");Application.Quit(2);yield break;}
    yield return null;
    foreach(string angle in new[]{"front","left","right","back"}){
     if(!Click(GameObject.Find("武器角度_"+angle)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL weapon angle "+angle);Application.Quit(2);yield break;}
     yield return null;
     var image=GameObject.Find("武器角度大图")?.GetComponent<RawImage>();
     if(!image||!image.texture||image.texture.name!="PC2080_F01_WP01_"+angle){Debug.LogError("SIX_REVIEW_FAIL weapon view binding "+angle);Application.Quit(2);yield break;}
    }
    yield return new WaitForEndOfFrame();
    ScreenCapture.CaptureScreenshot(Path.Combine(output,"armory-reference.png"));yield return null;
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="关闭详情"))){Debug.LogError("SIX_REVIEW_FAIL close original weapon sheet");Application.Quit(2);yield break;}
    yield return null;
    search=GameObject.Find("目录搜索")?.GetComponent<InputField>();
    if(!search){Debug.LogError("SIX_REVIEW_FAIL restore armory search");Application.Quit(2);yield break;}
    search.onEndEdit.Invoke("");yield return null;
    proof.Add("armory: ceramic dagger thumbnail and detail share the official transparent front view; modal validates four angle bindings");
    if(!ArchiveProfiles.IsTest){Debug.LogError("SIX_REVIEW_FAIL armory profile not isolated");Application.Quit(2);yield break;}
    var inventory=ArchiveV20Progression.ForSession(front.IsGuest);
    if(!inventory.CompleteRun("six-review-weapon-unlock","ZH-01","ZH-01-MAIN",Array.Empty<string>(),2).saved){
     Debug.LogError("SIX_REVIEW_FAIL seed weapon unlock");Application.Quit(2);yield break;
    }
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="条目3"))){Debug.LogError("SIX_REVIEW_FAIL select ranged weapon");Application.Quit(2);yield break;}
    yield return null;
    string previousMelee=inventory.MeleeWeapon;
    if(front.FaithfulSelection!="projector"||!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="武器装备"))){
     Debug.LogError("SIX_REVIEW_FAIL equip ranged weapon");Application.Quit(2);yield break;
    }
    yield return null;
    if(inventory.RangedWeapon!="projector"||inventory.MeleeWeapon!=previousMelee||
       GameObject.Find("武器槽显示1")?.GetComponent<Text>()?.text!=ArchiveLoadout.Name("projector")||
       GameObject.Find("武器装备")?.GetComponent<Button>()?.IsInteractable()!=false){
     Debug.LogError("SIX_REVIEW_FAIL refresh ranged slot");Application.Quit(2);yield break;
    }
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="关闭详情"))){Debug.LogError("SIX_REVIEW_FAIL close weapon result");Application.Quit(2);yield break;}
    yield return null;
    if(GameObject.Find("操作状态_武器装备")?.GetComponent<Text>()?.text!="已装备"){
     Debug.LogError("SIX_REVIEW_FAIL missing equipped action label");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"armory-equipped.png"));yield return null;
    proof.Add("armory: ranged equip updates the visible slot immediately, preserves melee equipment, and shows a disabled equipped action");
   }
   if(page=="skills"){
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-pager-first.png"));yield return null;
    if(!Click(GameObject.Find("下一页")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL next skills page");Application.Quit(2);yield break;}
    yield return null;
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-pager-middle.png"));yield return null;
    if(!Click(GameObject.Find("上一页")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL previous skills page");Application.Quit(2);yield break;}
    yield return null;
    if(!ArchiveProfiles.IsTest){Debug.LogError("SIX_REVIEW_FAIL skill profile not isolated");Application.Quit(2);yield break;}
    // Exercise partial rows rather than accepting only a full first page.
    while(GameObject.Find("下一页")?.GetComponent<Button>()?.IsInteractable()==true){
     if(!Click(GameObject.Find("下一页").GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL skill last page");Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();yield return null;
    }
    int lastCount=Mathf.Clamp(front.FaithfulItemCount-front.FaithfulPageIndex*12,0,12);
    if(FindObjectsOfType<Text>().Count(t=>t.name.StartsWith("技能空槽",StringComparison.Ordinal))!=12-lastCount||
       GameObject.Find("连续纸面文字底")||GameObject.Find("技能标题净纸")){
     Debug.LogError("SIX_REVIEW_FAIL skill last page empty slots or patch seams");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-last-page.png"));yield return null;
    if(!Click(GameObject.Find("所属角色筛选")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL owner filter entry");Application.Quit(2);yield break;}
    yield return null;
    if(!Click(GameObject.Find("角色筛选0")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL owner filter select");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();yield return null;
    if(front.FaithfulItemCount<=0||front.FaithfulItemCount>=12||
       FindObjectsOfType<Text>().Count(t=>t.name.StartsWith("技能空槽",StringComparison.Ordinal))!=12-front.FaithfulItemCount){
     Debug.LogError("SIX_REVIEW_FAIL owner partial-page layout");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-owner-partial.png"));yield return null;
    if(!Click(GameObject.Find("所属角色筛选")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL owner reset entry");Application.Quit(2);yield break;}
    yield return null;
    if(!Click(GameObject.Find("角色筛选-1")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL owner reset");Application.Quit(2);yield break;}
    yield return null;
    var disc=GameObject.Find("目录图像_active-slot-0")?.GetComponent<RawImage>();
    if(!disc||!disc.GetComponentInParent<Mask>()||disc.rectTransform.rect.size!=new Vector2(74,74)||
       !Click(GameObject.Find("技能说明")?.GetComponent<Button>())){
     Debug.LogError("SIX_REVIEW_FAIL skill socket or design entry");Application.Quit(2);yield break;
    }
    yield return null;
    var previewDisc=GameObject.Find("完整设计图")?.GetComponent<RawImage>();
    if(!previewDisc||!previewDisc.GetComponentInParent<Mask>()||previewDisc.rectTransform.rect.size!=new Vector2(162,162)||!GameObject.Find("技能说明正文")){
     Debug.LogError("SIX_REVIEW_FAIL skill circular design preview");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-round-design.png"));yield return null;
    if(!Click(GameObject.Find("关闭详情")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL close skill design");Application.Quit(2);yield break;}
    yield return null;
    proof.Add("skills: clean text background; last page and single-owner partial page preserve twelve uniform sockets without patch tiles");
    var actorName=GameObject.Find("当前出战角色显示")?.GetComponent<Text>();
    var actorImage=GameObject.Find("目录图像_current-actor-PC2080_F06")?.GetComponent<RawImage>();
    var expectedPortrait=Resources.Load<Texture2D>("CharacterArchive/PC2080_F06/Portrait");
    if(!actorName||actorName.text!="玦影"||!actorImage||!expectedPortrait||actorImage.texture!=expectedPortrait){
     Debug.LogError("SIX_REVIEW_FAIL active chapter actor name/portrait");Application.Quit(2);yield break;
    }
    proof.Add("skills: current actor label and portrait match the chapter actor PC2080_F06");
    for(int tab=1;tab<=2;tab++){
     if(!Click(GameObject.Find("技能类别"+tab)?.GetComponent<Button>())){
      Debug.LogError("SIX_REVIEW_FAIL skill category hit "+tab);Application.Quit(2);yield break;
     }
     yield return null;
     if(!front.ReviewSkillCategoryMatches(tab==1?"主动技能":"被动技能")||
        !GameObject.Find("技能分类选中_技能类别"+tab)||GameObject.Find("技能分类选中_技能类别0")){
      Debug.LogError("SIX_REVIEW_FAIL skill category state "+tab);Application.Quit(2);yield break;
     }
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-category-"+tab+".png"));yield return null;
    }
    if(!Click(GameObject.Find("技能类别0")?.GetComponent<Button>())){
     Debug.LogError("SIX_REVIEW_FAIL restore all skills");Application.Quit(2);yield break;
    }
    yield return null;
    proof.Add("skills: active and passive filters match the selected tab skin and catalogue content");
    var skillLedger=ArchiveV20Progression.ForSession(front.IsGuest);
    if(!skillLedger.EquipSkill(0,"pulse")||!skillLedger.EquipSkill(1,"decoy")){
     Debug.LogError("SIX_REVIEW_FAIL initialize isolated skill slots");Application.Quit(2);yield break;
    }
    string previous=skillLedger.ActiveSkill(0);
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="条目1"))){Debug.LogError("SIX_REVIEW_FAIL select quiet skill");Application.Quit(2);yield break;}
    yield return null;
    if(front.FaithfulSelection!="quiet"||!Click(GameObject.Find("主动槽1")?.GetComponent<Button>())){
     Debug.LogError("SIX_REVIEW_FAIL select second active slot");Application.Quit(2);yield break;
    }
    yield return null;
    if(!Click(GameObject.Find("装备技能")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL equip quiet skill");Application.Quit(2);yield break;}
    yield return null;
    if(skillLedger.ActiveSkill(1)!="quiet"||skillLedger.ActiveSkill(0)!=previous||
       GameObject.Find("主动槽技能显示1")?.GetComponent<Text>()?.text!=ArchiveV20Progression.SkillName("quiet")||
       GameObject.Find("装备技能")?.GetComponent<Button>()?.IsInteractable()!=false){
     Debug.LogError("SIX_REVIEW_FAIL refresh active skill slots");Application.Quit(2);yield break;
    }
    if(GameObject.Find("装配结果技能")?.GetComponent<Text>()?.text!="静步"||!GameObject.Find("装配结果槽位")){Debug.LogError("SIX_REVIEW_FAIL skill receipt");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-equip-receipt.png"));yield return null;
    if(!Click(GameObject.Find("关闭详情")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL close skill result");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-equipped.png"));yield return null;
    proof.Add("skills: selecting slot two equips Quiet there, preserves slot one, refreshes the label, and prevents duplicate action");
    for(int passive=0;passive<2;passive++){
     string id=passive==0?"light":"steady", label=passive==0?"轻装":"稳握";
     bool initial=skillLedger.HasPassive(id);
     for(int toggle=0;toggle<2;toggle++){
      if(!Click(GameObject.Find("被动槽"+passive)?.GetComponent<Button>())){
       Debug.LogError("SIX_REVIEW_FAIL toggle passive "+id);Application.Quit(2);yield break;
      }
      yield return null;
      bool expected=toggle==0?!initial:initial;
      if(skillLedger.HasPassive(id)!=expected||
         GameObject.Find("被动槽技能显示"+passive)?.GetComponent<Text>()?.text!=label+(expected?" · 开启":" · 关闭")){
       Debug.LogError("SIX_REVIEW_FAIL refresh passive "+id);Application.Quit(2);yield break;
      }
      if(expected){
       yield return new WaitForEndOfFrame();
       ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-passive-"+id+".png"));yield return null;
      }
     }
    }
    var slotIcon=GameObject.Find("目录图像_active-slot-1")?.GetComponent<RawImage>();
    if(!slotIcon||slotIcon.texture!=Resources.Load<Texture2D>("ArchiveUI/V61_QuietConcept")){
     Debug.LogError("SIX_REVIEW_FAIL active slot icon binding");Application.Quit(2);yield break;
    }
    proof.Add("skills: both passive toggles update the ledger and visible state and can be restored; slot two displays the Quiet icon");
   }
   if(page=="collection"){
    if(!ArchiveProfiles.IsTest){Debug.LogError("SIX_REVIEW_FAIL profile not isolated");Application.Quit(2);yield break;}
    if(!Click(GameObject.Find("主片段1")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL chapter one selection");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();yield return null;
    ScreenCapture.CaptureScreenshot(Path.Combine(output,"collection-chapter1.png"));yield return null;
    if(!Click(GameObject.Find("时代8")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL switch modern");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();yield return null;
    ScreenCapture.CaptureScreenshot(Path.Combine(output,"collection-era-modern.png"));yield return null;
    if(!Click(GameObject.Find("时代3")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL restore Tang");Application.Quit(2);yield break;}
    yield return null;
    var worlds=JsonUtility.FromJson<ArchiveFrontEnd.SixCatalog>(Resources.Load<TextAsset>("ArchiveSixPages/catalog").text).worlds;
    string fragmentWorld=worlds[front.FaithfulEra].id;
    string chapterId=fragmentWorld+"-06";
    var ledger=ArchiveV20Progression.ForSession(front.IsGuest);
    if(!ledger.CompleteRun("six-review-fragment6",chapterId,chapterId+"-MAIN",Array.Empty<string>(),2).saved){
     Debug.LogError("SIX_REVIEW_FAIL seed collected fragment");Application.Quit(2);yield break;
    }
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="主片段6"))){
     Debug.LogError("SIX_REVIEW_FAIL hit collection fragment");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();yield return null;
    if(front.FaithfulFragment!=6||!GameObject.Find("章节归档标记6")||!FindObjectsOfType<Text>().Any(t=>t.text=="此片段已归档")||
      !FindObjectsOfType<Text>().Any(t=>t.text.StartsWith("已收集 1 / 3 个片段",StringComparison.Ordinal))){
     Debug.LogError("SIX_REVIEW_FAIL collected fragment binding");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"collection-fragment6.png"));yield return null;
    for(int n=7;n<=8;n++){
     if(!Click(GameObject.Find("主片段"+n)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL lower fragment "+n);Application.Quit(2);yield break;}
     yield return null;
     if(front.FaithfulFragment!=n||!GameObject.Find("收藏章节选中牌")){Debug.LogError("SIX_REVIEW_FAIL lower plaque "+n);Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"collection-fragment"+n+".png"));yield return null;
    }
    var clip=AudioClip.Create("QA only: silent fragment",32000,1,8000,false);
    front.CollectionReviewFragment=clip;
    if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="主片段6"))){Debug.LogError("SIX_REVIEW_FAIL reload fragment");Application.Quit(2);yield break;}
    yield return null;
    var preview=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="试听归档");
    var seek=GameObject.Find("歌曲进度条")?.GetComponent<Slider>();
    var player=front.CollectionReviewPlayer;
    if(!preview||!seek||!seek.interactable||!player||!Click(preview)||player.clip!=clip||!player.isPlaying){
     Debug.LogError("SIX_REVIEW_FAIL start fragment preview");Application.Quit(2);yield break;
    }
    var travel=(RectTransform)seek.handleRect.parent;
    var seekCanvas=seek.GetComponentInParent<Canvas>().rootCanvas;
    var seekCamera=seekCanvas.renderMode==RenderMode.ScreenSpaceOverlay?null:seekCanvas.worldCamera;
    var midpoint=RectTransformUtility.WorldToScreenPoint(seekCamera,travel.TransformPoint(travel.rect.center));
    var pointer=new PointerEventData(EventSystem.current){button=PointerEventData.InputButton.Left,position=midpoint};
    var hits=new List<RaycastResult>();EventSystem.current.RaycastAll(pointer,hits);
    if(hits.Count==0||ExecuteEvents.GetEventHandler<IPointerDownHandler>(hits[0].gameObject)!=seek.gameObject){
     Debug.LogError("SIX_REVIEW_FAIL fragment slider hit");Application.Quit(2);yield break;
    }
    pointer.pointerCurrentRaycast=pointer.pointerPressRaycast=hits[0];
    ExecuteEvents.Execute(seek.gameObject,pointer,ExecuteEvents.pointerDownHandler);
    ExecuteEvents.Execute(seek.gameObject,pointer,ExecuteEvents.pointerUpHandler);
    if(Mathf.Abs(player.time-2f)>.2f||!Click(preview)||player.isPlaying){
     Debug.LogError("SIX_REVIEW_FAIL fragment seek or pause");Application.Quit(2);yield break;
    }
    proof.Add("collection: isolated silent fixture exercises preview button, slider pointer seek, and pause; not production audio");
    front.CollectionReviewFragment=null;
    if(!Click(FindObjectsOfType<Button>().First(b=>b.name=="时代1"))){Debug.LogError("SIX_REVIEW_FAIL hit collection era");Application.Quit(2);yield break;}yield return null;
    if(front.FaithfulEra!=1||front.FaithfulFragment!=0){Debug.LogError("SIX_REVIEW_FAIL era binding");Application.Quit(2);yield break;}
    UnityEngine.Object.Destroy(clip);
    if(!Click(FindObjectsOfType<Button>().First(b=>b.name=="时代8"))){Debug.LogError("SIX_REVIEW_FAIL hit collection modern");Application.Quit(2);yield break;}yield return null;
    proof.Add("collection: isolated settlement yields archived chapter 6 and 1/3 song progress; era change clears selection");
   }
   if(page=="progress"){
    // The isolated collection settlement supplies the latest genuine record for each tab.
    var progressLedger=ArchiveV20Progression.ForSession(front.IsGuest);
    var progressChapter=progressLedger.Records.OrderByDescending(r=>r.lastClearedUtcTicks).FirstOrDefault();
    if(progressChapter==null||progressChapter.lastClearedUtcTicks<=0){
     Debug.LogError("SIX_REVIEW_FAIL missing settlement timestamp");Application.Quit(2);yield break;
    }
    string expectedTime=new DateTime(progressChapter.lastClearedUtcTicks,DateTimeKind.Utc).ToLocalTime().ToString("yyyy-MM-dd HH:mm",System.Globalization.CultureInfo.InvariantCulture);
    var beforeRetry=progressChapter.lastClearedUtcTicks;
    var retry=progressLedger.CompleteRun("six-review-fragment6",progressChapter.id,progressChapter.id+"-MAIN",Array.Empty<string>(),2);
    if(!retry.saved||progressLedger.Records.First(r=>r.id==progressChapter.id).lastClearedUtcTicks!=beforeRetry){
     Debug.LogError("SIX_REVIEW_FAIL settlement retry rewrote timestamp or payload mismatch");Application.Quit(2);yield break;
    }
    var expected=new[]{"2 星","通关 1 次","最近结算"};
    for(int tab=0;tab<expected.Length;tab++){
     if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="记录页签"+tab))){
      Debug.LogError("SIX_REVIEW_FAIL progress tab "+tab);Application.Quit(2);yield break;
     }
     yield return new WaitForEndOfFrame();yield return null;
     var displayed=FindObjectsOfType<Text>();
     if(!displayed.Any(t=>t.text==expected[tab])||(tab<2&&!displayed.Any(t=>t.text==expectedTime))||
       (tab==2&&!displayed.Any(t=>t.text=="结算"))){
      Debug.LogError("SIX_REVIEW_FAIL progress record "+tab);Application.Quit(2);yield break;
     }
     yield return new WaitForEndOfFrame();
     ScreenCapture.CaptureScreenshot(Path.Combine(output,"progress-tab"+tab+".png"));yield return null;
    }
    proof.Add("progress: three tabs checked against the isolated settlement; both chapter tabs show its local time and idempotent retry preserves the timestamp");
    // Legacy records deserialize with a zero timestamp; exercise that visual state
    // without modifying any file or re-settling the original chapter.
    progressChapter.lastClearedUtcTicks=0;
    if(!Click(GameObject.Find("记录页签0")?.GetComponent<Button>())){
     Debug.LogError("SIX_REVIEW_FAIL legacy record tab");Application.Quit(2);yield break;
    }
    yield return null;
    if(!FindObjectsOfType<Text>().Any(t=>t.text=="未记录")||FindObjectsOfType<Text>().Any(t=>t.text==expectedTime)){
     Debug.LogError("SIX_REVIEW_FAIL legacy record must not invent a date");Application.Quit(2);yield break;
    }
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"progress-legacy-date.png"));yield return null;
    progressChapter.lastClearedUtcTicks=beforeRetry;
    proof.Add("progress: a chapter with an old-format missing timestamp visibly says 未记录");
    var dossierWorlds=JsonUtility.FromJson<ArchiveFrontEnd.SixCatalog>(Resources.Load<TextAsset>("ArchiveSixPages/catalog").text).worlds;
    for(int n=1;n<=2;n++){
     var chapter=dossierWorlds[2].id+"-0"+n;
     if(!progressLedger.CompleteRun("record-page-review-"+n,chapter,chapter+"-MAIN",Array.Empty<string>(),1).saved){
      Debug.LogError("SIX_REVIEW_FAIL progress paging fixture");Application.Quit(2);yield break;
     }
    }
    for(int tab=0;tab<3;tab++){
     if(!Click(GameObject.Find("记录页签"+tab)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL record page tab");Application.Quit(2);yield break;}
     yield return null;
     if(GameObject.Find("记录上一页")||!GameObject.Find("记录上箭头禁用")||GameObject.Find("记录下箭头禁用")||
       !FindObjectsOfType<Text>().Any(t=>t.text=="1 / 2")||
       !Click(GameObject.Find("记录下一页")?.GetComponent<Button>())){
      Debug.LogError("SIX_REVIEW_FAIL record next page "+tab);Application.Quit(2);yield break;
     }
     yield return null;
     if(GameObject.Find("记录下一页")||!GameObject.Find("记录下箭头禁用")||GameObject.Find("记录上箭头禁用")||
       !FindObjectsOfType<Text>().Any(t=>t.text=="2 / 2")||
       !FindObjectsOfType<Text>().Any(t=>t.text==(tab==0?"2 星":tab==1?expectedTime:"首次通关"))||
       !Click(GameObject.Find("记录上一页")?.GetComponent<Button>())){
      Debug.LogError("SIX_REVIEW_FAIL record previous page "+tab);Application.Quit(2);yield break;
     }
     yield return null;
     if(!FindObjectsOfType<Text>().Any(t=>t.text=="1 / 2")){Debug.LogError("SIX_REVIEW_FAIL record page restore");Application.Quit(2);yield break;}
     if(tab==0){yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"progress-records-pager.png"));yield return null;}
    }
    proof.Add("progress: both arrow hit areas, page counts and boundary behavior checked for all three record tabs");
    for(int era=0;era<9;era++){
     if(!Click(GameObject.Find("时代通行"+era)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL era entry "+era);Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();yield return null;
     if(front.ReviewDossierEra!=era||GameObject.Find("时代档案标题")?.GetComponent<Text>().text!=dossierWorlds[era].name+" · 时代档案"||
       (era!=1&&(!GameObject.Find("时代主插画_"+dossierWorlds[era].id)||!GameObject.Find("时代章面_"+dossierWorlds[era].id+"_1")))||
       FindObjectsOfType<Button>().Count(b=>b.name.StartsWith("时代章节",StringComparison.Ordinal))!=9||
       FindObjectsOfType<Button>().Count(b=>b.name.StartsWith("时代片段",StringComparison.Ordinal))!=9){Debug.LogError("SIX_REVIEW_FAIL era content "+era);Application.Quit(2);yield break;}
     for(int n=1;n<=9;n++){
      if(!Click(GameObject.Find("时代章节"+n)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL era chapter "+era+"/"+n);Application.Quit(2);yield break;}
      yield return new WaitForEndOfFrame();yield return null;
      if(front.ReviewDossierChapter!=n||front.ReviewDossierEra!=era||!GameObject.Find("时代章节选中金牌")||GameObject.Find("时代章节选中")){Debug.LogError("SIX_REVIEW_FAIL wrong era chapter or selection marker");Application.Quit(2);yield break;}
     }
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"era-dossier-"+dossierWorlds[era].id+".png"));yield return null;
     // A fragment link must retain both era and selected chapter, including chapter nine.
     if(!Click(GameObject.Find("时代片段9")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL era fragment link");Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();yield return null;
     if(front.Page!="collection"||front.FaithfulEra!=era||front.FaithfulFragment!=9){Debug.LogError("SIX_REVIEW_FAIL era collection context");Application.Quit(2);yield break;}
     front.Show("progress");yield return null;
     if(!Click(GameObject.Find("时代通行"+era)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL reopen era");Application.Quit(2);yield break;}
     yield return null;
     if(!Click(GameObject.Find(era%2==0?"时代档案关闭":"时代档案知道了")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL era close");Application.Quit(2);yield break;}
     yield return null;
     if(front.ReviewDossierEra!=-1||front.Page!="progress"){Debug.LogError("SIX_REVIEW_FAIL era close route");Application.Quit(2);yield break;}
    }
    var dossierLedger=ArchiveV20Progression.ForSession(front.IsGuest);
    for(int n=1;n<=3;n++)if(!dossierLedger.CompleteRun("era-review-"+n,"QI-"+n.ToString("00"),(n==3?"FRAGMENT-":"")+"QI-"+n.ToString("00")+"-MAIN",Array.Empty<string>(),4-n).saved){Debug.LogError("SIX_REVIEW_FAIL era fixture");Application.Quit(2);yield break;}
    if(dossierLedger.SongFragments("QI",0)!=3){Debug.LogError("SIX_REVIEW_FAIL catalog and legacy fragment normalization");Application.Quit(2);yield break;}
    if(!Click(GameObject.Find("时代通行1")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL Qin fixture entry");Application.Quit(2);yield break;}
    yield return null;
    if(front.ReviewDossierFragments!=3||front.ReviewDossierSongs!=1||GameObject.Find("时代章节状态1")?.GetComponent<Text>().text!="S"){Debug.LogError("SIX_REVIEW_FAIL era saved progress");Application.Quit(2);yield break;}
    yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"era-dossier-QI-progress.png"));yield return null;
    if(!Click(GameObject.Find("时代档案收藏")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL era collection footer");Application.Quit(2);yield break;}
    yield return null;
    if(front.Page!="collection"||front.FaithfulEra!=1||front.FaithfulFragment!=1){Debug.LogError("SIX_REVIEW_FAIL era footer context");Application.Quit(2);yield break;}
    front.Show("progress");yield return null;
    proof.Add("progress: all nine era modals; 81 chapter selections; nine chapter-nine fragment deep links; both close controls; Qin isolated settlement counters 3/9 and one complete fragment set; collection footer context");
   }
   if(page=="bestiary"){
    var angleSuffix=new Dictionary<string,string>{{"正面","front"},{"左侧","left"},{"右侧","right"},{"背面","back"}};
    for(int guard=0;guard<3;guard++){
     if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="条目"+guard))){
      Debug.LogError("SIX_REVIEW_FAIL guard select "+guard);Application.Quit(2);yield break;
     }
     yield return null;
     string guardIdentity="E09_NPC0"+(guard+1);
     if(!front.FaithfulSelection.StartsWith(guardIdentity+"_")){Debug.LogError("SIX_REVIEW_FAIL wrong guard "+guard);Application.Quit(2);yield break;}
     var cardArt=GameObject.Find("守卫选角卡_"+guardIdentity);
     var cardImage=cardArt?cardArt.GetComponent<Image>():null;
     if(!cardImage||!cardImage.sprite||cardImage.sprite.texture.name!=guardIdentity){
      Debug.LogError("SIX_REVIEW_FAIL guard card art "+guardIdentity);Application.Quit(2);yield break;
     }
     var cardSize=cardImage.rectTransform.rect.size;
     var cardTexture=cardImage.sprite.texture;
     if(Mathf.Abs(cardSize.x/cardSize.y-(float)cardTexture.width/cardTexture.height)>.02f){
      Debug.LogError("SIX_REVIEW_FAIL distorted guard card "+guardIdentity);Application.Quit(2);yield break;
     }
     for(int skill=1;skill<=2;skill++){
      string icon=guardIdentity+"_SK0"+skill;
      var iconObject=GameObject.Find("目录图像_"+icon);
      var image=iconObject?iconObject.GetComponent<RawImage>():null;
      if(!image||!image.texture||image.texture.name!=icon){Debug.LogError("SIX_REVIEW_FAIL wrong guard skill art "+icon);Application.Quit(2);yield break;}
      if(image.GetComponentInParent<Mask>()||!GameObject.Find("守卫技能按钮底"+(skill-1))){
       Debug.LogError("SIX_REVIEW_FAIL guard skill clipped or missing caption button");Application.Quit(2);yield break;
      }
      if(!Click(GameObject.Find("守卫技能"+(skill-1))?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL guard skill action");Application.Quit(2);yield break;}
      yield return null;
      if(!GameObject.Find("完整设计图")||!GameObject.Find("技能说明正文")){Debug.LogError("SIX_REVIEW_FAIL guard skill card "+icon);Application.Quit(2);yield break;}
      yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"guard-skill-"+icon+".png"));yield return null;
      if(!Click(GameObject.Find("关闭详情")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL close guard skill");Application.Quit(2);yield break;}
      yield return null;
     }
     foreach(var view in angleSuffix){
      var angle=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="守卫"+view.Key);
      if(!Click(angle)){Debug.LogError("SIX_REVIEW_FAIL guard angle "+guardIdentity+" "+view.Key);Application.Quit(2);yield break;}
      yield return null;
      var preview=GameObject.Find("守卫角度大图");
      var map=preview?preview.GetComponent<RawImage>().texture:null;
      if(!map||map.name!=guardIdentity+"_"+view.Value||!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="关闭详情"))){
       Debug.LogError("SIX_REVIEW_FAIL wrong guard angle "+guardIdentity+" "+view.Key);Application.Quit(2);yield break;
      }
      yield return null;
     }
    }
    for(int era=0;era<9;era++){
     if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="时代筛选"+era))){
      Debug.LogError("SIX_REVIEW_FAIL guard era tab "+era);Application.Quit(2);yield break;
     }
     yield return new WaitForEndOfFrame();yield return null;
     string prefix="守卫选角卡_E"+(era+1).ToString("00")+"_NPC";
     var eraCards=FindObjectsOfType<Image>().Where(i=>i.name.StartsWith(prefix,StringComparison.Ordinal)).ToArray();
     if(front.FaithfulEra!=era||eraCards.Length!=9||eraCards.Any(i=>!i.sprite||i.sprite.texture.name!=i.name.Substring("守卫选角卡_".Length)||Mathf.Abs((float)i.sprite.texture.width/i.sprite.texture.height-944f/740)>.02f)){
      Debug.LogError("SIX_REVIEW_FAIL guard era material "+era);Application.Quit(2);yield break;
     }
     for(int guard=0;guard<9;guard++){
      if(guard>0){
       if(!Click(FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="条目"+guard))){
        Debug.LogError("SIX_REVIEW_FAIL guard era card "+era+"/"+guard);Application.Quit(2);yield break;
       }
       yield return new WaitForEndOfFrame();yield return null;
      }
      string identity="E"+(era+1).ToString("00")+"_NPC"+(guard+1).ToString("00");
      if(!GameObject.Find("守卫全身图")){Debug.LogError("SIX_REVIEW_FAIL missing guard full body "+identity);Application.Quit(2);yield break;}
      {
       var full=GameObject.Find("守卫全身图").GetComponent<RawImage>();
       if(!full.texture||full.texture.name!=identity+"_front"){Debug.LogError("SIX_REVIEW_FAIL guard full body "+identity);Application.Quit(2);yield break;}
       yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"guard-four-"+identity+".png"));yield return null;
       foreach(var v in new[]{("正面","front"),("左侧","left"),("右侧","right"),("背面","back")}){
        if(!Click(GameObject.Find("守卫"+v.Item1)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL guard four view "+identity);Application.Quit(2);yield break;}
        yield return null;
        var viewArt=GameObject.Find("守卫角度大图")?.GetComponent<RawImage>();
        if(!viewArt||!viewArt.texture||viewArt.texture.name!=identity+"_"+v.Item2||!Click(GameObject.Find("关闭详情")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL wrong guard four view "+identity);Application.Quit(2);yield break;}
        yield return null;
       }
      }
      if(!front.FaithfulSelection.StartsWith(identity+"_",StringComparison.Ordinal)){
       Debug.LogError("SIX_REVIEW_FAIL guard era selection "+identity);Application.Quit(2);yield break;
      }
      for(int skill=1;skill<=2;skill++){
       string icon=identity+"_SK0"+skill;
       var image=GameObject.Find("目录图像_"+icon)?.GetComponent<RawImage>();
       if(!image||!image.texture||image.texture.name!=icon){
        Debug.LogError("SIX_REVIEW_FAIL guard era skill "+icon);Application.Quit(2);yield break;
       }
      }
     }
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"bestiary-era"+(era+1)+".png"));yield return null;
    }
    proof.Add("bestiary: 81 era thumbnails and 162 corresponding skill images, nine front/side/back texture bindings");
   }
   if(page=="shop"){
    foreach(var tab in new[]{0,1,2}){
     if(!Click(GameObject.Find("商城类别"+tab)?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL shop tab "+tab);Application.Quit(2);yield break;}
     yield return null;
     string art=tab==0?"商城角色透明图":tab==1?"商城技能图标":"商城武器名牌";
     if(!GameObject.Find(art)||!GameObject.Find("商城标题")){Debug.LogError("SIX_REVIEW_FAIL shop presentation "+tab);Application.Quit(2);yield break;}
     yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"shop-"+tab+".png"));yield return null;
    }
   }
   if(page=="armory"||page=="shop"){
    var search=GameObject.Find("目录搜索")?.GetComponent<InputField>();
    if(!search){Debug.LogError("SIX_REVIEW_FAIL missing search "+page);Application.Quit(2);yield break;}
    search.onEndEdit.Invoke("__sixpages_no_match__");yield return null;
    if(front.FaithfulItemCount!=0||FindObjectsOfType<Button>().Any(b=>b.name=="关闭详情")){
     Debug.LogError("SIX_REVIEW_FAIL search empty state "+page);Application.Quit(2);yield break;
    }
    search=GameObject.Find("目录搜索")?.GetComponent<InputField>();
    if(!search){Debug.LogError("SIX_REVIEW_FAIL search unavailable after empty "+page);Application.Quit(2);yield break;}
    search.onEndEdit.Invoke("");yield return null;
    if(front.FaithfulItemCount==0){Debug.LogError("SIX_REVIEW_FAIL clear search "+page);Application.Quit(2);yield break;}
    proof.Add(page+": no-match search remains editable; clearing restores catalogue");
   }
   var back=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name=="返回大厅");
   if(!back){Debug.LogError("SIX_REVIEW_FAIL missing exit "+page);Application.Quit(2);yield break;}
   if(!Click(back)){Debug.LogError("SIX_REVIEW_FAIL hit return "+page);Application.Quit(2);yield break;}yield return null;
   if(front.Page!="lobby"){Debug.LogError("SIX_REVIEW_FAIL return "+page);Application.Quit(2);yield break;}
   proof.Add(page+": actual lobby entry and return, bound pagination, selection and detail modal where applicable");
  }
  if(!ArchiveProfiles.IsTest||!ArchiveProfiles.Create("保留档案",1,out _)||!ArchiveProfiles.Create("示例档案",0,out _)){Debug.LogError("SIX_REVIEW_FAIL create test profiles");Application.Quit(2);yield break;}
  string removedId=ArchiveProfiles.ActiveId;
  front.Show("profile");yield return null;
  if(!Click(GameObject.Find("已有档案")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL profile chooser");Application.Quit(2);yield break;}
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"archive-chooser.png"));yield return null;
  if(!Click(GameObject.Find("删除档案")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL profile delete entry");Application.Quit(2);yield break;}
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"archive-delete-confirm.png"));yield return null;
  if(!Click(GameObject.Find("取消删除")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL profile delete cancel");Application.Quit(2);yield break;}
  yield return null;
  if(ArchiveProfiles.ActiveId!=removedId||!Click(GameObject.Find("删除档案")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL cancel changed profile");Application.Quit(2);yield break;}
  yield return null;
  if(!Click(GameObject.Find("确认删除")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL confirm delete");Application.Quit(2);yield break;}
  yield return null;
  ArchiveProfiles.ConfigureForTests(ArchiveProfiles.StorageRoot);
  if(ArchiveProfiles.Entries.Length!=1||ArchiveProfiles.Current?.name!="保留档案"||ArchiveProfiles.Select(removedId)){Debug.LogError("SIX_REVIEW_FAIL delete persistence");Application.Quit(2);yield break;}
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"archive-after-delete.png"));yield return null;
  front.Show("profile");yield return null;
  var nameInput=FindObjectsOfType<InputField>().FirstOrDefault();
  if(!nameInput){Debug.LogError("SIX_REVIEW_FAIL opening profile input");Application.Quit(2);yield break;}
  nameInput.text="开场测试档案";
  if(!Click(GameObject.Find("建立档案")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL opening create button");Application.Quit(2);yield break;}
  float until=Time.realtimeSinceStartup+22;
  while(!front.OpeningPictureReady&&Time.realtimeSinceStartup<until)yield return null;
  if(!front.OpeningPictureReady||front.Page!="opening-cg"){Debug.LogError("SIX_REVIEW_FAIL no decoded CG frame");Application.Quit(2);yield break;}
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"opening-cg.png"));yield return null;
  bool naturalOpening=Environment.GetCommandLineArgs().Contains("-opening-natural");
  Debug.Log("SIX_REVIEW_OPENING natural="+naturalOpening+" args="+string.Join("|",Environment.GetCommandLineArgs()));
  float pictureWait=Time.realtimeSinceStartup+4;
  while(front.OpeningPictureReady&&Time.realtimeSinceStartup<pictureWait)yield return null;
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"opening-cg-playing.png"));yield return null;
  if(!naturalOpening){
   front.OpeningPauseForReview?.Invoke();yield return null;
   yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"opening-player-paused.png"));yield return null;
   if(!Click(GameObject.Find("跳过CG")?.GetComponent<Button>())){Debug.LogError("SIX_REVIEW_FAIL opening skip button");Application.Quit(2);yield break;}
  }
  until=Time.realtimeSinceStartup+180;
  while(Time.realtimeSinceStartup<until){
   var chapter=FindObjectOfType<ZH01ChapterInstaller>();
   if(chapter&&chapter.Ready&&!front.Paused)break;
   if(chapter&&!string.IsNullOrEmpty(chapter.Error)){Debug.LogError("SIX_REVIEW_FAIL chapter handoff "+chapter.Error);Application.Quit(2);yield break;}
   yield return null;
  }
  if(Time.realtimeSinceStartup>=until){Debug.LogError("SIX_REVIEW_FAIL chapter handoff timed out");Application.Quit(2);yield break;}
  var chapterMotor=FindObjectOfType<ZH01PlayerMotor>();
  if(!chapterMotor||!chapterMotor.fullBodyVisual||!chapterMotor.fullBodyVisual.name.StartsWith("JueyingV02",StringComparison.Ordinal)){
   Debug.LogError("SIX_REVIEW_FAIL loaded Zhou character does not match the skill page");Application.Quit(2);yield break;
  }
  yield return new WaitForEndOfFrame();ScreenCapture.CaptureScreenshot(Path.Combine(output,"opening-zhou01.png"));yield return null;
  proof.Add("profiles: confirmation, cancel, persistent deletion and preserved alternate profile; new profile decoded real CG and "+(naturalOpening?"played to completion":"paused and skipped")+" into ready Zhou chapter with Jueying V02");
  File.WriteAllText(Path.Combine(output,"Report.txt"),"PASS six runtime pages captured; isolated save. Nine chapter fragments validated.\n"+string.Join("\n",proof)+"\nNot a full gameplay or pixel-fidelity acceptance.");
  Debug.Log("SIX_REVIEW_PASS");Application.Quit();
 }
}
}
