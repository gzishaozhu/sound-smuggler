using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed partial class ArchiveFrontEnd {
  int broadcastMapFloor;
  void BuildBroadcastMap(Transform sheet,ChapterExpedition chapter){
   if(chapter.chapter!=2){Label(sheet,"本轮地图更新针对广播脊柱。当前章节地图待按场景重建。",65,170,1150,90,25);return;}
   Label(sheet,"广播脊柱 / 建筑测绘与调查记录",65,112,1100,35,22,false,ink);
   var area=Panel(sheet,65,160,640,505,new Color(.07f,.11f,.11f)).rectTransform;area.gameObject.AddComponent<RectMask2D>();
   var map=Rect("广播地图",area,0,0,640,505).gameObject.AddComponent<BroadcastMapView>();map.Chapter=chapter;map.SelectedFloor=broadcastMapFloor;
   Label(sheet,"上方为北 · 底图来自场景碰撞模型，通行性另行验证",65,635,640,30,15,false,craftGold);
   Button(sheet,"地面 · 0 米",750,160,275,()=>{broadcastMapFloor=0;Show("map");});
   Button(sheet,"中层 · 12 米",1050,160,275,()=>{broadcastMapFloor=1;Show("map");});
   Label(sheet,(broadcastMapFloor==0?"当前显示地面":"当前显示中层")+"    /    玩家位于"+(BroadcastSurvey.Floor(chapter.PlayerPosition)==0?"地面":"中层"),750,226,575,32,19,false,ink);
   var survey=chapter.Survey;
   for(int i=0;i<3;i++){
    int n=i;bool found=survey&&(survey.FoundMask&(1<<i))!=0;
    Button(sheet,found?BroadcastSurvey.Titles[i]:"尚未发现的调查记录",750,278+i*69,575,()=>{survey.Tracked=n;broadcastMapFloor=BroadcastSurvey.Floor(BroadcastSurvey.Regions[n]);Show("map");},found);
   }
   int selected=survey?survey.Tracked:-1;
   Label(sheet,selected>=0?BroadcastSurvey.Notes[selected]:"在场景中靠近记录板，按 E 阅读。\n发现记录后，点击上方条目追踪搜索区域。",750,495,575,106,20,false,ink);
   Label(sheet,"金色范围：线索搜索区（非精确目标）\n青色点：已采样声源；金色小点：已读记录\n三角：玩家朝向。地图不会显示隐藏守卫。",750,602,575,70,16,false,ink);
  }
 }
}
