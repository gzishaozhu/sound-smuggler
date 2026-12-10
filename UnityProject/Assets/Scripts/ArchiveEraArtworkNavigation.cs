using System;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  Button ArtHotspot(string name,float x,float y,float w,float h,Action action,bool selected=false,bool enabled=true,bool solid=false){
   var im=Panel(root,x,y,w,h,new Color(Moss.r,Moss.g,Moss.b,solid?.96f:selected?.14f:.001f));((ArchiveRoundedImage)im).radius=20;
   im.gameObject.name=name;
   var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.interactable=enabled;
   var colors=b.colors;colors.normalColor=Color.white;colors.highlightedColor=new Color(1.15f,1.15f,1.05f);colors.pressedColor=new Color(.6f,.7f,.5f);b.colors=colors;b.onClick.AddListener(()=>action());
   if(selected){
    // Four slim inset rules mark selection without replacing the illustrated card.
    Panel(im.transform,12,4,w-24,2,Clay).raycastTarget=false;
    Panel(im.transform,12,h-6,w-24,2,Clay).raycastTarget=false;
   }
   return b;
  }
  void ArtCaption(string text,float x,float y,float w,float h,int size,bool display=false,Color? color=null){
   var label=Label(root,text,x,y,w,h,size,display,color??ink);label.fontStyle=display?FontStyle.Bold:FontStyle.Normal;
  }
  void BuildEraNavigationV19(string page){
   bool chapters=page=="worldchapters",zhou=selectedEra==0,modern=selectedEra==8;
   Panel(root,-2400,-1400,6400,3700,Sand).raycastTarget=false;
   var texture=Resources.Load<Texture2D>(chapters?"ArchiveUI/ChapterBackgroundV19":"ArchiveUI/EraBackgroundV19");
   if(!texture){BuildEraNavigation(page);return;}
   var bg=Rect("原稿美术背景",root,0,0,1600,900).gameObject.AddComponent<RawImage>();bg.texture=texture;bg.raycastTarget=false;
   ArtCaption("声音走私者",25,45,265,66,43,true);
   ArtCaption(chapters?EraNames[selectedEra]+" · "+EraThemes[selectedEra]:"时代回响",328,37,1050,76,60,true);
   ArtCaption(chapters?"选择章节，查看任务与开放状态":"沿着音乐，走进不同的时代",335,116,930,42,25);
   string back=chapters?"返回时代":"返回大厅";
   ArtHotspot(back,1412,25,155,49,()=>Show(chapters?"worlds":"lobby"));
   ArtCaption(back,1441,34,135,32,20);
   if(!chapters){
    for(int i=0;i<9;i++){
     int n=i;float x=36+i%3*311,y=166+i/3*198;
     ArtHotspot("选择时代 "+EraNames[i],x,y,302,185,()=>{selectedEra=n;selectedEraChapter=0;Show("worlds");},selectedEra==i);
     ArtCaption(EraNames[i],x+22,y+14,267,47,i==2?29:36,true);
     ArtCaption(EraStatus(i),x+24,y+67,255,30,17,false,Moss);
    }
    ArtCaption(EraNames[selectedEra]+" · "+EraThemes[selectedEra],1025,184,525,86,zhou?45:34,true);
    ArtCaption(zhou?"九章，寻回三首曲目的片段":modern?"九章规划 · 三章旧版原型试玩":"九章规则已规划 · 内容制作中",1070,276,462,48,24);
    ArtCaption(EraStatus(selectedEra),1070,334,450,39,21);
    if(modern)EraPicture(root,"ArchiveUI/ChapterPhotosV8",971,414,560,205,1);
    ArtHotspot("查看章节",1122,661,264,57,()=>{selectedEraChapter=0;Show("worldchapters");});
    ArtCaption("查看章节",1181,670,195,42,24,true,Sand);
    ArtCaption("规划时代可预览，尚未开放游玩",64,768,830,36,18);
   }else{
    string[] titles=PlannedChapters[selectedEra];
    for(int i=0;i<titles.Length;i++){
     int n=i;float x=36+i%3*311,y=166+i/3*198;
     ArtHotspot("查看章节 "+i,x,y,302,185,()=>{selectedEraChapter=n;Show("worldchapters");},selectedEraChapter==i);
     ArtCaption((i+1).ToString("00"),x+23,y+15,70,40,25,true,Moss);
     ArtCaption(titles[i],x+23,y+64,267,52,30,true);
     string status=modern&&i==8?(Modern09PreviewAvailable?"场景预览 · 玩法未完成":"场景制作中 · 本包未开放"):zhou&&i==0?(Ledger.BestStars("ZH-01")>0?"已归档 · 最佳 "+Ledger.BestStars("ZH-01")+" 星":"探索试玩 · 美术迭代中"):MusicGateOpen(selectedEra)?"第"+(i/3+1)+"首 · 内容制作中":"需完成前一时代歌曲";
     var statusPaper=Panel(root,x+13,y+128,276,39,new Color(Sand.r,Sand.g,Sand.b,.93f));((ArchiveRoundedImage)statusPaper).radius=12;statusPaper.raycastTarget=false;
     ArtCaption(status,x+23,y+137,260,30,17,false,ink);
    }
    if(titles.Length>0){
     ArtCaption((selectedEraChapter+1).ToString("00")+"  "+titles[selectedEraChapter],1022,183,527,74,39,true);
     ArtCaption(modern&&selectedEraChapter==8?(Modern09PreviewAvailable?"第九章场景预览；正式玩法未完成。":"第九章正在重新制作，本包尚未开放。下方可试玩原有三章。"):modern?"正式现代九章仍在制作；下方可试玩旧版原型。":zhou&&selectedEraChapter==0?"门楼记录 → 前庭目录 → 隐藏声匣；校准、录音后返回南门归档。":MusicGateOpen(selectedEra)?"玩法已规划；独立场景尚未制作。":"需集齐前一时代九个主线片段；正式关卡仍在制作。",1047,283,493,79,23);
     if(modern)for(int j=0;j<3;j++){
      int index=j;float y=409+j*74;
      ArtHotspot("旧版原型试玩 "+ModernChapters[j],986,y,528,61,()=>Launch(ModernScenes[index]),false,Application.CanStreamedLevelBeLoaded(ModernScenes[j]),true);
      ArtCaption("试玩 "+ModernChapters[j]+"  ·  不计 V20 歌曲",1010,y+11,488,40,20,true,Sand);
     }
     bool zhouReady=zhou&&selectedEraChapter==0&&Application.CanStreamedLevelBeLoaded("ZhouChapter01");
     bool modern09=modern&&selectedEraChapter==8&&Modern09PreviewAvailable;
     string enter=modern09?"进入第九章漫游":zhouReady?"进入庭前初声":"正式关卡制作中";
     ArtHotspot(enter,1122,661,264,57,()=>{if(modern09)LaunchModern09Roam();else if(zhouReady)Launch("ZhouChapter01");},false,modern09||zhouReady,true);
     ArtCaption(enter,1144,673,237,38,18,true,Sand);
    }
    ArtCaption(zhou?"每三关合成一曲；九关集齐三曲后开启秦世界。":modern?"旧版三章保留试玩；正式现代九章另行制作。":"集齐前一时代三首歌满足通行；内容开放取决于制作进度。",64,768,1250,39,18);
   }
  }
 }
}
