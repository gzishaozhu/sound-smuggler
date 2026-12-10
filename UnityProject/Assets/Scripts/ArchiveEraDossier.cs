using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler {
// Soft-edged vignette samples the existing era illustrations without bringing
// the book's labels, rectangular paper edges, or page rules into the popup.
public sealed class ArchiveEraVignette : RawImage {
 protected override void OnPopulateMesh(VertexHelper mesh) {
  mesh.Clear();
  var r=GetPixelAdjustedRect();
  float[] x={0,.08f,.92f,1}, y={0,.22f,.85f,1};
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
   var c=color;if(i==0||i==3||j==0||j==3)c.a=0;
   mesh.AddVert(new Vector3(r.x+x[i]*r.width,r.y+y[j]*r.height),c,
    new Vector2(uvRect.x+x[i]*uvRect.width,uvRect.y+y[j]*uvRect.height));
  }
  for(int j=0;j<3;j++)for(int i=0;i<3;i++){
   int k=j*4+i;mesh.AddTriangle(k,k+4,k+5);mesh.AddTriangle(k+5,k+1,k);
  }
 }
}
public sealed partial class ArchiveFrontEnd {
 int dossierEra=-1,dossierChapter=1;
 readonly List<Sprite> eraSprites=new List<Sprite>();
 static readonly Color32[] dossierSealColors={
  new Color32(100,104,77,255),new Color32(154,64,41,255),new Color32(139,72,49,255),
  new Color32(148,90,49,255),new Color32(89,112,96,255),new Color32(103,116,133,255),
  new Color32(104,92,122,255),new Color32(113,94,73,255),new Color32(74,112,123,255)
 };
 static readonly Rect[] dossierIllustrations={
  new Rect(884,248,182,52),new Rect(1110,248,178,53),new Rect(1306,245,205,55),
  new Rect(882,365,192,60),new Rect(1106,362,185,63),new Rect(1313,360,207,64),
  new Rect(879,483,202,64),new Rect(1108,483,188,66),new Rect(1307,480,218,74)
 };
 internal int ReviewDossierEra=>craftModal&&craftModal.name=="时代档案遮罩"?dossierEra:-1;
 internal int ReviewDossierChapter=>dossierChapter;
 internal int ReviewDossierFragments=>Enumerable.Range(1,9).Count(n=>FaithfulHasMainFragment(six.worlds[dossierEra].id,n));
 internal int ReviewDossierSongs=>Enumerable.Range(0,3).Count(s=>Enumerable.Range(s*3+1,3).All(n=>FaithfulHasMainFragment(six.worlds[dossierEra].id,n)));

