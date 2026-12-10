using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public static class BroadcastAreas {
  public static readonly string[] Names={"入口检修道","西录音区","东录音区","维护侧台","升降台","中层总线"};
  public static readonly Vector3[] Positions={new Vector3(-25,0,-15),new Vector3(-17,0,-14),new Vector3(-7,0,-22),new Vector3(-20,0,-26),new Vector3(1,0,-20),new Vector3(0,12.2f,-8)};
  public static string Here(Vector3 p)=>p.y>6?Names[5]:p.z<-21&&p.x<-15?Names[3]:p.x<-19?Names[0]:p.x<-10?Names[1]:p.x<-3?Names[2]:Names[4];
 }
}
