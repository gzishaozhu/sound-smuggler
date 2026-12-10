using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace SoundSmuggler {
public sealed class ArchiveCraftWave : MaskableGraphic {
 public AudioSource source; public bool spectrum; public float[] data=new float[256];
 protected override void OnPopulateMesh(VertexHelper vh) {
  vh.Clear();if(!source||!source.isPlaying)return;
  if(spectrum)source.GetSpectrumData(data,0,FFTWindow.BlackmanHarris);else source.GetOutputData(data,0);
  var r=rectTransform.rect;
  for(int i=0;i<128;i++){
   float x=r.xMin+r.width*i/128f;float h=Mathf.Clamp01(Mathf.Abs(data[i])*(spectrum?70:3))*r.height*.9f;
   float y=spectrum?r.yMin:r.center.y-h/2;int k=vh.currentVertCount;
   vh.AddVert(new Vector3(x,y),color,Vector2.zero);vh.AddVert(new Vector3(x+2,y),color,Vector2.zero);
   vh.AddVert(new Vector3(x+2,y+h+1),color,Vector2.zero);vh.AddVert(new Vector3(x,y+h+1),color,Vector2.zero);
   vh.AddTriangle(k,k+1,k+2);vh.AddTriangle(k,k+2,k+3);
  }
 }
 void Update(){SetVerticesDirty();}
}
public sealed partial class ArchiveFrontEnd {
 class CraftPart {public string id;public Rect box;public Action action;public CraftPart(string s,Rect r,Action a){id=s;box=r;action=a;}}
 readonly List<Sprite> craftSprites=new List<Sprite>();
 Transform craftRoot,craftModal;Texture2D craftAtlas;
 readonly Color craftInk=new Color(.13f,.09f,.045f),craftGold=new Color(.87f,.74f,.50f),craftJade=new Color(.25f,.83f,.83f);
 int craftSound,craftEra=8,craftItem;string craftQuery="";bool craftOnlyFound;
 readonly string[] craftItems={"recorder_head","quiet_boots","pulse_coil","medkit"};
 readonly string[] craftNames={"精密拾音头","隔振靴","脉冲线圈","医疗包"};
 readonly int[] craftCosts={200,200,400,30};
 readonly string[] craftSounds={"公寓 · 西侧声纹","公寓 · 中庭声纹","公寓 · 东侧声纹","广播 · 一层声纹","广播 · 二层声纹","博物馆 · 藏品声纹"};
 readonly int[] craftChapters={1,1,1,2,2,3},craftNodes={0,1,2,0,1,0};
 bool CraftFound(int n){return Ledger.HasRecordedEvidence("MOD-LEGACY-"+craftChapters[n].ToString("00")+"-REC-"+craftNodes[n]);}
 Rect CR(float x,float y,float w,float h){return new Rect(x,y,w,h);}
 Image CraftArt(Transform parent,string id,Rect dst,Rect src,bool hit=false){
  var rt=Rect(id,parent,dst.x,dst.y,dst.width,dst.height);
  var im=rt.gameObject.AddComponent<Image>();
  // Six-page designs use a 1672 x 941 layout; one approved PNG is 1671px wide.
  float sx=craftRoot&&craftRoot.name=="六页原稿交互_V3"?craftAtlas.width/1672f:1f;
  float sy=craftRoot&&craftRoot.name=="六页原稿交互_V3"?craftAtlas.height/941f:1f;
  var region=new Rect(src.x*sx,craftAtlas.height-(src.y+src.height)*sy,src.width*sx,src.height*sy);
  region.xMin=Mathf.Clamp(region.xMin,0,craftAtlas.width);region.xMax=Mathf.Clamp(region.xMax,region.xMin,craftAtlas.width);
  region.yMin=Mathf.Clamp(region.yMin,0,craftAtlas.height);region.yMax=Mathf.Clamp(region.yMax,region.yMin,craftAtlas.height);
  var sprite=Sprite.Create(craftAtlas,region,new Vector2(.5f,.5f),100);
  craftSprites.Add(sprite);im.sprite=sprite;im.raycastTarget=hit;return im;
 }
 Text CraftText(Transform parent,string text,float x,float y,float w,float h,int size=18,Color? c=null){
  var t=Label(parent,text,x,y,w,h,size,false,c??craftInk);t.verticalOverflow=VerticalWrapMode.Truncate;return t;
 }
 // Reuse a blank patch of the original paper as an individual resizable skin.
 Image CraftPaper(Transform parent,string id,Rect r){
  if(Page=="bestiary"||Page=="armory"||Page=="skills")return CatalogPaper(parent,id,r);
  var im=CraftArt(parent,id,r,Page=="collection"?CR(1280,180,80,32):Page=="progress"?CR(1480,535,40,15):CR(1220,429,28,43));
  im.type=Image.Type.Simple;return im;
 }
 void CraftField(string text,Rect r,int size=18){
  CraftPaper(craftRoot,"字段底纸",r);CraftText(craftRoot,text,r.x+4,r.y+2,r.width-8,r.height-4,size);
 }
 void CraftControl(Transform parent,string id,string text,Rect r,Action a,bool enabled=true){
  var im=ApprovedArt(parent,id,ApprovedTexture("Profile",true),r,CR(1116,716,263,66),true,false,24,true);
  SetupApprovedButton(im,a,enabled);
  ApprovedText(im.transform,"操作文字",text,CR(12,2,r.width-24,r.height-4),r.height<35?14:18,craftGold,false,TextAnchor.MiddleCenter);
 }
 static List<Rect> CraftSubtract(List<Rect> input,Rect cut){
  var result=new List<Rect>();
  foreach(var r in input){
   float x=Mathf.Max(r.xMin,cut.xMin),y=Mathf.Max(r.yMin,cut.yMin),xx=Mathf.Min(r.xMax,cut.xMax),yy=Mathf.Min(r.yMax,cut.yMax);
   if(x>=xx||y>=yy){result.Add(r);continue;}
   if(y>r.yMin)result.Add(new Rect(r.x,r.y,r.width,y-r.y));
   if(yy<r.yMax)result.Add(new Rect(r.x,yy,r.width,r.yMax-yy));
   if(x>r.xMin)result.Add(new Rect(r.x,y,x-r.x,yy-y));
   if(xx<r.xMax)result.Add(new Rect(xx,y,r.xMax-xx,yy-y));
  }return result;
 }
 void BuildCraftPage(string page){
  foreach(var s in craftSprites)Destroy(s);craftSprites.Clear();craftModal=null;
  craftAtlas=Resources.Load<Texture2D>("ArchiveUI/V27_"+(page=="collection"?"Collection":page=="progress"?"Profile":"Loadout"));
  craftRoot=Rect("分层原稿 UI",root,0,0,1672,941);craftRoot.localScale=new Vector3(1600f/1672f,900f/941f,1);
  var parts=new List<CraftPart>();
  Action<string,Rect,Action> add=(s,r,a)=>parts.Add(new CraftPart(s,r,a));
  if(page=="collection"){
   add("收藏导航",CR(10,158,191,128),()=>{craftOnlyFound=!craftOnlyFound;Show("collection");});
   add("档案导航",CR(12,298,185,104),()=>Show("progress"));
   add("时代导航",CR(14,423,183,102),()=>Show("worlds"));
   add("返回大厅",CR(14,545,184,100),()=>Show(PageReturn));
   add("装备导航",CR(15,662,190,99),()=>Show("shop"));
   for(int i=0;i<6;i++){int n=i;add("声纹卡"+i,CR(263+(i%3)*246,184+(i/3)*299,231,274),()=>{craftSound=n;collectionPlayer.Stop();Show("collection");});}
   add("播放暂停",CR(948,780,131,99),CraftPlay);
   add("声纹比较",CR(1090,797,171,68),()=>CraftDetails("声纹比较",CraftComparison()));
   add("线索详情",CR(1271,797,145,69),()=>CraftDetails("线索档案",CraftClues()));
   add("碎片详情",CR(1428,796,184,74),()=>CraftDetails("已归档与缺失",CraftFragments()));
   for(int i=0;i<4;i++){int n=i;add("线索节点"+i,CR(1088+i*127,560,63,57),()=>CraftDetails("线索 "+(n+1),CraftClues()));}
   for(int i=0;i<5;i++){int n=i;add("碎片槽"+i,CR(1074+i*71,666,66,70),()=>CraftDetails("碎片槽 "+(n+1),CraftFragments()));}
  }else if(page=="progress"){
   for(int i=0;i<3;i++){int n=i;add("时代档案"+i,CR(119,126+i*145,233,130),()=>{craftEra=new[]{0,7,8}[n];Show("progress");});}
   string[] skills={"侦听","解析","生存","技艺"};for(int i=0;i<4;i++){int n=i;add("能力详情"+i,CR(409+i*264,374,252,104),()=>CraftDetails(skills[n],CraftSkills(n)));}
   for(int i=0;i<9;i++){int n=i;add("章节档案"+i,CR(420+i%3*158,533+i/3*76,140,66),()=>CraftChapter(n+1));}
   for(int i=0;i<3;i++){int n=i;add("歌曲档案"+i,CR(901,533+i*78,328,68),()=>CraftDetails("时代曲目 "+(n+1),CraftSong(n)));}
   string[] ids={"奖励详情","技能说明","时代通行","远征记录","徽章详情","查看收藏"};
   for(int i=0;i<6;i++){int n=i;add(ids[i],CR(178+i*215,798,207,65),()=>{
    if(n==5){Show("collection");return;}
    CraftDetails(ids[n],n==0?CraftRecords():n==1?CraftSkills(-1):n==2?CraftPassage():n==3?CraftRecords():"星级来自真实章节存档。\n当前存档尚未记录无伤、潜行等独立徽章，因此不显示虚构徽章。");
   });}
  }else{
   add("装备页面",CR(30,88,226,88),()=>CraftDetails("工作台",CraftItemInfo()));
   add("声音收藏",CR(30,189,226,84),()=>Show("collection"));add("玩家档案",CR(30,279,226,84),()=>Show("progress"));
   Rect[] slots={CR(480,131,140,126),CR(949,151,144,143),CR(465,336,135,149),CR(950,326,142,141),CR(947,499,146,151)};
   int[] slotIds={0,1,2,0,3};
   for(int i=0;i<slots.Length;i++){int item=slotIds[i];add("装备槽"+i,slots[i],()=>{craftItem=item;Show("shop");});}
   string[] actions={"装备","升级","比较","保存预设","锁定","拆解"};
   for(int i=0;i<6;i++){int n=i;add(actions[i],CR(1214+i%2*212,500+i/2*56,201,47),()=>CraftEquipmentAction(n));}
   add("真实物品列表",CR(38,750,1052,151),()=>CraftDetails("背包与配置",CraftInventorySummary()));
   for(int i=0;i<4;i++){int n=i;add("装备分类"+i,CR(1180+i*123,744,103,150),()=>{craftItem=n;Show("shop");});}
  }
  // Decorations and furniture are split around every live component. No full-page
  // RawImage and no transparent hotspot sheet: each button owns its visible skin.
  var remaining=new List<Rect>{CR(0,0,1672,941)};
  foreach(var part in parts)remaining=CraftSubtract(remaining,part.box);
  foreach(var r in remaining)CraftArt(craftRoot,"独立装饰层",r,r);
  foreach(var part in parts){
   var im=CraftArt(craftRoot,part.id,part.box,part.box,true);var button=im.gameObject.AddComponent<Button>();button.targetGraphic=im;
   var c=button.colors;c.highlightedColor=new Color(1.18f,1.12f,.96f);c.pressedColor=new Color(.68f,.64f,.56f);c.selectedColor=new Color(1.15f,1.08f,.91f);button.colors=c;
   button.onClick.AddListener(()=>part.action());
  }
  CraftControl(craftRoot,"公共页返回","返回 · Esc",CR(20,908,140,27),()=>Show(PageReturn));
  if(page=="collection")CraftCollectionData();else if(page=="progress")CraftProfileData();else CraftEquipmentData();
 }
 void CraftCollectionData(){
  // Search is an editable InputField, not a painted search label.
  var bg=Panel(craftRoot,1185,118,242,30,new Color(.055f,.06f,.055f));bg.gameObject.name="收藏搜索";
  var input=bg.gameObject.AddComponent<InputField>();input.textComponent=CraftText(bg.transform,"",5,0,232,30,16,craftGold);
  input.placeholder=CraftText(bg.transform,"搜索声纹 / 公寓 / 广播",5,0,232,30,15,new Color(.7f,.66f,.55f));input.SetTextWithoutNotify(craftQuery);
  var empty=CraftText(craftRoot,"",270,155,700,26,17,craftGold);
  Action filter=()=>{
   int matches=0;for(int i=0;i<6;i++){var t=craftRoot.Find("声纹卡"+i);if(t){bool match=(!craftOnlyFound||CraftFound(i))&&(craftQuery.Length==0||craftSounds[i].Contains(craftQuery));if(match)matches++;var g=t.GetComponent<CanvasGroup>()??t.gameObject.AddComponent<CanvasGroup>();g.alpha=match?1:.25f;g.interactable=match;g.blocksRaycasts=match;}}empty.text=matches==0?"没有符合筛选条件的已归档声纹，可清空搜索或切换全部。":"";
  };
  input.onValueChanged.AddListener(v=>{craftQuery=v;filter();});filter();
  for(int i=0;i<6;i++){
   var card=craftRoot.Find("声纹卡"+i);if(!card)continue;
   CraftPaper(card,"卡片标题",CR(18,8,166,30));CraftText(card,craftSounds[i],21,11,162,26,15);
   CraftPaper(card,"归档状态",CR(14,230,200,30));CraftText(card,CraftFound(i)?"已撤离归档 · 可播放":"未归档 · 可查看来源",20,232,190,25,15);
  }
  CraftField(craftSounds[craftSound],CR(1072,183,413,43),25);
  for(int i=0;i<2;i++){
   var wave=Rect("实时声道"+i,craftRoot,1083,261+i*100,459,62).gameObject.AddComponent<ArchiveCraftWave>();
   var cover=Panel(craftRoot,1083,261+i*100,459,62,new Color(.055f,.08f,.075f));cover.raycastTarget=false;cover.transform.SetSiblingIndex(wave.transform.GetSiblingIndex());
   wave.source=collectionPlayer;wave.color=craftJade;wave.raycastTarget=false;
  }
  CraftField("采样 "+(CraftFound(craftSound)?"已取得":"未取得")+" · 测试声纹",CR(1072,431,480,66),20);
  int count=0;for(int i=0;i<6;i++)if(CraftFound(i))count++;
  CraftField(count+"/6",CR(1469,683,52,42),19);
  CraftControl(craftRoot,"授权曲目试听","特别试听 · 播放 / 停止",CR(263,815,270,46),PlayLicensedPreview);
  CraftControl(craftRoot,"授权曲目说明","曲目与授权",CR(543,815,170,46),()=>CraftDetails("特别试听 · 非通关奖励",ArchiveLicensedMusic.Credit));
  CraftControl(craftRoot,"歌曲碎片树","时代歌曲与来源",CR(263,869,270,40),CraftSongTree);
  CraftControl(craftRoot,"分轨播放器","三轨合奏 · 测试曲",CR(543,869,270,40),CraftStemPreview);
 }
 void PlayLicensedPreview(){
  var clip=Resources.Load<AudioClip>(ArchiveLicensedMusic.Resource);
  if(!clip){CraftDetails("曲目尚未安装","未找到授权音频文件；不影响关卡和存档。");return;}
  if(collectionPlayer.clip==clip&&collectionPlayer.isPlaying){collectionPlayer.Stop();return;}
  collectionPlayer.Stop();collectionPlayer.clip=clip;collectionPlayer.loop=false;collectionPlayer.Play();
 }
 void CraftPlay(){
  if(!CraftFound(craftSound)){CraftDetails("尚未取得",CraftClues());return;}
  if(collectionPlayer.isPlaying){collectionPlayer.Pause();return;}
  PlayCollection(craftChapters[craftSound],craftNodes[craftSound]);
 }
 string CraftClues(){return craftSounds[craftSound]+"\n\n来源："+ModernChapters[craftChapters[craftSound]-1]+"\n对应终端 "+(craftNodes[craftSound]+1)+"\n"+(CraftFound(craftSound)?AcousticRecipe.For(craftChapters[craftSound],craftNodes[craftSound]).Description:"尚未采样，声纹参数未知。")+"\n\n地图中的现场调查机制仍在改造；这里仅展示已经存在的采样来源，不伪造已完成的调查记录。";}
 string CraftFragments(){var s=new StringBuilder();for(int i=0;i<6;i++)s.AppendLine(craftSounds[i]+"："+(CraftFound(i)?"已采样":"未取得"));s.AppendLine("\n正式歌曲按每三章三个主片段归档，测试声纹不冒充完整歌曲。");return s.ToString();}
 string CraftComparison(){var s=new StringBuilder("已采样声纹比较\n\n");for(int i=0;i<6;i++)if(CraftFound(i))s.AppendLine(craftSounds[i]+"\n"+AcousticRecipe.For(craftChapters[i],craftNodes[i]).Description+"\n");return s.ToString();}
 void CraftProfileData(){
  CraftAllEras();
  CraftField(profile.Length>0?profile:"访客档案",CR(663,174,279,34),24);
  CraftField("章节星级  "+CraftTotalStars(),CR(663,309,157,36),15);
  CraftField("回声寻迹者",CR(663,232,196,26));CraftField(V20WorldNames[craftEra],CR(663,281,159,27));
  var lv=Panel(craftRoot,1000,184,79,65,new Color(.075f,.055f,.034f));lv.raycastTarget=false;CraftText(craftRoot,Ledger.Level.ToString(),1003,175,86,78,58,craftGold);
  var xp=Panel(craftRoot,1109,228,293,23,new Color(.028f,.045f,.041f));xp.raycastTarget=false;
  var fill=Panel(craftRoot,1109,228,293*(Ledger.Level>=10?1:Mathf.Clamp01((float)Ledger.LevelXP/Ledger.NextLevelXP)),23,craftJade);fill.raycastTarget=false;
  var txt=Panel(craftRoot,1300,269,135,27,new Color(.075f,.055f,.034f));txt.raycastTarget=false;CraftText(craftRoot,Ledger.Level>=10?"等级已满":Ledger.LevelXP+" / "+Ledger.NextLevelXP,1302,270,140,25,17,craftGold);
  for(int i=0;i<9;i++){var r=Ledger.DisplayStars(V20WorldIds[craftEra]+"-"+(i+1).ToString("00"));CraftField((i+1).ToString("00")+" · "+(r>0?new string('★',r):"未完成"),CR(439+i%3*158,573+i/3*76,113,23),14);}
  CraftField(CraftRecords(),CR(1282,548,280,185),16);
  for(int i=0;i<4;i++)CraftField("查看能力规则",CR(538+i*261,435,110,23),14);
  for(int i=0;i<3;i++){
   var bg=Panel(craftRoot,1015,566+i*78,154,29,new Color(.075f,.10f,.10f));bg.raycastTarget=false;
   CraftText(craftRoot,Ledger.SongFragments(V20WorldIds[craftEra],i)+" / 3 主片段",1019,569+i*78,148,25,15,craftGold);
  }
 }
 int CraftTotalStars(){int n=0;for(int i=1;i<=9;i++)n+=Ledger.DisplayStars(V20WorldIds[craftEra]+"-"+i.ToString("00"));return n;}
 string CraftRecords(){var s=new StringBuilder("等级 "+Ledger.Level+" · "+Ledger.XP+" XP\n金币 "+Ledger.Coins+"\n\n");foreach(var r in Ledger.Records){var formal=ArchiveContentCatalog.AdaptLegacyRecord(r.id);s.AppendLine((formal??r.id)+(formal==null?"":" · 原型")+"  "+r.clears+" 次  "+r.bestStars+" 星");}if(Ledger.Records.Length==0)s.AppendLine("暂无通关记录");s.AppendLine("\n奖励历史");foreach(var receipt in Ledger.RewardHistory)s.AppendLine((receipt.reward.firstClear?"首次":"重复")+" · XP +"+receipt.reward.xp+" · 金币 +"+receipt.reward.coins);return s.ToString();}
 string CraftSong(int i){return V20WorldNames[craftEra]+" · 第 "+(i+1)+" 首\n已归档主片段 "+Ledger.SongFragments(V20WorldIds[craftEra],i)+"/3\n来源：第 "+(i*3+1)+" 至 "+(i*3+3)+" 章\n\n正式分轨歌曲尚未制作，不能用测试音冒充歌曲。";}
 string CraftPassage(){var s=new StringBuilder();for(int i=0;i<9;i++)s.AppendLine(V20WorldNames[i]+"："+(Ledger.WorldComplete(V20WorldIds[i])?"歌曲完整":"歌曲未齐")+"   "+Ledger.SongFragments(V20WorldIds[i],0)+"/3  "+Ledger.SongFragments(V20WorldIds[i],1)+"/3  "+Ledger.SongFragments(V20WorldIds[i],2)+"/3");return s.ToString();}
 string CraftSkills(int n){string[] descriptions={
  "侦听：现场 Q 采样，收藏页播放已采样声纹。拾音头缩短校准时间。",
  "解析：根据声纹配置频段、节奏、强度。配置错误显示具体不符项。",
   "生存：广播标杆以 F / R 释放两槽技能。隐身 5 秒 / 冷却 20 秒；静步 6 秒 / 冷却 16 秒。攻击或采样会解除隐身。",
   "技艺：脉冲、诱饵、回声分身需现场采样；共振格挡可抵消一次攻击。选择技能后由两槽释放；旧原型操作以关卡提示为准。"};
  return n>=0?descriptions[n]:string.Join("\n\n",descriptions)+"\n\n这些是当前实装规则；技能树解锁尚未接入，不提供假解锁按钮。";
 }
 void CraftChapter(int n){CraftSource(V20WorldIds[craftEra]+"-"+n.ToString("00"));}
 string CraftItemInfo(){
  string id=craftItems[craftItem];bool owned=Ledger.HasEquipment(id);
  string[] effects={"校准时间：基础 1.8 秒 → 装备 1.5 秒 → 升级 1.2 秒","脚步噪声：基础 100% → 装备 65% → 升级 50%","干扰冷却：基础 10 秒 → 装备 8 秒 → 升级 6 秒","恢复生命 30；最多持有 3 个，可在关卡背包使用"};
  return craftNames[craftItem]+"\n"+effects[craftItem]+"\n"+(craftItem==3?"数量 "+Ledger.Medkits+"/3":owned?(Ledger.IsEquipped(id)?"已装备":"未装备")+(Ledger.IsUpgraded(id)?" · 已升级":" · 基础")+(Ledger.IsLocked(id)?" · 已锁定":""):"未拥有")+"\n金币 "+Ledger.Coins+" · 购买 "+craftCosts[craftItem]+"\n升级 100 金币；仅限安全区操作。";
 }
 void CraftEquipmentData(){
  CraftRealItems();
  CraftField("当前配置",CR(1222,173,180,28),18);CraftField(craftNames[craftItem],CR(1441,173,185,28),18);
  CraftPaper(craftRoot,"实时对比底纸",CR(1213,313,425,166));
  float[] current={Ledger.IsEquipped("recorder_head")?(Ledger.IsUpgraded("recorder_head")?1.2f:1.5f):1.8f,Ledger.IsEquipped("quiet_boots")?(Ledger.IsUpgraded("quiet_boots")?50:65):100,Ledger.IsEquipped("pulse_coil")?(Ledger.IsUpgraded("pulse_coil")?6:8):10};
  float[] next=(float[])current.Clone();if(craftItem<3)next[craftItem]=craftItem==0?1.5f:craftItem==1?65:8;
  string[] labels={"校准 / 秒","噪声 / %","冷却 / 秒"};float[] maxima={1.8f,100,10};
  for(int i=0;i<3;i++)for(int col=0;col<2;col++){
   float x=1217+col*222,y=316+i*30,v=col==0?current[i]:next[i];CraftText(craftRoot,labels[i],x,y,86,26,14);
   var bar=Panel(craftRoot,x+89,y+7,61,9,new Color(.34f,.28f,.20f));bar.raycastTarget=false;
   var value=Panel(craftRoot,x+89,y+7,61*Mathf.Clamp01(v/maxima[i]),9,col==0?new Color(.54f,.46f,.33f):craftJade);value.raycastTarget=false;
   CraftText(craftRoot,v.ToString("0.#"),x+155,y,38,24,14);
  }
  CraftText(craftRoot,(Ledger.HasEquipment(craftItems[craftItem])?(Ledger.IsEquipped(craftItems[craftItem])?"已装备":"未装备"):"未拥有")+" · 金币 "+Ledger.Coins+"\n升级 100 金币 · "+(Ledger.IsLocked(craftItems[craftItem])?"已锁定":"未锁定"),1225,419,402,53,17);
  CraftControl(craftRoot,"购买选中装备","购买 · "+craftCosts[craftItem]+" 金币",CR(1218,667,198,31),()=>{
   if(!CraftSafe())return;
   string item=craftItems[craftItem],name=craftNames[craftItem],transaction=Guid.NewGuid().ToString("N");
   CraftDetails("确认购买",name+"\n价格："+ArchiveV20Progression.Price(item)+" 金币\n余额："+Ledger.Coins+"\n购买后自动保存；存档失败不会扣款。",()=>{
    var result=Ledger.Purchase(item,transaction);Show("shop");CraftDetails("购买结果",PurchaseMessage(result));
   },"确认购买");
  });
  CraftControl(craftRoot,"载入预设","载入保存的预设",CR(1431,667,197,31),()=>{
   if(CraftSafe()){string error=Ledger.PresetError;bool ok=Ledger.LoadPreset();Show("shop");CraftDetails(ok?"预设已应用":"预设未应用",ok?CraftInventorySummary():error.Length>0?error:"保存失败，原配置保留");}
  },Ledger.HasPreset);
 }
 bool CraftSafe(){if(FindObjectOfType<ChapterExpedition>()){CraftDetails("请返回安全区","关卡中不能换装、升级或拆解，避免绕过技能冷却。");return false;}return true;}
 void CraftEquipmentAction(int n){
  if(n==2){CraftDetails("装备比较",CraftItemInfo());return;}if(!CraftSafe())return;
  string id=craftItems[craftItem];
  if(n==5){CraftDetails("确认拆解","拆解 "+craftNames[craftItem]+" 将移除该物品及升级，返还 "+(id=="pulse_coil"?200:100)+" 金币。\n锁定物品无法拆解。",()=>{
   bool ok=Ledger.Dismantle(id);Show("shop");CraftDetails(ok?"已拆解":"无法拆解",CraftItemInfo());});return;}
  bool done=n==0?Ledger.ToggleEquip(id):n==1?Ledger.Upgrade(id):n==3?Ledger.SavePreset():Ledger.ToggleLock(id);
  Show("shop");CraftDetails(done?"操作已保存":"操作未执行",CraftItemInfo()+(done?"":"\n请检查是否拥有物品、金币是否足够；医疗包不可装备或升级。"));
 }
 void CraftDetails(string title,string body,Action confirm=null,string confirmLabel="确认拆解"){
  if(craftModal)Destroy(craftModal.gameObject);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.66f));shade.gameObject.name="详情遮罩";craftModal=shade.transform;
  ChoicePaper(craftModal,"详情纸卷",CR(426,164,820,610));
  CraftText(craftModal,title,467,195,714,53,29);
  var viewport=Rect("详情滚动区",craftModal,467,264,726,400);viewport.gameObject.AddComponent<RectMask2D>();
  var content=Rect("正文",viewport,0,0,710,Mathf.Max(400,body.Split('\n').Length*31));
  CraftText(content,body,0,0,704,content.sizeDelta.y,21);
  var scroll=viewport.gameObject.AddComponent<ScrollRect>();scroll.viewport=viewport;scroll.content=content;scroll.horizontal=false;scroll.scrollSensitivity=32;
  var hit=viewport.gameObject.AddComponent<Image>();hit.color=Color.clear;
  CraftControl(craftModal,"关闭详情","关闭 · Esc",CR(988,700,201,44),()=>{Destroy(craftModal.gameObject);craftModal=null;});
  if(confirm!=null)CraftControl(craftModal,"确认操作",confirmLabel,CR(467,700,200,44),confirm);
 }
 void CraftKeyboard(){
  if(Page!="collection"&&Page!="shop"&&Page!="progress"&&Page!="bestiary"&&Page!="armory"&&Page!="skills")return;
  if(Input.GetKeyDown(KeyCode.Escape)){if(craftModal){if(craftModal.name=="时代档案遮罩")CloseEraDossier();else{Destroy(craftModal.gameObject);craftModal=null;}}else Show(PageReturn);}
 }
}
}
