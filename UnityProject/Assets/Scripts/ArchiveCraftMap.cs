using System;
using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  int mapSelectedClue=-1;
  float mapZoom=1.65f;
  Texture2D mapClean,mapOriginal;
  Image MapArt(Transform parent,string name,Rect box,Rect source,bool original=false){
   var image=Rect(name,parent,box.x,box.y,box.width,box.height).gameObject.AddComponent<Image>();var texture=original?mapOriginal:mapClean;
   var sprite=Sprite.Create(texture,new Rect(source.x,texture.height-source.y-source.height,source.width,source.height),new Vector2(.5f,.5f),100);craftSprites.Add(sprite);image.sprite=sprite;image.raycastTarget=false;return image;
  }
  Text MapText(Transform parent,string value,Rect box,int size,Color color){var t=Label(parent,value,box.x,box.y,box.width,box.height,size,false,color);t.font=titleFont;t.verticalOverflow=VerticalWrapMode.Truncate;return t;}
  Button MapButton(Transform parent,string id,string label,Rect box,Rect source,Action action,bool enabled=true,bool original=false,bool paperButton=false){
   var im=MapArt(parent,id,box,source,original);im.raycastTarget=true;
   if(original){MapArt(im.transform,"独立文字底",new Rect(55,9,box.width-75,box.height-18),paperButton?new Rect(910,270,120,35):new Rect(1360,400,140,35));}
   var b=im.gameObject.AddComponent<Button>();b.targetGraphic=im;b.interactable=enabled;var colors=b.colors;colors.highlightedColor=new Color(1.14f,1.08f,.90f);colors.pressedColor=new Color(.70f,.82f,.75f);colors.disabledColor=new Color(.60f,.60f,.55f);colors.fadeDuration=.12f;b.colors=colors;
   var t=MapText(im.transform,label,new Rect(original?56:10,8,box.width-(original?77:20),box.height-14),23,paperButton?craftInk:craftGold);t.alignment=TextAnchor.MiddleCenter;
   b.onClick.AddListener(()=>{SettingsSound();action();});return b;
  }
  BroadcastMapView MapViewport(Transform parent,string id,Rect box,ChapterExpedition chapter,int floor,bool paperMap,bool mini=false){
   var frame=Rect(id,parent,box.x,box.y,box.width,box.height);frame.gameObject.AddComponent<RectMask2D>();float w=Mathf.Min(box.width,box.height*104f/82f),h=w*82f/104f;var v=Rect("实时场景与标记",frame,(box.width-w)/2,(box.height-h)/2,w,h).gameObject.AddComponent<BroadcastMapView>();v.Chapter=chapter;v.SelectedFloor=floor;v.PaperStyle=paperMap;v.Mini=mini;v.FixedOverview=true;return v;
  }
  void BuildCraftMap(ChapterExpedition chapter){
   foreach(var s in craftSprites)Destroy(s);craftSprites.Clear();
   mapClean=Resources.Load<Texture2D>("ArchiveUI/V34_MapClean");mapOriginal=Resources.Load<Texture2D>("ArchiveUI/V34_MapOriginal");
   var layout=Rect("V34 分层地图界面",root,0,0,1672,941);layout.localScale=new Vector3(1600f/1672,900f/941,1);
   MapArt(layout,"静态纸面与边框",new Rect(0,0,1672,941),new Rect(0,0,1672,941));
   MapButton(layout,"地面 · 0 米","地面",new Rect(465,54,253,58),new Rect(465,54,253,58),()=>{broadcastMapFloor=0;Show("map");});
   MapButton(layout,"中层 · 12 米","中层 · 12米",new Rect(722,54,274,58),new Rect(722,54,274,58),()=>{broadcastMapFloor=1;Show("map");});
   Panel(layout,broadcastMapFloor==0?562:826,107,66,3,craftJade).raycastTarget=false;
   MapButton(layout,"关闭地图","Esc 关闭",new Rect(1518,96,132,42),new Rect(722,54,274,58),Resume);
   var mainMap=MapViewport(layout,"详细地图",new Rect(161,166,922,644),chapter,broadcastMapFloor,true);mainMap.Zoom=broadcastMapFloor==1?mapZoom:1;
   MapText(layout,broadcastMapFloor==0?"地面设施":"中层转播设施",new Rect(182,178,250,30),20,craftInk);
   // The locator uses live geometry, not the lower-floor illustration baked into the concept.
   MapViewport(layout,"另一楼层参考",new Rect(59,609,238,170),chapter,1-broadcastMapFloor,true);
   MapText(layout,broadcastMapFloor==0?"中层（参考）":"地面（参考）",new Rect(61,583,250,28),17,craftInk);
   var survey=chapter.Survey;int found=survey?survey.FoundMask:0;
   if(mapSelectedClue<0||((found&(1<<mapSelectedClue))==0))mapSelectedClue=survey?survey.Tracked:-1;
   for(int i=0;i<BroadcastSurvey.Titles.Length;i++){
    int n=i;bool known=(found&(1<<i))!=0,selected=i==mapSelectedClue;
    var source=selected?new Rect(1223,340,411,61):new Rect(1224,214,405,56);
    MapButton(layout,"地图线索"+i,known?BroadcastSurvey.Titles[i]:"尚未发现的记录",new Rect(1224,214+i*50,405,46),source,()=>{mapSelectedClue=n;Show("map");},known,true,!selected);
   }
   string note=mapSelectedClue>=0?BroadcastSurvey.Notes[mapSelectedClue]:"靠近场景中的记录板，按 E 阅读。\n已发现的线索可在此回看与追踪。";
   MapText(layout,ArchiveBindings.Instruction(note),new Rect(1228,420,393,85),16,new Color(.89f,.85f,.74f));
   bool tracking=survey&&mapSelectedClue>=0&&survey.Tracked==mapSelectedClue;
   MapButton(layout,"追踪此线索",tracking?"取消追踪":"追踪此线索",new Rect(1262,510,316,54),new Rect(722,54,274,58),()=>{survey.Tracked=tracking?-1:mapSelectedClue;if(survey.Tracked>=0)broadcastMapFloor=BroadcastSurvey.Floor(BroadcastSurvey.Regions[survey.Tracked]);Show("map");},mapSelectedClue>=0);
   MapText(layout,"实时小地图",new Rect(1218,594,250,32),24,craftGold);
   MapText(layout,"M 返回游戏",new Rect(1498,601,140,26),16,craftGold);
   var preview=MapViewport(layout,"实时小地图",new Rect(1220,641,394,168),chapter,0,false,true);preview.Zoom=BroadcastSurvey.Floor(chapter.PlayerPosition)==1?3:1;
   MapText(layout,BroadcastSurvey.Floor(chapter.PlayerPosition)==0?"地面":"中层",new Rect(1227,776,90,27),18,craftGold);
   MapButton(layout,"地图总览","总览",new Rect(875,765,108,35),new Rect(465,54,253,58),()=>{mapZoom=1;Show("map");});
   MapButton(layout,"地图细览","细览",new Rect(989,765,108,35),new Rect(722,54,274,58),()=>{mapZoom=1.65f;Show("map");});
  }
 }
}