 void ClearEraSprites(){foreach(var s in eraSprites)if(s)Destroy(s);eraSprites.Clear();}
 void CloseEraDossier(){if(craftModal)Destroy(craftModal.gameObject);craftModal=null;dossierEra=-1;ClearEraSprites();}
 Text EraText(string id,string value,Rect box,int size=23,bool gold=false,bool title=false){
  var t=ApprovedText(craftModal,id,value,box,size,gold?craftGold:craftInk,title,TextAnchor.MiddleCenter);
  t.gameObject.name=id;t.alignment=TextAnchor.MiddleCenter;
  t.resizeTextForBestFit=true;t.resizeTextMinSize=Mathf.Max(14,size-5);t.resizeTextMaxSize=size;
  return t;
 }
 Image EraArt(Texture2D skin,string id,Rect dst,Rect src,bool hit=false){
  // Crop the approved ornamental skin only; no screenshot background is rendered.
  var art=ApprovedArt(craftModal,id,skin,dst,src,hit);
  if(art.sprite){approvedSprites.Remove(art.sprite);eraSprites.Add(art.sprite);}return art;
 }
 ArchiveEraVignette EraVignette(string id,Texture2D atlas,Rect dst,Rect src){
  var pic=Rect(id,craftModal,dst.x,dst.y,dst.width,dst.height).gameObject.AddComponent<ArchiveEraVignette>();
  pic.texture=atlas;pic.uvRect=new Rect(src.x/1672f,1-src.yMax/941f,src.width/1672f,src.height/941f);
  pic.raycastTarget=false;return pic;
 }
 void EraHeaderArt(Texture2D skin,Texture2D atlas,int era){
  if(!atlas||era==1)return; // Keep the approved Qin engravings intact.
  var art=dossierIllustrations[era];
  var left=CR(367,204,302,78);var right=CR(996,216,286,66);
  // Feather a clean paper sample over the previous era's art, then add the
  // matching book vignette. Both layers leave the surrounding paper intact.
  foreach(var b in new[]{left,right})EraVignette("时代插画净底",skin,b,CR(381,294,19,26));
  EraVignette("时代主插画_"+EraIds[era],atlas,left,art);
  EraVignette("时代辅插画_"+EraIds[era],atlas,right,CR(art.x+art.width*.28f,art.y,art.width*.72f,art.height));
 }
 void EraChapterArt(Texture2D atlas,int era,int chapter,Rect box){
  if(!atlas||era==1)return;
  var circle=Panel(craftModal,box.x+15,box.y+19,98,90,Color.white);
  circle.gameObject.name="时代章面_"+EraIds[era]+"_"+chapter;
  ((ArchiveRoundedImage)circle).radius=1000;circle.raycastTarget=false;
  circle.gameObject.AddComponent<Mask>().showMaskGraphic=false;
  // Each chapter uses a framing variant of its era's approved illustration,
  // not an invented screenshot of a level that may not exist yet.
  var source=dossierIllustrations[era];
  float w=Mathf.Min(source.width,source.height*1.3f);
  var crop=CR(source.x+(source.width-w)*((chapter-1)/8f),source.y,w,source.height);
  var pic=Rect("时代章面插画",circle.transform,0,0,98,90).gameObject.AddComponent<RawImage>();
  pic.texture=atlas;pic.uvRect=new Rect(crop.x/1672f,1-crop.yMax/941f,crop.width/1672f,crop.height/941f);
  pic.raycastTarget=false;
 }
 Button EraButton(Texture2D skin,string id,Rect box,Rect src,Action action){
  var art=EraArt(skin,id,box,src,true);var b=art.gameObject.AddComponent<Button>();b.targetGraphic=art;
  b.navigation=new Navigation{mode=Navigation.Mode.None};
  var colors=b.colors;colors.normalColor=colors.selectedColor=Color.white;
  colors.highlightedColor=new Color(1.08f,1.06f,1.02f);colors.pressedColor=new Color(.82f,.85f,.80f);b.colors=colors;
  b.onClick.AddListener(()=>{SettingsSound();action();});return b;
 }
 void EraFragmentButton(Texture2D skin,int number,Rect box,bool owned,Action action){
  // Crop circular artwork through a true stencil mask, never copy a rectangle
  // of a differently shaded paper into another song row.
  var hit=Rect("时代片段"+number,craftModal,box.x,box.y,box.width,box.height).gameObject.AddComponent<Image>();
  hit.color=Color.clear;
  var round=Panel(hit.transform,11,1,58,58,Color.white);((ArchiveRoundedImage)round).radius=1000;
  round.raycastTarget=false;var mask=round.gameObject.AddComponent<Mask>();mask.showMaskGraphic=false;
  var art=ApprovedArt(round.transform,"片段圆章",skin,CR(0,0,58,58),CR(1019,owned?380:449,58,58));
  if(art.sprite){approvedSprites.Remove(art.sprite);eraSprites.Add(art.sprite);}
  var plaque=Rect("片段铜牌",hit.transform,1,43,79,23).gameObject.AddComponent<ArchiveCarvedButtonImage>();
  plaque.raycastTarget=false;plaque.color=Color.white;
  var plaqueMask=plaque.gameObject.AddComponent<Mask>();plaqueMask.showMaskGraphic=false;
  var tag=ApprovedArt(plaque.transform,"片段铜牌纹理",skin,CR(0,0,79,23),CR(1010,owned?419:488,79,23));
  if(tag.sprite){approvedSprites.Remove(tag.sprite);eraSprites.Add(tag.sprite);}
  var button=hit.gameObject.AddComponent<Button>();button.targetGraphic=art;
  button.navigation=new Navigation{mode=Navigation.Mode.None};
  var colors=button.colors;colors.selectedColor=Color.white;button.colors=colors;
  button.onClick.AddListener(()=>{SettingsSound();action();});
 }
 void OpenEraCollection(int era,int chapter){
  CloseEraDossier();Show("collection");faithfulEra=era;
  sixSong=(chapter-1)/3;faithfulFragment=chapter;faithfulDetail=true;FaithfulRefresh();
 }
 void OpenEraDossier(int era,int chapter=1){
  if(era<0||era>=six.worlds.Length)return;
  var skin=SixTexture("ArchiveSixPages/eraDossierClean_v1");
  if(!skin){CraftDetails("时代档案暂不可用","缺少时代档案界面资源，请使用完整新版游戏包。");return;}
  if(craftModal){craftModal.gameObject.SetActive(false);Destroy(craftModal.gameObject);}
  ClearEraSprites();
  dossierEra=era;sixEra=era;dossierChapter=Mathf.Clamp(chapter,1,9);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.66f));
  shade.gameObject.name="时代档案遮罩";shade.raycastTarget=true;craftModal=shade.transform;
  var world=six.worlds[era];string worldId=world.id;
  var chapterBoxes=new List<Rect>();
  for(int i=0;i<9;i++)chapterBoxes.Add(CR(396+i%3*145,382+i/3*128,129,122));
  Rect close=CR(1261,188,59,56),collection=CR(562,765,276,54),okay=CR(866,765,230,54);
  var remaining=new List<Rect>{CR(333,166,1001,668)};
  foreach(var cut in chapterBoxes.Concat(new[]{close,collection,okay}))remaining=CraftSubtract(remaining,cut);
  foreach(var region in remaining)EraArt(skin,"时代纸面装饰",region,region);
  var eraAtlas=SixTexture("ArchiveSixPages/progress");
  EraHeaderArt(skin,eraAtlas,era);
  EraButton(skin,"时代档案关闭",close,close,CloseEraDossier);
  EraText("时代关闭文字","×",CR(1269,187,42,49),38,true);
  EraButton(skin,"时代档案收藏",collection,collection,()=>OpenEraCollection(era,dossierChapter));
  EraButton(skin,"时代档案知道了",okay,okay,CloseEraDossier);
  EraText("时代收藏文字","查看声音收藏",CR(585,774,228,35),25,true);
  EraText("时代确认文字","知道了",CR(892,774,178,35),25,true);
  // All counters are read-only views of this profile. Opening a dossier never grants rewards.
  var catalog=ArchiveContentCatalog.Load();
  Func<int,ArchiveContentCatalog.Chapter> info=n=>catalog.chapters.FirstOrDefault(c=>c.worldId==worldId&&c.number==n);
  Func<int,int> stars=n=>Ledger.DisplayStars(info(n)?.id??worldId+"-"+n.ToString("00"));
  int clears=Enumerable.Range(1,9).Count(n=>stars(n)>0),fragments=ReviewDossierFragments,songs=ReviewDossierSongs;
  if(era!=1){
   var stamp=Panel(craftModal,676,203,46,44,dossierSealColors[era]);
   ((ArchiveRoundedImage)stamp).radius=8;stamp.raycastTarget=false;
  }
  EraText("时代印章",world.name,CR(675,200,50,49),world.name.Length>1?19:30,true,true);
  EraText("时代档案标题",world.name+" · 时代档案",CR(742,196,303,49),34,false,true);
  EraText("时代档案副标题",EraThemes[era],CR(738,246,292,29),20);
  EraText("时代章节统计","章节完成  "+clears+"/9",CR(438,284,230,37),23);
  // Synthesis is not yet a persistent system; do not fabricate '已合成'.
  EraText("时代歌曲统计","歌曲集齐  "+songs+"/3",CR(729,284,232,37),23);
  EraText("时代片段统计","片段归档  "+fragments+"/9",CR(1010,284,235,37),23);
  EraText("时代章节栏标题","章节记录",CR(521,334,170,40),28,false,true);
  EraText("时代歌曲栏标题","歌曲收集",CR(1009,334,170,40),28,false,true);
  bool eraMusicOpen=era==0||Ledger.WorldComplete(six.worlds[era-1].id);
  for(int i=0;i<9;i++){
   int n=i+1;Rect box=chapterBoxes[i];int rank=stars(n);
   EraButton(skin,"时代章节"+n,box,box,()=>OpenEraDossier(era,n));
   EraChapterArt(eraAtlas,era,n,box);
   // Every chapter has matching bronze top/bottom plaques, even when unplayed.
   EraArt(skin,"章节编号牌"+n,CR(box.x+42,box.y+1,43,29),CR(438,383,43,29));
   EraArt(skin,"章节状态牌"+n,CR(box.x+30,box.y+88,84,30),CR(426,470,84,30));
   bool selected=n==dossierChapter;
   if(selected){
    var gold=Panel(craftModal,box.x+48,box.y+6,31,17,new Color32(239,187,99,255));
    gold.gameObject.name="时代章节选中金牌";
    ((ArchiveRoundedImage)gold).radius=5;gold.raycastTarget=false;
   }
   string state=rank>0?(rank==3?"S":rank==2?"A":"B"):
    !eraMusicOpen?"未解锁":info(n)?.status=="planned"?"制作中":n==1||stars(n-1)>0?"待挑战":"未解锁";
   EraText("时代章节编号"+n,n.ToString("00"),CR(box.x+41,box.y+2,45,25),18,!selected,selected);
   EraText("时代章节状态"+n,state,CR(box.x+28,box.y+87,89,31),rank>0?25:17,true);
  }
  for(int s=0;s<3;s++){
   int count=Enumerable.Range(s*3+1,3).Count(n=>FaithfulHasMainFragment(worldId,n));
   EraText("时代歌曲名称"+s,"曲目"+new[]{"一","二","三"}[s],CR(890,392+s*69,99,41),24);
   for(int j=0;j<3;j++){
    int n=s*3+j+1;bool owned=FaithfulHasMainFragment(worldId,n);
    Rect dst=CR(1008+j*92,377+s*69,81,67);
    EraFragmentButton(skin,n,dst,owned,()=>OpenEraCollection(era,n));
    EraText("时代片段编号"+n,n.ToString(),CR(dst.x+13,dst.y+9,54,40),28);
    EraText("时代片段状态"+n,owned?"已归档":"未取得",CR(dst.x+1,dst.y+44,79,23),16,true);
   }
  }
  EraText("时代通行标题","通行条件",CR(1017,594,172,41),28,false,true);
  EraText("时代通行规则","集齐本时代三首歌曲的九个片段",CR(888,637,389,41),21);
  string passage=songs<3?"尚缺 "+(3-songs)+" 首歌曲片段":era==8?"九时代音乐收集条件已达成":"满足前往"+six.worlds[era+1].name+"时代的音乐条件";
  EraText("时代通行状态",passage,CR(888,681,389,41),22);
  int chosenRank=stars(dossierChapter);
  string note=PlannedChapters[era][dossierChapter-1]+" · "+(chosenRank>0?"最佳 "+chosenRank+" 星":"尚无通关记录");
  EraText("时代选章说明",note,CR(878,726,407,29),18);
 }
}
}
