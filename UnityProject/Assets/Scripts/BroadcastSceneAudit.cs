using System.Collections.Generic;
using System.IO;
using UnityEngine;
namespace SoundSmuggler {
 public static class BroadcastSceneAudit {
  public static void Export(ChapterExpedition chapter,string folder){
   var lines=new List<string>{"# C01 广播场景实地测绘","数据来自当前运行场景的实际 MeshFilter/Collider，不是概念图。","坐标单位：米。门/楼梯关键词只作候选，不等于已验收。","## 实际碰撞构件"};
   int n=0;foreach(var m in chapter.GetComponentsInChildren<MeshFilter>()){
    var collider=m.GetComponent<Collider>();if(!m.name.StartsWith("Environment_")||!collider)continue;
    var b=collider.bounds;lines.Add("G"+(++n).ToString("000")+" | "+m.name+" | 中心 "+b.center.ToString("F2")+" | 尺寸 "+b.size.ToString("F2"));
   }
   lines.Add("## 已存在的功能节点");
   lines.Add("P00 当前出生位置 "+chapter.PlayerPosition.ToString("F2"));
   for(int i=0;i<BroadcastSurvey.Titles.Length;i++)lines.Add("L0"+i+" 线索 "+BroadcastSurvey.Titles[i]+" "+BroadcastSurvey.CluePositions[i].ToString("F2"));
   for(int i=0;i<3;i++)lines.Add("T0"+i+" 广播区 "+BroadcastSurvey.Regions[i].ToString("F2"));
   lines.Add("O00 可选维护风声 "+BroadcastInquiryRules.Branch.ToString("F2"));
   lines.Add("O01 可选继电设备声 "+BroadcastDeviceRules.Position.ToString("F2")+"；维修工作台 → 东终端 → 设备声匣 → 东终端，实走见 C07 报告。");
   lines.Add("V00 升降台下站 (0,0,-18)；V01 上站 (0,12.2,-18)；E00 地面撤离点同下站。");
   lines.Add("## 由地板投影计算的空间连通块");
   if(chapter.Survey&&chapter.Survey.Ready)for(int f=0;f<2;f++){
    var texture=chapter.Survey.Floors[f];File.WriteAllBytes(Path.Combine(folder,"C01_floor"+f+".png"),texture.EncodeToPNG());
    var px=texture.GetPixels32();var seen=new bool[px.Length];var sizes=new List<int>();
    for(int i=0;i<px.Length;i++)if(!seen[i]&&px[i].r==105){var q=new Queue<int>();q.Enqueue(i);seen[i]=true;int size=0;while(q.Count>0){int p=q.Dequeue();size++;foreach(int v in new[]{p-1,p+1,p-texture.width,p+texture.width}){if(v<0||v>=px.Length||seen[v]||px[v].r!=105||Mathf.Abs(v%texture.width-p%texture.width)>1)continue;seen[v]=true;q.Enqueue(v);}}if(size>=100)sizes.Add(size);}
    sizes.Sort((a,b)=>b.CompareTo(a));lines.Add("楼层 "+f+"：大于100像素的连通块面积："+string.Join(", ",sizes));
   }
   lines.Add("## 主线可达图");
   lines.Add("P00 → T00 ↔ T01 → V00 ⇅ V01 → T02 → V01 ⇅ V00/E00。实际步行结果见 CH2_playtest.txt，未通过的边不能视为已可达。");
   lines.Add("## 尚缺的空间内容");
   lines.Add("现有功能定位为两段地面广播区、中层总线及升降/撤离节点；不能宣称已有十间可探索房间。");
   lines.Add("V64 已加入封存柜和地面维护侧台可选声区；维护夹层、独立调查室、捷径门等仍需按真实空间扩建。侧台不是已完成的夹层。");
   lines.Add("限制：地板连通块是投影分析，不是角色净空/NavMesh验收；未覆盖全地图支路。");
   File.WriteAllLines(Path.Combine(folder,"C01_实地空间清单.md"),lines);
  }
 }
}
