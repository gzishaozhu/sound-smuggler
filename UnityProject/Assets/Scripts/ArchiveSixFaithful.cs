using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 [Serializable] sealed class FaithfulGuardSkill {public string id,name,description;}
 [Serializable] sealed class FaithfulGuardDossier {public string id,role,background,trait,counter;public FaithfulGuardSkill[] skills;}
 [Serializable] sealed class FaithfulGuardDossiers {public FaithfulGuardDossier[] entries;}
 FaithfulGuardDossiers faithfulGuardDossiers;
 FaithfulGuardDossiers faithfulGuardAtlas;
 bool FaithfulObservedGuard(string id){
  var identity=GuardDossier(id)?.id??id;
  if(Ledger.HasObservedGuard(id)||Ledger.HasObservedGuard(identity))return true;
  return identity=="E09_NPC01"&&Ledger.HasObservedGuard("modern-listener")
   ||identity=="E09_NPC02"&&Ledger.HasObservedGuard("modern-hound");
 }
 FaithfulGuardDossier GuardDossier(string id){
  if(faithfulGuardDossiers==null){
   var json=Resources.Load<TextAsset>("ArchiveSixPages/guardDossiers");
   faithfulGuardDossiers=json?JsonUtility.FromJson<FaithfulGuardDossiers>(json.text):new FaithfulGuardDossiers();
  }
  return faithfulGuardDossiers.entries?.FirstOrDefault(x=>id==x.id||id.StartsWith(x.id+"_"));
 }
 FaithfulGuardSkill[] GuardAtlasSkills(FaithfulGuardDossier dossier){
  if(dossier==null)return null;
  if(faithfulGuardAtlas==null){
   var data=Resources.Load<TextAsset>("ArchiveSixPages/guardAtlas");
   faithfulGuardAtlas=data?JsonUtility.FromJson<FaithfulGuardDossiers>(data.text):new FaithfulGuardDossiers();
  }
  return faithfulGuardAtlas.entries?.FirstOrDefault(x=>x.id==dossier.id)?.skills??dossier.skills;
 }
 sealed class FaithfulItem {
  public SixEntry data;
 }
 readonly List<FaithfulItem> faithfulItems=new List<FaithfulItem>();
 string faithfulPage="";int faithfulSelected,faithfulIndex,faithfulCategory,faithfulEra=8;
 string faithfulSearch="";bool faithfulDetail;
 int faithfulFragment;
 internal AudioClip CollectionReviewFragment {private get;set;}
 internal AudioSource CollectionReviewPlayer=>ArchiveProfiles.IsTest?collectionPlayer:null;
 AudioClip FaithfulSongClip()=>Resources.Load<AudioClip>("ArchiveMusic/Official/"+six.worlds[faithfulEra].id+"/Song"+(sixSong+1));
 AudioClip FaithfulFragmentClip()=>faithfulFragment>0&&FaithfulHasMainFragment(six.worlds[faithfulEra].id,faithfulFragment)
  ?(ArchiveProfiles.IsTest&&faithfulFragment==6&&CollectionReviewFragment?CollectionReviewFragment:Resources.Load<AudioClip>("ArchiveMusic/Official/"+six.worlds[faithfulEra].id+"/Fragment"+faithfulFragment.ToString("00"))):null;
 int FaithfulSongFragmentCount()=>Enumerable.Range(sixSong*3+1,3).Count(n=>FaithfulHasMainFragment(six.worlds[faithfulEra].id,n));
 void PlayFaithfulSong(){
  var clip=FaithfulSongClip();
  if(!clip||FaithfulSongFragmentCount()!=3)return;
  ToggleFaithfulAudio(clip);
 }
 void ToggleFaithfulAudio(AudioClip clip){
  if(!clip)return;
  if(collectionPlayer.clip==clip&&collectionPlayer.isPlaying){collectionPlayer.Pause();return;}
  if(collectionPlayer.clip!=clip)collectionPlayer.clip=clip;
  collectionPlayer.Play();
 }
 readonly List<Material> faithfulPatches=new List<Material>();
 void ClearFaithfulPatches(){foreach(var m in faithfulPatches)if(m)Destroy(m);faithfulPatches.Clear();}
 void FaithfulPatch(string id,Rect dst,Rect src,Vector2? feather=null,bool matchPaper=true,Color? tint=null){
  var shader=Resources.Load<Shader>("ArchiveSixPages/FeatherPatch");
  if(!shader){CraftArt(craftRoot,id,dst,src);return;}
  var material=new Material(shader);
  material.SetFloat("_MatchPaper",matchPaper&&Page=="collection"?1:0);
  if(feather.HasValue)material.SetVector("_Feather",new Vector4(feather.Value.x,feather.Value.y,0,0));
  material.SetVector("_Source",new Vector4(src.x/1672f,1-src.yMax/941f,src.width/1672f,src.height/941f));
  material.SetVector("_Destination",new Vector4(dst.x/1672f,1-dst.yMax/941f,dst.width/1672f,dst.height/941f));
  faithfulPatches.Add(material);
  var raw=Rect(id,craftRoot,dst.x,dst.y,dst.width,dst.height).gameObject.AddComponent<RawImage>();
  raw.texture=craftAtlas;raw.material=material;raw.raycastTarget=false;
  if(tint.HasValue)raw.color=tint.Value;
 }
 int faithfulTypeFilter,faithfulStateFilter;
 bool CleanSkills=>Page=="skills"&&craftAtlas&&craftAtlas.name=="skillsClean_v2";
 void FaithfulButtonCaption(string id,string value,Rect face,int size=23){
  var control=craftRoot.Find(id);if(!control)return;
  ApprovedText(control,"按钮题字",value,face,size,craftGold,false,TextAnchor.MiddleCenter);
 }
 public int FaithfulPageIndex=>faithfulIndex;
 public int FaithfulEra=>faithfulEra;
 internal int FaithfulFragment=>faithfulFragment;
 public int FaithfulItemCount=>faithfulItems.Count;
 internal bool ReviewSkillCategoryMatches(string kind)=>faithfulItems.Count>0&&faithfulItems.All(x=>x.data.kind==kind);
 public string FaithfulSelection=>FaithfulCurrent()==null?"":FaithfulCurrent().data.id;
 bool BuildFaithfulSixPage(string page){
  if(!new[]{"collection","progress","armory","skills","bestiary","shop"}.Contains(page))return false;
  if(six==null){var json=Resources.Load<TextAsset>("ArchiveSixPages/catalog");if(!json)return false;six=JsonUtility.FromJson<SixCatalog>(json.text);}
  if(page=="shop")return BuildApprovedShop();
  if(faithfulPage!=page){faithfulPage=page;faithfulSelected=page=="armory"?2:0;faithfulIndex=0;faithfulCategory=0;faithfulSearch="";faithfulDetail=false;if(page=="collection"){faithfulEra=3;sixSong=0;faithfulFragment=0;}if(page=="bestiary")faithfulEra=8;}
  foreach(var s in craftSprites)if(s)Destroy(s);craftSprites.Clear();craftModal=null;
  craftAtlas=SixTexture("ArchiveSixPages/"+page);if(!craftAtlas)return false;
  if(page=="collection"){var cleanText=SixTexture("ArchiveSixPages/collectionCleanText_v1");if(cleanText)craftAtlas=cleanText;}
  if(page=="skills"){var cleanText=SixTexture("ArchiveSixPages/skillsClean_v2");if(cleanText)craftAtlas=cleanText;}
  craftRoot=Rect("六页原稿交互_V3",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672,900f/941,1);
  var parts=new List<CraftPart>();
  Action<string,Rect,Action> add=(id,r,a)=>parts.Add(new CraftPart(id,r,a));
  add("返回大厅",CR(1430,15,230,73),()=>Show(PageReturn));
  if(page=="collection")FaithfulCollection(parts);
  else if(page=="progress")FaithfulProgress(parts);
  else FaithfulDirectory(parts,page);
  // The visible page is assembled from separately rendered ornaments, controls,
  // cards, and fields. No full-page Image is used as an interaction facade.
  var remainder=new List<Rect>{CR(0,0,1672,941)};
  foreach(var part in parts)remainder=CraftSubtract(remainder,part.box);
  foreach(var r in remainder)CraftArt(craftRoot,"原稿装饰",r,r);
  Rect footer=page=="shop"?CR(686,885,282,42):CR(1358,877,307,51);
  Rect clean=page=="shop"?CR(988,885,282,42):CR(1092,877,266,51);
  FaithfulPatch("干净页脚",footer,clean);
  foreach(var part in parts)FaithfulButton(part.id,part.box,part.box,part.action);
  if(CleanSkills){
   SkillPager("上一页",faithfulIndex>0);
   SkillPager("下一页",(faithfulIndex+1)*12<faithfulItems.Count);
   FaithfulButtonCaption("技能说明","查看设计图",CR(88,8,149,49),25);
   FaithfulText("角色专属技能随对应内容开放",CR(1031,641,459,42),21);
  }
  if(page=="shop")ShopMasthead();
  if(page=="collection")FaithfulCollectionFields();
  else if(page=="progress")FaithfulProgressFields();
  else FaithfulDirectoryFields(page);
  FaithfulControlStates(page);
  // Keep pagination hit surfaces above catalogue decoration.
  foreach(var id in new[]{"上一页","下一页"}){
   var pager=craftRoot.Find(id);
   if(pager)pager.SetAsLastSibling();
  }
  return true;
 }
 Button FaithfulButton(string id,Rect dst,Rect src,Action action,bool enabled=true){
  var art=CraftArt(craftRoot,id,dst,src,true);var button=art.gameObject.AddComponent<Button>();button.targetGraphic=art;
  button.navigation=new Navigation{mode=Navigation.Mode.None};button.interactable=enabled;
  var c=button.colors;c.normalColor=Color.white;c.highlightedColor=new Color(1.08f,1.06f,1.02f);c.selectedColor=Color.white;c.pressedColor=new Color(.8f,.85f,.8f);c.disabledColor=Color.white;button.colors=c;
  button.onClick.AddListener(()=>{SettingsSound();action();});return button;
 }
 void FaithfulPaper(Rect r){
  // Use this approved page's own paper, never the unrelated V35 texture.
  // A single continuous sample avoids the repeated micro-tile seams.
  Rect sample=Page=="skills"?CR(1455,657,55,26):
   Page=="armory"?CR(1370,582,55,30):
   Page=="bestiary"?CR(1470,581,55,28):
   Page=="shop"?CR(1560,420,36,32):
   Page=="progress"?CR(718,380,34,30):CR(1400,307,158,35);
  FaithfulPatch("连续纸面文字底",r,sample,new Vector2(.045f,.12f));
 }
 Text FaithfulText(string text,Rect r,int size=23,bool gold=false,TextAnchor align=TextAnchor.MiddleLeft){
  var t=SixText(text,r,size,gold);t.alignment=align;t.resizeTextForBestFit=true;t.resizeTextMaxSize=size;t.resizeTextMinSize=Mathf.Max(15,size-5);return t;
 }
 void FaithfulField(string text,Rect r,int size=23){FaithfulPaper(r);FaithfulText(text,r,size);}
 void FaithfulRefresh(){Show(Page);}
 void FaithfulCollection(List<CraftPart> p){
  for(int i=0;i<9;i++){int n=i;p.Add(new CraftPart("时代"+i,CR(77,CollectionEraY(i),296,44),()=>{faithfulEra=n;ChooseCollectionSong(0);}));}
  for(int s=0;s<3;s++){
   int song=s;p.Add(new CraftPart("选择曲目"+s,CR(505,396+s*114,142,53),()=>ChooseCollectionSong(song)));
   for(int j=0;j<3;j++){int ch=s*3+j+1;var plate=CollectionChapterPlaque(ch);p.Add(new CraftPart("主片段"+ch,CR(plate.center.x-48,plate.y-81,96,plate.height+81),()=>{
    int fragmentSong=(ch-1)/3;
    if(sixSong!=fragmentSong||faithfulFragment!=ch)collectionPlayer.Stop();
    sixSong=fragmentSong;faithfulFragment=ch;faithfulDetail=true;FaithfulRefresh();
   }));}
  }
  p.Add(new CraftPart("试听归档",CR(275,776,196,56),()=>ToggleFaithfulAudio(FaithfulFragmentClip())));
  p.Add(new CraftPart("上一曲",CR(484,779,51,53),()=>ChooseCollectionSong((sixSong+2)%3)));
  p.Add(new CraftPart("播放曲目",CR(543,770,73,73),PlayFaithfulSong));
  p.Add(new CraftPart("下一曲",CR(632,779,53,53),()=>ChooseCollectionSong((sixSong+1)%3)));
  p.Add(new CraftPart("合成歌曲",CR(1133,776,190,56),()=>CraftDetails("歌曲合成","每首歌曲由三个章节主片段组成。正式音源未接入，暂不消耗片段，也不生成虚假收藏。")));
  p.Add(new CraftPart("收藏来源",CR(1337,775,182,57),()=>CraftDetails("收藏歌曲","当前只记录章节片段，正式歌曲完成合成后方可收藏。")));
 }
 float CollectionEraY(int i)=>new float[]{289,338,384,434,481,527,573,617,664}[i];
 // Register to the printed plaques. The parchment art is not a uniform grid.
 static readonly Vector2[] CollectionPlaqueOrigins={
  new Vector2(681,455),new Vector2(834,455),new Vector2(987,455),
  new Vector2(681,574),new Vector2(834,574),new Vector2(989,574),
  new Vector2(681,692),new Vector2(834,692),new Vector2(987,692)
 };
 Rect CollectionChapterPlaque(int chapter){
  var p=CollectionPlaqueOrigins[chapter-1];return CR(p.x,p.y,82,26);
 }
 void ChooseCollectionSong(int song){collectionPlayer.Stop();sixSong=song;faithfulFragment=0;faithfulDetail=true;FaithfulRefresh();}
 bool FaithfulHasMainFragment(string world,int chapter){
  return Ledger.HasMainFragment(world,chapter);
 }
 void FaithfulCollectionFields(){
  string currentWorld=six.worlds[faithfulEra].id;
  for(int chapter=1;chapter<=9;chapter++){
   bool found=FaithfulHasMainFragment(currentWorld,chapter);
   if(chapter!=faithfulFragment&&!found)continue;
   var plate=CollectionChapterPlaque(chapter);
   float cx=plate.center.x,cy=plate.y-38;
   if(chapter==faithfulFragment){
    // Highlight the existing chapter plaque, not the perimeter of the artwork.
    var skin=SixTexture("ArchiveSixPages/eraDossierClean_v1");
    if(skin){
     var badge=ApprovedArt(craftRoot,"收藏章节选中牌",skin,plate,CR(566,768,267,47),false,false,24,true);
     badge.color=new Color(.89f,.91f,.88f);
    }
    FaithfulText("第 "+chapter+" 章",CR(plate.x,plate.y+2,plate.width,23),17,true,TextAnchor.MiddleCenter);
   }
   if(found){
    // Cover only the baked question mark; leave the original chapter plate and rim intact.
    var seal=Panel(craftRoot,cx-20.5f,cy-20.5f,41,41,new Color(.075f,.22f,.20f));
    ((ArchiveRoundedImage)seal).radius=1000;
    seal.raycastTarget=false;
    var label=FaithfulText("已归档",CR(cx-26.5f,cy-20.5f,53,41),15,true,TextAnchor.MiddleCenter);
    label.name="章节归档标记"+chapter;
   }
  }
  // Selected era changes the original jade row skin, not a rectangular label.
  if(faithfulEra!=3)for(int i=0;i<9;i++){
   if(i!=3&&i!=faithfulEra)continue;
   var r=CR(77,CollectionEraY(i),296,44);var src=CR(77,i==faithfulEra?434:289,296,44);
   var art=CraftArt(craftRoot,"时代选中皮肤",r,src);art.raycastTarget=false;
   // Remove the donor row's baked title with material sampled from that same
   // donor row. Never lay a light parchment swatch over the jade selection.
   FaithfulPatch("时代文字净底",CR(121,r.y+5,77,34),CR(188,src.y+5,24,34),new Vector2(.14f,.13f),false);
   FaithfulText(six.worlds[i].name,CR(132,r.y+6,100,32),23,i==faithfulEra);
  }
  FaithfulText(six.worlds[faithfulEra].name,CR(737,224,65,31),24);
  // The reference's initial empty state is valid for a newly created archive.
  // Once a song or era is selected, only the three bordered detail fields update.
  if(faithfulDetail){
   Rect summary=CR(473,280,590,45);
   FaithfulText("已选择第 "+(sixSong+1)+" 首 · 查看章节片段与归档进度",summary,23);
   string world=currentWorld;
   string source=faithfulFragment>0?"第 "+faithfulFragment+" 章 · 主片段":"第"+(sixSong+1)+"首 · 第"+(sixSong*3+1)+"—"+(sixSong*3+3)+"章";
   FaithfulText(source,CR(1260,306,328,39),21);
   string requirement=faithfulFragment>0&&FaithfulHasMainFragment(world,faithfulFragment)?"此片段已归档":"录音成功并撤离后归档";
   FaithfulText(requirement,CR(1260,408,328,45),21);
   int found=FaithfulSongFragmentCount();
   string status=!FaithfulSongClip()?"正式音源未接入":found==3?"可播放完整曲目":"集齐片段后可播放";
   FaithfulText("已收集 "+found+" / 3 个片段\n"+status,CR(1272,633,307,55),22);
  }else{
   FaithfulText("选择歌曲或章节，查看片段与归档进度。",CR(473,280,590,45),23);
   FaithfulText("—",CR(1260,306,328,39),21);
   FaithfulText("—",CR(1260,408,328,45),21);
   FaithfulText("收集三个片段后可合成\n正式音源未接入",CR(1272,633,307,55),22);
  }
 }
 const int FaithfulRecordPageSize=2;
 int faithfulRecordPage;
 int FaithfulRecordLastPage(int count)=>Mathf.Max(0,(count-1)/FaithfulRecordPageSize);
 void FaithfulProgress(List<CraftPart> p){
  for(int i=0;i<9;i++){int n=i;p.Add(new CraftPart("时代通行"+i,CR(888+i%3*222,208+i/3*119,203,95),()=>OpenEraDossier(n)));}
  for(int i=0;i<3;i++){int n=i;p.Add(new CraftPart("记录页签"+i,CR(406+i*297,623,275,48),()=>{sixRecordTab=n;faithfulRecordPage=0;faithfulDetail=true;FaithfulRefresh();}));}
  var last=FaithfulRecordLastPage(sixRecordTab==2?Ledger.RewardHistory.Length:Ledger.Records.Length);
  faithfulRecordPage=Mathf.Clamp(faithfulRecordPage,0,last);
  if(faithfulRecordPage>0)p.Add(new CraftPart("记录上一页",CR(1510,719,39,38),()=>{faithfulRecordPage--;FaithfulRefresh();}));
  if(faithfulRecordPage<last)p.Add(new CraftPart("记录下一页",CR(1510,757,39,41),()=>{faithfulRecordPage++;FaithfulRefresh();}));
 }
 void FaithfulProgressFields(){
  if(sixRecordTab!=0){
   Rect first=CR(406,623,275,48);
   Rect active=CR(406+sixRecordTab*297,623,275,48);
   CraftArt(craftRoot,"评级签未选中",first,CR(703,623,275,48));
   FaithfulPatch("评级签净字",CR(470,635,150,30),CR(711,635,41,30));
   FaithfulText("章节评级",first,28,false,TextAnchor.MiddleCenter);
   CraftArt(craftRoot,"记录签选中",active,first);
   FaithfulPatch("选中签净字",CR(active.x+53,635,173,30),CR(421,635,34,30));
   FaithfulText(sixRecordTab==1?"挑战记录":"奖励记录",active,28,true,TextAnchor.MiddleCenter);
  }
  FaithfulProgressValue(251,Ledger.Level.ToString(),27);
  FaithfulProgressValue(302,Ledger.LevelXP+" / "+Ledger.NextLevelXP,23);
  FaithfulProgressValue(353,Ledger.Coins.ToString(),27);
  var progress=Panel(craftRoot,327,464,441*Mathf.Clamp01((float)Ledger.LevelXP/Mathf.Max(1,Ledger.NextLevelXP)),9,craftJade);progress.raycastTarget=false;
  // Keep the approved table structure; don't place several records in one line.
  var records=Ledger.Records;
  var rewards=Ledger.RewardHistory;
  if(sixRecordTab!=0){
   var headFeather=new Vector2(.13f,.15f);
   FaithfulPatch("记录表头中列",CR(795,691,78,32),CR(875,691,78,32),headFeather);
   FaithfulText(sixRecordTab==2?"经验":"通关次数",CR(735,691,198,32),23,false,TextAnchor.MiddleCenter);
   if(sixRecordTab==2){
    FaithfulPatch("记录表头左列",CR(381,691,72,32),CR(464,691,72,32),headFeather);
    FaithfulPatch("记录表头右列",CR(1178,691,134,32),CR(1314,691,134,32),headFeather);
    FaithfulText("结算",CR(327,691,180,32),23,false,TextAnchor.MiddleCenter);
    FaithfulText("金币",CR(1155,691,180,32),23,false,TextAnchor.MiddleCenter);
   }
  }
  int count=sixRecordTab==2?rewards.Length:records.Length;
  int last=FaithfulRecordLastPage(count);
  int page=Mathf.Clamp(faithfulRecordPage,0,last);
  if(page==0)FaithfulMutedRecordArrow("记录上箭头禁用",726);
  if(page==last)FaithfulMutedRecordArrow("记录下箭头禁用",760);
  if(count==0)return;
  int offset=page*FaithfulRecordPageSize;
  int shown=Mathf.Min(FaithfulRecordPageSize,count-offset);
  // Empty-state ink occupies the center only. Sample the same paper row
  // and keep the gramophone, grain and mountain wash intact around it.
  FaithfulPatch("记录区去空态",CR(674,751,324,54),CR(1028,751,324,54),new Vector2(.025f,.18f));
  if(sixRecordTab==2){
   for(int i=0;i<shown;i++){
    int index=count-1-offset-i;
    var reward=rewards[index].reward;
    FaithfulRecordRow(offset+i==0?"最近结算":reward.firstClear?"首次通关":"重复通关","经验 +"+reward.xp,"金币 +"+reward.coins,i,shown);
   }
  }else{
   var visible=records.Reverse().OrderByDescending(r=>r.lastClearedUtcTicks).Skip(offset).Take(shown);
   int i=0;
   foreach(var record in visible){
    var id=ArchiveContentCatalog.AdaptLegacyRecord(record.id)??record.id;
    var chapter=ArchiveContentCatalog.Load().chapters.FirstOrDefault(x=>x.id==id);
    string label=chapter==null?record.id:(six.worlds.FirstOrDefault(w=>w.id==chapter.worldId)?.name??chapter.worldId)+" · 第 "+chapter.number+" 章";
    string updated=record.lastClearedUtcTicks>0&&record.lastClearedUtcTicks<=DateTime.MaxValue.Ticks
     ?new DateTime(record.lastClearedUtcTicks,DateTimeKind.Utc).ToLocalTime().ToString("yyyy-MM-dd HH:mm",System.Globalization.CultureInfo.InvariantCulture):"未记录";
    FaithfulRecordRow(label,sixRecordTab==0?record.bestStars+" 星":"通关 "+record.clears+" 次",updated,i++,shown);
   }
  }
  if(count>FaithfulRecordPageSize)FaithfulText((page+1)+" / "+(last+1),CR(1426,793,79,29),16,false,TextAnchor.MiddleCenter);
 }
 void FaithfulMutedRecordArrow(string id,int y){
  Rect decal=CR(1515,y,27,29);
  FaithfulPatch(id,decal,decal,new Vector2(.17f,.18f),false,new Color(.64f,.65f,.64f));
 }
 void FaithfulProgressValue(int y,string value,int size){
  FaithfulPatch("档案数值净字"+y,CR(596,y-9,40,18),CR(642,y-9,40,18),new Vector2(.16f,.20f));
  FaithfulText(value,CR(598,y-17,166,34),size);
 }
 void FaithfulRecordRow(string left,string middle,string right,int index,int count){
  int y=count==1?754:735+index*42;
  FaithfulText(left,CR(205,y,420,41),25,false,TextAnchor.MiddleCenter);
  FaithfulText(middle,CR(675,y,321,41),25,false,TextAnchor.MiddleCenter);
  FaithfulText(right,CR(1030,y,423,41),24,false,TextAnchor.MiddleCenter);
 }
 Rect FaithfulCard(string page,int i){
  if(page=="armory")return CR(60+i%4*244,213+i/4*159,238,151);
  if(page=="skills")return CR(224+i%4*177,257+i/4*144,137,141);
  if(page=="bestiary")return CR(50+i%3*245,222+i/3*197,240,189);
  return CR(48+i%4*250,328+i/4*156,253,145);
 }
 void FaithfulPopulate(string page){
  faithfulItems.Clear();
  // Use only the project's real catalogues, never the mockup's illustrative inventory.
  if(page=="armory")for(int i=0;i<ArchiveLoadout.Ids.Length;i++)faithfulItems.Add(new FaithfulItem{data=new SixEntry{id=ArchiveLoadout.Ids[i],name=ArchiveLoadout.Name(ArchiveLoadout.Ids[i]),kind="已实装武器",img="ArchiveUI/V60_"+new[]{"Fists","Dagger","Blade","Projector"}[i]+"Concept"}});
  IEnumerable<SixEntry> rest=page=="armory"?six.weapons:page=="skills"?six.skills:page=="bestiary"?six.guards.Where(x=>x.era==six.worlds[faithfulEra].id):faithfulCategory==1?six.roles:faithfulCategory==2?six.skills:six.weapons;
  if(page=="skills"){
   if(faithfulCategory!=0)faithfulItems.RemoveAll(f=>f.data.kind!=(faithfulCategory==1?"主动技能":"被动技能"));
   rest=rest.Where(x=>faithfulCategory==0||x.kind==(faithfulCategory==1?"主动技能":"被动技能"));
   if(sixOwner!=""){faithfulItems.Clear();rest=rest.Where(x=>x.owner==sixOwner);}
  }
  if(page=="shop"&&faithfulCategory==0){
   rest=rest.Concat(new[]{new SixEntry{id="recorder_head",name="精密拾音头",kind="装备"},new SixEntry{id="quiet_boots",name="隔振靴",kind="装备"},new SixEntry{id="pulse_coil",name="脉冲线圈",kind="装备"},new SixEntry{id="medkit",name="医疗包",kind="消耗品"}});
  }
  foreach(var x in rest)faithfulItems.Add(new FaithfulItem{data=x});
  if(page=="skills"&&faithfulCategory!=2&&sixOwner=="")
   for(int i=0;i<catalogSkillIds.Length;i++)
    faithfulItems.Insert(i,new FaithfulItem{data=new SixEntry{id=catalogSkillIds[i],name=catalogSkillNames[i],kind="主动技能",info=SixSkillDescription(i),img="ArchiveUI/V61_"+new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo"}[i]+"Concept"}});
  if(faithfulSearch.Length>0)faithfulItems.RemoveAll(f=>(f.data.name+" "+f.data.owner).IndexOf(faithfulSearch,StringComparison.OrdinalIgnoreCase)<0);
  if(page=="armory"&&faithfulTypeFilter>0)faithfulItems.RemoveAll(f=>faithfulTypeFilter==1?!ArchiveLoadout.Ids.Contains(f.data.id):ArchiveLoadout.Ids.Contains(f.data.id));
  if(page=="shop"&&faithfulStateFilter>0)faithfulItems.RemoveAll(f=>faithfulStateFilter==1?!craftItems.Contains(f.data.id):craftItems.Contains(f.data.id));
 }
 void FaithfulDirectory(List<CraftPart> p,string page){
  FaithfulPopulate(page);int count=page=="bestiary"?9:12;
  faithfulIndex=Mathf.Clamp(faithfulIndex,0,Mathf.Max(0,(faithfulItems.Count-1)/count));faithfulSelected=Mathf.Clamp(faithfulSelected,0,Mathf.Max(0,faithfulItems.Count-1));
  for(int i=0;i<count;i++){int item=faithfulIndex*count+i;if(item>=faithfulItems.Count)continue;int n=item;p.Add(new CraftPart("条目"+i,FaithfulCard(page,i),()=>{faithfulSelected=n;faithfulDetail=n!=0;FaithfulRefresh();}));}
  float y=page=="skills"?688:page=="armory"?687:page=="shop"?807:817;
  float left=page=="skills"?358:page=="armory"?368:289;
  float right=page=="skills"?645:page=="armory"?561:693;
  if(page!="bestiary"||faithfulItems.Count>count){
   float pw=page=="skills"?128:151,ph=page=="skills"?38:41;
   p.Add(new CraftPart("上一页",CR(left,y,pw,ph),()=>{if(faithfulIndex>0){faithfulIndex--;faithfulSelected=faithfulIndex*count;FaithfulRefresh();}}));
   p.Add(new CraftPart("下一页",CR(right,y,pw,ph),()=>{if((faithfulIndex+1)*count<faithfulItems.Count){faithfulIndex++;faithfulSelected=faithfulIndex*count;FaithfulRefresh();}}));
  }
    if(page=="bestiary")for(int i=0;i<9;i++){int n=i;p.Add(new CraftPart("时代筛选"+i,CR(58+i*78.6f,150,78,52),()=>{faithfulEra=n;faithfulIndex=0;faithfulSelected=0;faithfulDetail=n!=8;FaithfulRefresh();}));}
  if(page=="skills"){
   for(int i=0;i<3;i++){int n=i;p.Add(new CraftPart("技能类别"+i,CR(224+i*158,194,154,48),()=>{faithfulCategory=n;faithfulIndex=0;faithfulSelected=0;faithfulDetail=true;FaithfulRefresh();}));}
   p.Add(new CraftPart("所属角色筛选",CR(697,194,180,48),FaithfulOwner));
   p.Add(new CraftPart("技能说明",CR(950,548,257,68),()=>FaithfulInspect(page)));
   p.Add(new CraftPart("装备技能",CR(1234,548,280,68),FaithfulEquipSkill));
   for(int i=0;i<4;i++){
    int n=i;
    p.Add(new CraftPart(i<2?"主动槽"+i:"被动槽"+(i-2),CR(210+i*330,738,309,96),()=>{
     if(n<2){sixSlot=n;FaithfulRefresh();return;}
     if(!CraftSafe())return;
     if(Ledger.TogglePassive(n==2?"light":"steady"))FaithfulRefresh();
     else CraftDetails("保存失败","原有被动配置保持不变。");
    }));
   }
  }else if(page=="armory"){
   p.Add(new CraftPart("武器装备",CR(1055,756,286,82),FaithfulEquipWeapon));
   p.Add(new CraftPart("查看参考图",CR(1364,761,253,77),()=>FaithfulInspect(page)));
   p.Add(new CraftPart("武器槽0",CR(529,745,230,99),()=>LoadoutDetailCard(false)));
   p.Add(new CraftPart("武器槽1",CR(777,745,243,99),()=>LoadoutDetailCard(true)));
   p.Add(new CraftPart("类型筛选",CR(563,153,191,42),()=>{faithfulTypeFilter=(faithfulTypeFilter+1)%3;faithfulSelected=0;faithfulIndex=0;FaithfulRefresh();}));
  }else if(page=="shop"){
   for(int i=0;i<3;i++){int n=i==0?1:i==1?2:0;p.Add(new CraftPart("商城类别"+i,CR(140+i*300,189,255,52),()=>{faithfulCategory=n;faithfulIndex=0;faithfulSelected=0;faithfulDetail=true;FaithfulRefresh();}));}
   p.Add(new CraftPart("购买商品",CR(1172,690,372,82),FaithfulPurchase));
   p.Add(new CraftPart("购买记录",CR(1258,810,282,40),()=>CraftDetails("购买与奖励记录",CraftRecords()+"\n"+CraftInventorySummary())));
   p.Add(new CraftPart("商品筛选",CR(548,262,181,38),()=>CraftDetails("商品类别","顶部可选择角色、技能和武器。现有装备和消耗品仍在武器页末尾。")));
   p.Add(new CraftPart("商品状态",CR(835,262,180,38),()=>{faithfulStateFilter=(faithfulStateFilter+1)%3;faithfulIndex=0;faithfulSelected=0;FaithfulRefresh();}));
  }
 }
 void FaithfulControlStates(string page){
  if(page=="collection"){
   var song=FaithfulSongFragmentCount()==3?FaithfulSongClip():null;
   var fragment=FaithfulFragmentClip();
   var clip=song?song:fragment;
   bool canPlay=clip;
   foreach(var id in new[]{"试听归档","播放曲目","合成歌曲","收藏来源"}){
    var ctl=craftRoot.Find(id)?.GetComponent<Button>();if(!ctl)continue;
    ctl.interactable=(id=="播放曲目"&&song)||(id=="试听归档"&&fragment);var c=ctl.colors;c.disabledColor=new Color(.68f,.65f,.60f);ctl.colors=c;
   }
   FaithfulPatch("原固定滑块净底",CR(702,807,287,26),CR(702,827,287,8));
   var track=Rect("歌曲进度条",craftRoot,710,806,267,30);
   var slider=track.gameObject.AddComponent<Slider>();
   var backing=Panel(track,0,15,267,4,new Color(.16f,.12f,.08f));backing.raycastTarget=false;
   var handleRange=Rect("滑块行程",track,6,0,255,30);
   var handlePosition=Rect("滑块位置",handleRange,0,0,0,0);
   var handle=Panel(handlePosition,-6.5f,8.5f,13,13,canPlay?craftGold:new Color(.46f,.37f,.24f));
   handle.raycastTarget=false;
   ((ArchiveRoundedImage)handle).radius=1000;
   var hit=track.gameObject.AddComponent<Image>();hit.color=Color.clear;hit.raycastTarget=canPlay;
   slider.handleRect=handlePosition;slider.targetGraphic=handle;slider.interactable=canPlay;
   if(canPlay){
    slider.maxValue=clip.length;
    slider.onValueChanged.AddListener(t=>{
     var target=collectionPlayer.clip==fragment&&fragment?fragment:clip;
     if(collectionPlayer.clip!=target)collectionPlayer.clip=target;
     collectionPlayer.time=Mathf.Min(t,Mathf.Max(0,target.length-.02f));
    });
    var timeBox=CR(981,788,113,35);
    FaithfulPatch("播放时间净底",timeBox,CR(986,816,90,9),new Vector2(.025f,.06f));
    var timeLabel=FaithfulText("",timeBox,16,true,TextAnchor.MiddleCenter);
    track.gameObject.AddComponent<ArchiveCollectionSeekDisplay>().Bind(slider,collectionPlayer,clip,fragment,timeLabel);
   }
   return;
  }
  Action<string,bool> set=(id,on)=>{var t=craftRoot.Find(id);if(!t)return;var b=t.GetComponent<Button>();if(b){b.interactable=on;var colors=b.colors;colors.disabledColor=new Color(.62f,.60f,.55f);b.colors=colors;}};
  int size=page=="bestiary"?9:12;
  if(CleanSkills)foreach(string id in new[]{"上一页","下一页"}){
   var pager=craftRoot.Find(id)?.GetComponent<Button>();
   if(pager)pager.transition=Selectable.Transition.None;
  }
  set("上一页",faithfulIndex>0);set("下一页",(faithfulIndex+1)*size<faithfulItems.Count);
  var selected=FaithfulCurrent();
  if(page=="armory"){
   string weaponId=selected?.data.id;
   bool valid=ArchiveLoadout.ValidWeapon(weaponId);
   bool equipped=valid&&(weaponId=="projector"?Ledger.RangedWeapon:Ledger.MeleeWeapon)==weaponId;
   bool available=valid&&Ledger.HasWeapon(weaponId);
   FaithfulAction("武器装备",CR(1055,756,286,82),selected==null?"请选择武器":!valid?"仅供查看":equipped?"已装备":available?"装备":"尚未解锁",available&&!equipped);
   if(faithfulTypeFilter>0){Rect r=CR(568,160,162,29);CraftArt(craftRoot,"筛选状态底",r,CR(175,712,100,22));FaithfulText(faithfulTypeFilter==1?"已实装":"设计档案",r,21,true,TextAnchor.MiddleCenter);}
  }
  if(page=="skills"){
   Rect actorName=CR(396,111,120,39);
   if(!CleanSkills)FaithfulPatch("当前出战名净底",actorName,CR(478,116,28,30),new Vector2(.025f,.08f));
   var actor=six.roles.FirstOrDefault(x=>x.id==CurrentChapterActor||x.id.StartsWith(CurrentChapterActor+"_",StringComparison.Ordinal));
   FaithfulText(actor?.name??"未配置",actorName,23,true,TextAnchor.MiddleCenter).name="当前出战角色显示";
   if(actor!=null){
    var portrait=new SixEntry{id="current-actor-"+CurrentChapterActor,img="CharacterArchive/"+CurrentChapterActor+"/Portrait"};
    var avatar=FaithfulImage(portrait,CR(197,102,65,65),true,true,.21f);
    if(avatar)avatar.uvRect=new Rect(.3425f,.79f,.315f,.21f);
   }
   bool valid=selected!=null&&ArchiveV20Progression.ValidSkill(selected.data.id), ready=valid&&Ledger.HasSkill(selected.data.id);
   bool equipped=ready&&Ledger.ActiveSkill(sixSlot)==selected.data.id;
   set("技能说明",selected!=null);
   if(CleanSkills)foreach(string id in new[]{"上一页","下一页"}){
    var pager=craftRoot.Find(id);if(!pager)continue;
    var b=pager.GetComponent<Button>();b.transition=Selectable.Transition.None;
    var title=pager.Find("按钮题字")?.GetComponent<Text>();
    if(title)title.color=b.interactable?craftGold:new Color(.44f,.31f,.19f);
   }
   FaithfulAction("装备技能",CR(1234,548,280,68),selected==null?"请选择技能":equipped?"已装入当前槽":ready?"装入主动槽 "+(sixSlot+1):valid?"尚未解锁":"暂不可配置",ready&&!equipped);
   for(int i=0;i<4;i++){
    Rect slot=CR(334+i*333,798,159,30);
    bool passive=i>=2, active=passive?Ledger.HasPassive(i==2?"light":"steady"):i==sixSlot;
    string skillId=passive?null:Ledger.ActiveSkill(i);
    string slotText=passive?(i==2?"轻装":"稳握")+(active?" · 开启":" · 关闭"):ArchiveV20Progression.SkillName(skillId);
    if(!CleanSkills)FaithfulPatch("技能槽净底"+i,slot,CR(1180,685,174,20));
    if(CleanSkills){
     string title=passive?"被动槽"+(i==2?"一":"二"):ArchiveBindings.Key(Ledger.Options,i==0?"active1":"active2")+"  主动槽"+(i==0?"一":"二");
     var slotHeading=FaithfulText(title,CR(332+i*333,750,188,38),22,false,TextAnchor.MiddleCenter);
     if(!passive&&i==sixSlot){slotHeading.color=new Color(.08f,.29f,.24f);slotHeading.fontStyle=FontStyle.Bold;}
    }
    var label=FaithfulText(slotText,slot,18,false,TextAnchor.MiddleCenter);
    label.name=passive?"被动槽技能显示"+(i-2):"主动槽技能显示"+i;
    int artIndex=Array.IndexOf(catalogSkillIds,skillId);
    if(artIndex>=0){
     string art="ArchiveUI/V61_"+new[]{"Cloak","Quiet","Decoy","Pulse","Parry","Echo"}[artIndex]+"Concept";
     var entry=new SixEntry{id="active-slot-"+i,img=art};
     if(CleanSkills)SkillDisc(craftRoot,"目录图像_"+entry.id,SixTexture(art),CR((i==0?263:589)-37,782-37,74,74));
     else FaithfulImage(entry,CR(224+i*333,745,85,78),true,true);
    }
    if(active&&!CleanSkills){
     var ring=Rect(passive?"已启用被动槽铜环":"当前主动槽铜环",craftRoot,216+i*333,737,101,94).gameObject.AddComponent<ArchiveSkillSelectionRing>();
     ring.raycastTarget=false;ring.color=craftGold;
    }
   }
   for(int i=0;i<3;i++)FaithfulTab("技能类别"+i,CR(224+i*158,194,154,48),new[]{"全部","主动","被动"}[i],i==faithfulCategory);
   if(CleanSkills){
    FaithfulText(string.IsNullOrEmpty(sixOwner)?"所属角色":sixOwner,CR(707,200,140,36),21,false,TextAnchor.MiddleCenter).name="技能筛选角色显示";
   }else if(!string.IsNullOrEmpty(sixOwner)){
    var ownerBox=CR(715,201,113,31);
    FaithfulPatch("角色筛选文字净底",ownerBox,CR(714,202,15,27),new Vector2(.07f,.11f));
    var ownerLabel=FaithfulText(sixOwner,ownerBox,21,false,TextAnchor.MiddleCenter);
    ownerLabel.name="技能筛选角色显示";
    ownerLabel.resizeTextForBestFit=true;ownerLabel.resizeTextMinSize=14;ownerLabel.resizeTextMaxSize=21;
   }
   int first=faithfulIndex*12;
   if(faithfulSelected>=first&&faithfulSelected<first+12&&!CleanSkills){
    Rect card=FaithfulCard(page,faithfulSelected-first);
    var ring=Rect("技能选中铜环",craftRoot,card.x+5,card.y,126,118).gameObject.AddComponent<ArchiveSkillSelectionRing>();ring.raycastTarget=false;ring.color=craftGold;
   }
  }
  if(page=="bestiary")for(int i=0;i<9;i++)FaithfulTab("时代筛选"+i,CR(58+i*78.6f,150,78,52),six.worlds[i].name,i==faithfulEra);
  if(page=="shop"){
   for(int i=0;i<3;i++)ShopTab("商城类别"+i,CR(140+i*300,189,255,52),new[]{"角色","技能","武器"}[i],faithfulCategory==(i==0?1:i==1?2:0));
   bool live=selected!=null&&craftItems.Contains(selected.data.id);
   FaithfulAction("购买商品",CR(1172,690,372,82),live?"购买 · "+ArchiveV20Progression.Price(selected.data.id)+" 金币":"暂未开放",live);
   if(faithfulStateFilter>0){Rect r=CR(843,267,145,28);CraftArt(craftRoot,"商品筛选底",r,CR(105,813,60,20));FaithfulText(faithfulStateFilter==1?"正式商品":"设计档案",r,20,true,TextAnchor.MiddleCenter);}
  }
 }
 void FaithfulAction(string id,Rect box,string label,bool enabled){
  var target=craftRoot.Find(id);if(!target)return;
  var button=target.GetComponent<Button>();
  if(CleanSkills){
   button.interactable=enabled;
   button.transition=Selectable.Transition.None;
   // The atlas already includes the paper around the bevel. Tinting the sprite
   // colors that paper as well, creating a visible rectangle on the scroll.
   target.GetComponent<Image>().color=Color.white;
   var caption=ApprovedText(target,"操作状态_"+id,label,CR(98,8,163,49),23,
     enabled?new Color(1f,.89f,.65f):new Color(.68f,.61f,.50f),false,TextAnchor.MiddleCenter);
   caption.raycastTarget=false;
   caption.resizeTextForBestFit=true;caption.resizeTextMinSize=17;caption.resizeTextMaxSize=23;
   return;
  }
  var skin=ApprovedArt(craftRoot,"操作牌_"+id,ApprovedTexture("Profile",true),box,enabled?CR(1040,607,416,96):CR(1116,716,263,66),false,true,22,true);
  button.targetGraphic=skin;button.interactable=enabled;
  FaithfulText(label,box,28,true,TextAnchor.MiddleCenter).name="操作状态_"+id;
 }
 void FaithfulTab(string id,Rect box,string label,bool selected){
  if(id.StartsWith("时代筛选",StringComparison.Ordinal)){
   Rect skin=CR(58+(selected?8:0)*78.6f,150,78,52);
   var clean=SixTexture("ArchiveSixPages/bestiaryControlsClean_v2");
   if(clean){
    Rect state=selected?CR(666,145,95,58):CR(135,147,77,54);
    ApprovedArt(craftRoot,(selected?"时代青玉选中_":"时代木纹未选_")+id,clean,box,state);
    FaithfulText(label,box,23,true,TextAnchor.MiddleCenter);return;
   }
   CraftArt(craftRoot,(selected?"时代青玉选中_":"时代木纹未选_")+id,box,skin);
   var inset=Panel(craftRoot,box.x+11,box.y+10,57,34,selected?new Color(.055f,.16f,.145f):new Color(.082f,.058f,.032f));
   inset.name="时代页签净字_"+id;((ArchiveRoundedImage)inset).radius=4;inset.raycastTarget=false;
   FaithfulText(label,box,23,true,TextAnchor.MiddleCenter);
   return;
  }
  if(id.StartsWith("技能类别",StringComparison.Ordinal)){
   Rect skin=CR(selected?224:382,194,154,48);
   CraftArt(craftRoot,(selected?"技能分类选中_":"技能分类底_")+id,box,skin);
   if(!CleanSkills)FaithfulPatch("技能分类净字_"+id,CR(box.x+41,box.y+7,72,32),CR(skin.x+22,skin.y+11,18,25),new Vector2(.09f,.13f));
   FaithfulText(label,box,23,selected,TextAnchor.MiddleCenter);
   return;
  }
  // Keep the approved page's own tab shape, typography and ornament.
  // Do not substitute the unrelated profile page's carved wooden plaque.
  var art=CraftArt(craftRoot,"分类原样_"+id,box,box);
  art.raycastTarget=false;
  if(selected){
   var edge=Rect("分类选中_"+id,craftRoot,box.x,box.y,box.width,box.height).gameObject.AddComponent<ArchiveFocusAccent>();
   edge.raycastTarget=false;edge.color=new Color(.82f,.65f,.30f,.85f);
  }
 }
 void FaithfulDirectoryFields(string page){
  int count=page=="bestiary"?9:12;
  var armoryCardInterior=page=="armory"?SixTexture("ArchiveSixPages/armoryCardInterior_v1"):null;
  for(int i=0;i<count;i++){
   int index=faithfulIndex*count+i;Rect box=FaithfulCard(page,i);
   if(index>=faithfulItems.Count){
    if(page=="skills"&&CleanSkills){
     SkillPlaqueText("暂无条目",box,i,17).name="技能空槽"+i;
     continue;
    }
    if(page=="armory"){
     FaithfulArmoryCardBase(armoryCardInterior,box);
     SixFrame(box,FaithfulCard(page,1));
    }else if(page=="shop"){ShopCleanPaper(box);SixFrame(box,FaithfulCard(page,1));}
    else if(page=="skills")FaithfulPaper(box);
    else CraftArt(craftRoot,"空目录位",box,CR(805,116,20,15));
    continue;
   }
   var item=faithfulItems[index];
   if(page=="bestiary"){
    var identity=GuardDossier(item.data.id)?.id;
    var card=identity==null?null:SixTexture("ArchiveSixPages/cards/guardAtlas/"+identity);
    if(card){
     // Keep the delivered frame, portrait and lettering at their authored ratio.
     float w=box.width-4,h=Mathf.Min(box.height-4,w*card.height/card.width);
     w=Mathf.Min(w,h*card.width/card.height);
     var fitted=CR(box.center.x-w*.5f,box.center.y-h*.5f,w,h);
     CraftArt(craftRoot,"守卫卡槽暗木",box,CR(781,131,10,489));
     ApprovedArt(craftRoot,"守卫选角卡_"+identity,card,fitted,CR(0,0,1672,941));
     if(index==faithfulSelected){
      var focus=Rect("守卫选中铜角",craftRoot,fitted.x,fitted.y,fitted.width,fitted.height).gameObject.AddComponent<ArchiveFocusAccent>();
      focus.raycastTarget=false;
     }
     continue;
    }
   }
   {
    if(page=="skills"){if(!CleanSkills)FaithfulPatch("统一技能纸底",box,CR(915,580,30,115));}else if(page=="armory"){
     FaithfulArmoryCardBase(armoryCardInterior,box);
    }
    else FaithfulPaper(CR(box.x+6,box.y+5,box.width-12,box.height-10));
    if(page=="skills"){
     if(CleanSkills){
      float cx=289+i%4*176,cy=i<4?316:i<8?463:603;
      bool framed=item.data.img!=null&&item.data.img.StartsWith("ArchiveSixPages/cards/skills",StringComparison.Ordinal);
      SkillDisc(craftRoot,"目录图像_"+item.data.id,SixTexture(item.data.img),CR(cx-51,cy-51,102,102),framed?1.25f:1f);
     }else FaithfulImage(item.data,CR(box.x+8,box.y+2,119,113),true,true);
     if(!CleanSkills){var ring=Rect("技能铜边",craftRoot,box.x+7,box.y+1,121,115).gameObject.AddComponent<ArchiveSkillSelectionRing>();ring.color=new Color(.65f,.43f,.20f);ring.raycastTarget=false;}
     // Use the parchment name plate and its gold edge, not a wood button.
     if(!CleanSkills){CraftArt(craftRoot,"技能名牌",CR(box.x,box.y+111,137,30),CR(224,369,137,30));FaithfulPaper(CR(box.x+14,box.y+115,109,21));}
     var name=CleanSkills?SkillPlaqueText(item.data.name,box,i,18):FaithfulText(item.data.name,CR(box.x+8,box.y+111,121,30),18,false,TextAnchor.MiddleCenter);
     if(CleanSkills&&index==faithfulSelected){name.fontStyle=FontStyle.Bold;name.color=new Color(.09f,.29f,.25f);}
    }else if(page=="bestiary"){
     FaithfulImage(item.data,CR(box.x+6,box.y+6,box.width*.61f,box.height-12),true,false,.67f);
     FaithfulText(item.data.name,CR(box.x+box.width*.65f,box.y+35,box.width*.30f,66),19);
     FaithfulText(item.data.kind,CR(box.x+box.width*.65f,box.y+116,box.width*.30f,42),16);
     SixFrame(box,FaithfulCard(page,index==faithfulSelected?0:1));
    }else if(page=="shop"){
     ShopProductCard(item.data,box,index==faithfulSelected);
    }else{
     FaithfulWeaponImage(item.data,CR(box.x+9,box.y+8,box.width-18,box.height-45));
     SixFrame(box,FaithfulCard(page,index==faithfulSelected?0:1));
     Rect plate=CR(box.x+16,box.yMax-34,box.width-32,28);
     var skin=ApprovedArt(craftRoot,"目录名牌",ApprovedTexture("Profile",true),plate,CR(1116,716,263,66),false,true,13,true);
     var name=FaithfulText(item.data.name,CR(plate.x+6,plate.y,plate.width-12,plate.height),18,true,TextAnchor.MiddleCenter);
     name.resizeTextForBestFit=true;name.resizeTextMinSize=13;name.resizeTextMaxSize=18;
    }
   }
  }
  Rect search=page=="armory"?CR(80,159,457,30):page=="shop"?CR(80,263,353,34):UnityEngine.Rect.zero;
  if(search.width>0){
   if(page=="armory")FaithfulPatch("武器搜索净底",CR(119,159,403,29),CR(294,159,225,29),new Vector2(.02f,.10f));
   if(page=="shop")CraftArt(craftRoot,"商城搜索净底",CR(130,266,299,27),CR(300,266,125,27));
   var rt=Rect("目录搜索",craftRoot,search.x,search.y,search.width,search.height);var hit=rt.gameObject.AddComponent<Image>();hit.color=Color.clear;
   float inset=page=="armory"?45:page=="shop"?51:5;
   var input=rt.gameObject.AddComponent<InputField>();input.textComponent=CraftText(rt,"",inset,0,search.width-inset-5,search.height,20,craftGold);
   if(page=="armory")input.placeholder=CraftText(rt,"搜索武器名称…",inset,0,search.width-inset-5,search.height,20,new Color(.73f,.59f,.40f));
   if(page=="shop")input.placeholder=CraftText(rt,"搜索"+(faithfulCategory==1?"角色":faithfulCategory==2?"技能":"武器或物资")+"…",inset,0,search.width-inset-5,search.height,20,new Color(.73f,.59f,.40f));
   input.SetTextWithoutNotify(faithfulSearch);
   string searchPage=page;
   input.onEndEdit.AddListener(v=>{
    string query=(v??"").Trim();
    if(Page!=searchPage||faithfulSearch==query)return;
    faithfulSearch=query;faithfulIndex=0;faithfulSelected=0;faithfulDetail=true;FaithfulRefresh();
   });
  }
  if(faithfulItems.Count==0){
   Rect empty=page=="armory"?CR(1080,163,518,526):page=="shop"?CR(1120,145,472,468):page=="skills"?CR(945,209,585,307):CR(1113,141,486,689);
   if(page=="shop")ShopCleanPaper(CR(1093,130,541,669));
   else if(!CleanSkills)FaithfulPaper(empty);
   FaithfulText("没有符合条件的内容\n请调整搜索或筛选条件。",empty,26,false,TextAnchor.MiddleCenter);
   return;
  }
  FaithfulDetail(page,faithfulItems[faithfulSelected]);
  if(page!="bestiary"||faithfulItems.Count>count){
   float y=page=="skills"?694:page=="armory"?689:810;float x=page=="skills"?505:page=="armory"?735:516;
   Rect number=CR(x,y,110,31);
   if(page=="skills"){if(!CleanSkills)FaithfulPaper(number);}else CraftArt(craftRoot,"页码底",number,page=="shop"?CR(859,814,80,18):CR(778,717,80,18));
   if(CleanSkills)ApprovedText(craftRoot,"技能页码",(faithfulIndex+1)+" / "+Mathf.Max(1,(faithfulItems.Count+count-1)/count),CR(501,691,119,27),21,craftInk,false,TextAnchor.MiddleCenter);
   else FaithfulText((faithfulIndex+1)+" / "+Mathf.Max(1,(faithfulItems.Count+count-1)/count),number,22,page!="skills",TextAnchor.MiddleCenter);
  }
  if(page=="armory"){
   foreach(int slot in new[]{0,1}){
    Rect field=CR(548+slot*251,782,190,40);
    CraftArt(craftRoot,"配装槽底",field,CR(180,765,100,28));
    string weapon=slot==0?Ledger.MeleeWeapon:Ledger.RangedWeapon;
    FaithfulText(string.IsNullOrEmpty(weapon)?"未装备":ArchiveLoadout.Name(weapon),field,22,true,TextAnchor.MiddleCenter).name="武器槽显示"+slot;
   }
  }
 }
 Text SkillPlaqueText(string label,Rect box,int slot,int size){
  float y=slot<4?367:slot<8?508:645;
  return FaithfulText(label,CR(box.x+8,y,115,28),size,false,TextAnchor.MiddleCenter);
 }
 void SkillDisc(Transform parent,string id,Texture2D texture,Rect disc,float zoom=1f){
  if(!texture)return;
  var holder=Rect("技能圆形边界",parent,disc.x,disc.y,disc.width,disc.height);
  var mask=holder.gameObject.AddComponent<ArchiveRoundedImage>();
  mask.radius=1000;mask.raycastTarget=false;
  holder.gameObject.AddComponent<Mask>().showMaskGraphic=false;
  var raw=Rect(id,holder,0,0,disc.width,disc.height).gameObject.AddComponent<RawImage>();
  float side=Mathf.Min(texture.width,texture.height)/zoom,w=side/texture.width,h=side/texture.height;
  raw.texture=texture;raw.uvRect=new Rect((1-w)*.5f,(1-h)*.5f,w,h);raw.raycastTarget=false;
 }
 void FaithfulArmoryCardBase(Texture2D interior,Rect box){
  if(interior)ApprovedArt(craftRoot,"武器卡暖木底",interior,box,CR(0,0,1672,941));
  else Panel(craftRoot,box.x,box.y,box.width,box.height,new Color(.065f,.043f,.022f)).raycastTarget=false;
 }
 void FaithfulWeaponImage(SixEntry entry,Rect rect){
  if(entry.id=="fists"){
   bool spread=rect.width>300;
   FaithfulText("未持武器",rect,spread?31:19,!spread,TextAnchor.MiddleCenter).name="徒手状态说明";
   return;
  }
  var reference=AtlasView(AtlasWeaponKey(entry.id),"front");
  if(reference){GuardFit(craftRoot,"目录图像_"+entry.id,reference,rect);return;}
  // A separate presentation derivative never replaces the original reference sheet.
  var cutout=SixTexture("ArchiveSixPages/weaponCutouts/"+System.IO.Path.GetFileName(entry.img));
  FaithfulImage(entry,rect,false,false,1,cutout);
 }
 RawImage FaithfulImage(SixEntry entry,Rect r,bool cover,bool circle,float topFraction=1,Texture2D artwork=null){
  var t=artwork?artwork:SixTexture(entry.img);if(!t)return null;
  var holder=Rect("目录图像容器",craftRoot,r.x,r.y,r.width,r.height);
  if(circle){var mask=holder.gameObject.AddComponent<ArchiveRoundedImage>();mask.radius=1000;mask.raycastTarget=false;holder.gameObject.AddComponent<Mask>().showMaskGraphic=false;}
  var im=Rect("目录图像_"+entry.id,holder,0,0,r.width,r.height).gameObject.AddComponent<RawImage>();im.texture=t;im.raycastTarget=false;
  float desired=r.width/r.height,ratio=(float)t.width/t.height;
  float uvw=1,uvh=Mathf.Clamp(topFraction,.1f,1);ratio/=uvh;
  if(cover){if(ratio>desired)uvw=desired/ratio;else uvh*=ratio/desired;}
  else{var fit=im.gameObject.AddComponent<AspectRatioFitter>();fit.aspectMode=AspectRatioFitter.AspectMode.FitInParent;fit.aspectRatio=(float)t.width/t.height;im.rectTransform.pivot=new Vector2(.5f,.5f);im.rectTransform.anchoredPosition=Vector2.zero;}
  im.uvRect=new Rect((1-uvw)/2,1-uvh,uvw,uvh);
  return im;
 }
 FaithfulItem FaithfulCurrent(){return faithfulItems.Count==0?null:faithfulItems[Mathf.Clamp(faithfulSelected,0,faithfulItems.Count-1)];}
 void FaithfulInspect(string page){
  var x=FaithfulCurrent();if(x==null)return;
  if(page=="skills"){
   bool configured=ArchiveV20Progression.ValidSkill(x.data.id)||x.data.id=="light"||x.data.id=="steady";
   SkillDetailCard(x.data.name,string.IsNullOrEmpty(x.data.owner)?"技能系统":"技能系统 / "+x.data.owner,x.data.kind,
    x.data.info??(configured?"此技能可在技能系统配置。":"此处展示技能设计图，具体效果尚未接入。"),SixTexture(x.data.img),true,configured);return;
  }
  if(page=="armory"){
   if(x.data.id=="fists"){
    CraftDetails("徒手","未持武器时的默认近身攻击。\n伤害 "+ArchiveLoadout.Damage(x.data.id)+" · 范围 "+ArchiveLoadout.Reach(x.data.id)+" 米");
    return;
   }
   string id=AtlasWeaponKey(x.data.id);
   if(AtlasView(id,"front")){FaithfulWeaponView(x.data,id,0);return;}
  }
  var dossier=page=="bestiary"?GuardDossier(x.data.id):null;
  string detail=dossier==null?(x.data.info??"设计档案，专属内容以实际章节接入为准。"):
   dossier.background+"\n特点："+dossier.trait+"\n应对："+dossier.counter+"\n"+
   string.Join("\n",dossier.skills.Select(s=>s.name+"："+s.description))+"\n以上为设定档案，实际运行效果以已接入章节为准。";
  CraftDetails(x.data.name,x.data.kind+"\n"+(x.data.owner??"")+"\n"+detail);
  var img=SixTexture(x.data.img);
  if(img&&dossier==null){
   foreach(var s in craftModal.GetComponentsInChildren<ScrollRect>())s.gameObject.SetActive(false);
   var bounds=Rect("完整设计图边界",craftModal,470,270,700,400);
   float width=Mathf.Min(700f,400f*img.width/img.height);
   float height=width*img.height/img.width;
   var view=Rect("完整设计图",bounds,(700f-width)*.5f,(400f-height)*.5f,width,height);
   var raw=view.gameObject.AddComponent<RawImage>();raw.texture=img;raw.raycastTarget=false;
  }
 }
 void FaithfulDetail(string page,FaithfulItem item){
  if(page=="shop"){ShopProductDetail(item.data);return;}
  Rect area=page=="skills"?CR(945,209,585,307):page=="bestiary"?CR(1113,141,486,689):page=="armory"?CR(1080,163,518,526):CR(1120,145,472,468);
  var guardPlate=page=="bestiary"?SixTexture("ArchiveSixPages/bestiaryDetailClean_v1"):null;
  var armoryPlate=page=="armory"?SixTexture("ArchiveSixPages/armoryDetailClean_v1"):null;
  if(armoryPlate){
   Rect panel=CR(1035,142,607,577);
   ApprovedArt(craftRoot,"武器详情无字原稿",armoryPlate,panel,panel);
   bool live=ArchiveLoadout.ValidWeapon(item.data.id);
   var title=FaithfulText(item.data.name,CR(1090,157,418,60),42);
   title.fontStyle=FontStyle.Bold;
   FaithfulWeaponImage(item.data,CR(1143,212,431,140));
   FaithfulText(live?"伤害 "+ArchiveLoadout.Damage(item.data.id)+"  ·  范围 "+ArchiveLoadout.Reach(item.data.id)+" 米":item.data.owner??"设计档案",CR(1096,362,480,34),21);
   string attack=item.data.id=="projector"?"远程声束":item.data.id=="fists"?"近身徒手攻击":"近战挥击";
   string[] facts={live?attack:"专属攻击待接入","未列出",live?(item.data.id=="fists"?"默认装备":"通关后解锁"):"设计档案",live?(Ledger.HasWeapon(item.data.id)?"已解锁":"尚未解锁"):"暂不可装备"};
   for(int i=0;i<facts.Length;i++)FaithfulText(facts[i],CR(1311,402+44*i,270,36),22);
   return;
  }
  if(guardPlate)ApprovedArt(craftRoot,"守卫详情无字原稿",guardPlate,CR(1074,96,581,778),CR(1074,96,581,778));
  else if(page!="skills")FaithfulPaper(area);
  if(page=="skills"&&!CleanSkills){
   // Clear the reference copy only; preserve the right-hand tower, waveform and rules.
   var textFeather=new Vector2(.022f,.065f);
   FaithfulPatch("技能标题净纸",CR(940,197,270,88),CR(946,675,269,28),textFeather);
   FaithfulPatch("技能简介净纸",CR(942,303,499,63),CR(946,677,459,24),textFeather);
   FaithfulPatch("技能属性净纸",CR(980,378,215,139),CR(1101,485,126,26),new Vector2(.035f,.025f));
   FaithfulPatch("技能状态净牌",CR(1306,412,136,53),CR(1304,412,8,53),textFeather);
  }
  var heading=FaithfulText(item.data.name,guardPlate?CR(1125,144,268,78):page=="skills"?CR(949,212,262,68):CR(area.x+14,area.y+8,area.width-28,68),guardPlate?56:42);
  if(guardPlate)heading.fontStyle=FontStyle.Bold;
  if(page=="skills"){
   bool live=ArchiveV20Progression.ValidSkill(item.data.id);
   var inspect=craftRoot.Find("技能说明");
   if(inspect&&!CleanSkills){
    var plate=ApprovedArt(craftRoot,"无字玉牌",ApprovedTexture("Profile",true),CR(950,548,257,68),CR(1040,607,416,96),false,true,22,true);
    FaithfulText("查看设计图",CR(950,548,257,68),28,true,TextAnchor.MiddleCenter);
   }
   FaithfulText(live?SixSkillDescription(Array.IndexOf(catalogSkillIds,item.data.id)):"所属角色："+item.data.owner+"\n"+item.data.kind+" · 已有技能设计图",CR(area.x+16,area.y+98,area.width-32,62),22);
   FaithfulText("解锁状态："+(live?(Ledger.HasSkill(item.data.id)?"已解锁":"未解锁"):"效果待接入"),CR(993,388,295,36),23);
   FaithfulText(live?(Ledger.HasSkill(item.data.id)?"已解锁":"待解锁"):"待接入",CR(1292,407,158,60),25,true,TextAnchor.MiddleCenter);
   FaithfulText("技能分类："+item.data.kind,CR(993,429,295,36),23);
   FaithfulText("配装规则："+(live?"装入主动槽位":"暂不可装入战斗槽"),CR(993,471,540,36),23);
  }else if(page=="bestiary"){
   // The large art and the textual dossier update together with selection.
   // Carry the original studio tone behind the fitted art, not a black slab.
   var studio=SixTexture("ArchiveSixPages/bestiaryStageClean_v1");
   if(studio)ApprovedArt(craftRoot,"守卫原稿展台",studio,CR(792,127,283,535),CR(792,127,283,535));
   else CraftArt(craftRoot,"守卫原稿展台",CR(792,127,283,535),CR(1061,154,13,450));
   var dossier=GuardDossier(item.data.id);
   string guardId=dossier?.id??item.data.id;
   string viewRoot="ArchiveSixPages/cards/guardViews/"+guardId+"_";
   var refs=AtlasAngles.Select(a=>AtlasView(guardId,a)??SixTexture(viewRoot+a)).ToArray();
   bool four=refs.All(t=>t);
   if(four){
    if(!studio)GuardStageLight(craftRoot,CR(793,127,281,535));
    GuardFit(craftRoot,"守卫全身图",refs[0],CR(802,138,263,506));
   }
   else FaithfulImage(item.data,CR(800,134,267,522),false,false);
   CraftArt(craftRoot,"参考图底",CR(795,665,279,162),CR(1061,665,13,162));
   var views=four?new[]{"front","left","right","back"}:new[]{"front","side","back"};
   var viewNames=four?new[]{"正面","左侧","右侧","背面"}:new[]{"正面","侧面","背面"};
   for(int i=0;i<views.Length;i++){
    string path=viewRoot+views[i];
    Rect thumb=four?CR(798+i*69,673,65,123):CR(800+i*75,673,69,123);
    var tex=four?refs[i]:SixTexture(path);
    if(tex){
     string title=item.data.name+" · "+viewNames[i];
     if(studio){
      var buttonArt=ApprovedArt(craftRoot,"守卫"+viewNames[i],studio,thumb,CR(798,672,73,123),true);
      SetupApprovedButton(buttonArt,()=>FaithfulGuardView(title,tex));
     }else FaithfulButton("守卫"+viewNames[i],thumb,CR(1061,154,13,450),()=>FaithfulGuardView(title,tex));
     GuardFit(craftRoot,"守卫视角_"+views[i],tex,CR(thumb.x+4,thumb.y+5,thumb.width-8,thumb.height-10));
     if(!studio)SixFrame(thumb,CR(799,671,72,123));
    }else FaithfulText("未配置",thumb,17,true,TextAnchor.MiddleCenter);
    FaithfulText(viewNames[i],CR(thumb.x,801,thumb.width,25),18,true,TextAnchor.MiddleCenter);
   }
   CraftControl(craftRoot,"守卫行为档案","查阅行为档案",CR(850,827,170,28),()=>FaithfulInspect(page));
   if(guardPlate){
    var skills=GuardAtlasSkills(dossier);
    FaithfulText(dossier?.role??item.data.kind,CR(1187,225,130,41),24,true,TextAnchor.MiddleCenter);
    FaithfulText(dossier?.background??item.data.info??"档案说明未配置",CR(1136,278,467,64),22);
    string observed=item.data.kind=="中立 NPC"?"中立互动与校准":FaithfulObservedGuard(item.data.id)?"已记录":"现场观察后记录";
    string[] values={skills?.FirstOrDefault()?.name??"未配置",dossier?.trait??item.data.info??"未配置",dossier?.counter??"未配置",observed};
    for(int row=0;row<values.Length;row++)FaithfulText(values[row],CR(1313,380+55*row,287,44),22);
    for(int i=0;i<Mathf.Min(2,skills?.Length??0);i++){
     int n=i;
     Rect slot=CR(1194+184*i,653,150,166);
     var hit=FaithfulButton("守卫技能"+i,slot,slot,()=>SkillDetailCard(skills[n].name,"守卫图谱 / "+item.data.name,
      item.data.kind=="中立 NPC"?"互动能力":"守卫能力",skills[n].description,
      SixTexture("ArchiveSixPages/cards/guardAtlas/"+skills[n].id),false));
     ((Image)hit.targetGraphic).color=Color.clear;
     hit.transition=Selectable.Transition.None;
     if(!string.IsNullOrEmpty(skills[i].id)){
      string path="ArchiveSixPages/cards/guardAtlas/"+skills[i].id;
      FaithfulImage(new SixEntry{id=skills[i].id,img=path},CR(slot.x+12,slot.y,126,126),false,false);
     }
     var controls=SixTexture("ArchiveSixPages/bestiaryControlsClean_v2");
     var labelBox=CR(slot.x-1,slot.y+126,152,40);
     if(controls)ApprovedArt(craftRoot,"守卫技能按钮底"+i,controls,labelBox,CR(1198,771,139,43));
     FaithfulText(skills[i].name,labelBox,22,true,TextAnchor.MiddleCenter);
    }
    return;
   }
   FaithfulText(item.data.kind+" · "+six.worlds[faithfulEra].name,CR(area.x+18,area.y+92,area.width-36,46),24);
   FaithfulText(dossier?.background??item.data.info??"请查看该守卫的设计档案。",CR(area.x+18,area.y+155,area.width-36,94),25);
   FaithfulRow("档案类型",item.data.kind,area.x+18,area.y+279,area.width-36);
   FaithfulRow("观察档案",item.data.kind=="中立 NPC"?"中立互动与校准":FaithfulObservedGuard(item.data.id)?"已记录":"现场观察后记录",area.x+18,area.y+365,area.width-36);
   FaithfulText("技能与应对",CR(area.x+18,area.y+473,area.width-36,35),25);
   string skillSummary=dossier?.skills==null?"技能说明未配置":string.Join(" / ",dossier.skills.Select(x=>x.name));
   FaithfulText(skillSummary+"\n"+(dossier?.counter??"应对说明未配置"),CR(area.x+18,area.y+520,area.width-36,118),23);
  }else{
   Rect art=CR(area.x+20,area.y+86,area.width-40,185);
   var bg=Panel(craftRoot,art.x,art.y,art.width,art.height,new Color(.075f,.052f,.03f));bg.raycastTarget=false;
   FaithfulImage(item.data,art,false,false);
   if(page=="armory")SixFrame(art,FaithfulCard("armory",1));
   else SixFrame(art,FaithfulCard("shop",1));
   bool weapon=ArchiveLoadout.Ids.Contains(item.data.id),product=craftItems.Contains(item.data.id);
   FaithfulRow(page=="armory"?"装备类型":"商品类别",item.data.kind??"设计档案",area.x+18,area.y+294,area.width-36);
   FaithfulRow(page=="armory"?"攻击参数":"所属角色",page=="armory"&&weapon?"伤害 "+ArchiveLoadout.Damage(item.data.id)+" / "+ArchiveLoadout.Reach(item.data.id)+"米":item.data.owner??"通用装备",area.x+18,area.y+346,area.width-36);
   FaithfulRow(page=="armory"?"获取状态":"购买条件",page=="armory"?(weapon?(Ledger.HasWeapon(item.data.id)?"已解锁":"通关后解锁"):"专属攻击待接入"):(product?ArchiveV20Progression.Price(item.data.id)+" 金币":"价格待配置"),area.x+18,area.y+398,area.width-36);
   if(page=="armory")FaithfulRow("配装说明",weapon?"大厅安全区配置":"当前仅供设计查阅",area.x+18,area.y+450,area.width-36);
  }
 }
 void FaithfulGuardView(string name,Texture2D texture){
  CraftDetails(name,"");
  foreach(var scroll in craftModal.GetComponentsInChildren<ScrollRect>())scroll.gameObject.SetActive(false);
  var studio=SixTexture("ArchiveSixPages/bestiaryStageClean_v1");
  if(studio)ApprovedArt(craftModal,"守卫放大图展台",studio,CR(461,262,750,406),CR(792,127,283,535));
  else{CraftArt(craftModal,"守卫放大图展台",CR(461,262,750,406),CR(1061,154,13,450));GuardStageLight(craftModal,CR(461,262,750,406));}
  GuardFit(craftModal,"守卫角度大图",texture,CR(471,272,730,386));
 }
 void GuardStageLight(Transform parent,Rect box){
  var glow=Rect("守卫展台暖光",parent,box.x,box.y,box.width,box.height).gameObject.AddComponent<ArchiveEraVignette>();
  glow.texture=Texture2D.whiteTexture;glow.color=new Color(.30f,.19f,.105f,.36f);glow.raycastTarget=false;
 }
 void GuardFit(Transform parent,string id,Texture2D texture,Rect area){
  Rect uv;if(!atlasBounds.TryGetValue(texture.name,out uv)&&!GuardVisibleBounds.TryGetValue(texture.name,out uv))uv=new Rect(0,0,1,1);
  float aspect=texture.width*uv.width/(texture.height*uv.height);
  float w=Mathf.Min(area.width,area.height*aspect),h=w/aspect;
  float top=id=="守卫全身图"?area.yMax-h:area.center.y-h*.5f;
  var raw=Rect(id,parent,area.center.x-w*.5f,top,w,h).gameObject.AddComponent<RawImage>();
  raw.texture=texture;raw.uvRect=uv;raw.raycastTarget=false;
 }
 void FaithfulRow(string label,string value,float x,float y,float width){
  Rect badge=CR(x,y,146,37);
  ApprovedArt(craftRoot,"属性名牌",ApprovedTexture("Profile",true),badge,CR(1116,716,263,66),false,true,12,true);
  FaithfulText(label,badge,20,true,TextAnchor.MiddleCenter);
  FaithfulText(value,CR(x+163,y-3,width-163,45),21);
  var rule=Panel(craftRoot,x,y+46,width,1,new Color(.46f,.32f,.16f,.28f));rule.raycastTarget=false;
 }
 void FaithfulEquipWeapon(){
  var x=FaithfulCurrent();if(x==null||!CraftSafe())return;
  if(!ArchiveLoadout.Ids.Contains(x.data.id)){CraftDetails("暂不可装备","这是武器设计档案，专属攻击方式尚未接入，原配装保持不变。");return;}
  bool ok=Ledger.EquipWeapon(x.data.id);
  if(ok)FaithfulRefresh();
  CraftDetails(ok?"已装备":"尚未解锁",CraftInventorySummary());
 }
 void FaithfulEquipSkill(){
  var x=FaithfulCurrent();if(x==null||!CraftSafe())return;
  if(!ArchiveV20Progression.ValidSkill(x.data.id)){CraftDetails("暂不可配置","专属技能效果尚未接入，原技能槽保持不变。");return;}
  bool ok=Ledger.EquipSkill(sixSlot,x.data.id);
  if(ok)FaithfulRefresh();
  SkillEquipReceipt(x.data,ok);
 }
 void FaithfulPurchase(){
  var x=FaithfulCurrent();if(x==null||!CraftSafe())return;
  if(!craftItems.Contains(x.data.id)){CraftDetails("商品待开放","该设计未配置正式价格和解锁条件，不扣金币、不添加虚假物品。");return;}
  string transaction=Guid.NewGuid().ToString("N");CraftDetails("确认购买",x.data.name+"\n价格 "+ArchiveV20Progression.Price(x.data.id)+" 金币\n余额 "+Ledger.Coins,()=>{var result=Ledger.Purchase(x.data.id,transaction);CraftDetails("购买结果",PurchaseMessage(result));},"确认购买");
 }
 void FaithfulOwner(){
  CraftDetails("所属角色筛选","选择角色后查看该角色的技能。");
  foreach(var scroll in craftModal.GetComponentsInChildren<ScrollRect>())scroll.gameObject.SetActive(false);
  for(int i=-1;i<six.roles.Length;i++){int n=i;CraftControl(craftModal,"角色筛选"+i,i<0?"全部角色":six.roles[i].name,CR(467+(i+1)%4*177,267+(i+1)/4*51,166,44),()=>{sixOwner=n<0?"":six.roles[n].name;faithfulIndex=0;faithfulSelected=0;faithfulDetail=true;FaithfulRefresh();});}
 }
}
}
