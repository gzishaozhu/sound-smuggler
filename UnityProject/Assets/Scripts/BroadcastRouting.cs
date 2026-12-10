namespace SoundSmuggler {
 // Physical routing is independent of pitch (band) and the sampled audio track.
 public static class BroadcastRouting {
  public static int RequiredRoute(int node){return node==1?1:0;}
  public static string RouteName(int route){return route==0?"A 主干":"B 旁路";}
  public static string BlockReason(int node,int samples,int solved,int route){
   if(node<0||node>2)return "无效终端";
   if((solved&(1<<node))!=0)return "该终端已经归档";
   if((samples&(1<<node))==0)return "先按 Q 采样试听，取得此终端的声纹。";
   if(node==2&&(solved&3)!=3)return "中层总线未供能：先完成地面两段，顺序不限。";
   if(route!=RequiredRoute(node))return node==1?"主干有串扰：查看维修记录，按 B 切到旁路。":"主干未接通：查看记录，按 B 切回主干。";
   return "";
  }
 }
}
