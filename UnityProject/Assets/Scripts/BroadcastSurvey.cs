using System.Collections;
using UnityEngine;

namespace SoundSmuggler {
 // Both maps use the same world projection and scene-derived floor textures.
 public sealed class BroadcastSurvey : MonoBehaviour {
  public const float MinX=-52, MaxX=52, MinZ=-41, MaxZ=41;
  public const int Width=832, Height=656;
  public readonly Texture2D[] Floors=new Texture2D[2];
  public readonly Texture2D[] PaperFloors=new Texture2D[2],InkFloors=new Texture2D[2];
  public bool Ready {get;private set;}
  public int FoundMask=>chapter?chapter.RunEvidence.clueMask:0;
  public int Tracked=-1;
  public static readonly Vector3[] CluePositions={new Vector3(-20,.2f,-18.6f),new Vector3(-10,.2f,-18.6f),new Vector3(0,12.2f,-15),new Vector3(-22,.2f,-21)};
  public static readonly string[] Titles={"值班交接单","转播链维修记录","升降台调度便签","维护登记卡"};
  public static readonly string[] Notes={
   "西录音区：交接员将母带封存在带旧铜封条的柜内。封条编号可用于核对开启。找到柜门后检查，采样判断低频持续声；主干 A 保存原声。避免守卫视线。",
   "东段：左声道中频脉冲是目标，右声道低频持续是串扰；单声道辅助仍可按节奏分辨。常规+B保存主线；切A再Q可分流。东侧设备声匣另用中频/脉冲/轻声+B；维修记录可关闭声压报警，也可击倒猎犬解除驻守。",
   "总线Q采样后发送维修脉冲2+B、承载声1+A、指令声3+A，每次接入后12秒内续接下一声部。错序或超时仅复位当前组合。再以高频/短令/强声+A录音。暂停冻结窗口，回升降台撤离。",
   "维护侧台：登记的封存柜采用东录音区校验声纹。先试听东区，再到西录音区核对柜门，也能绕开交接单。风管口附近可另外录制环境声；不是通关必需品。"};
  public static readonly Vector3[] Regions={new Vector3(-16,0,-18),new Vector3(-7,0,-18),new Vector3(0,12.2f,-10),new Vector3(-19,0,-23)};
  ChapterExpedition chapter;
  Material paper;
  public static Vector2 WorldUV(Vector3 p){return new Vector2((p.x-MinX)/(MaxX-MinX),(p.z-MinZ)/(MaxZ-MinZ));}
  public static int Floor(Vector3 p){return p.y>6?1:0;}
  public int Nearby {
   get {if(!chapter)return -1;for(int i=0;i<CluePositions.Length;i++)if(Vector3.Distance(chapter.PlayerPosition,CluePositions[i])<2.2f)return i;return -1;}
  }
  public string Prompt {get{int n=Nearby;return n<0?"":"E 阅读 · "+Titles[n];}}
  public string LastNote {get;private set;}
  public bool ReadNearby(){int n=Nearby;if(n<0)return false;var from=chapter.PlayerPosition+Vector3.up;var delta=CluePositions[n]+Vector3.up-from;foreach(var hit in Physics.RaycastAll(from,delta.normalized,delta.magnitude,~0,QueryTriggerInteraction.Ignore))if(hit.collider.name.StartsWith("Environment_"))return false;chapter.RunEvidence.clueMask|=1<<n;Tracked=n;LastNote=Notes[n];if(ArchiveFrontEnd.Active)ArchiveFrontEnd.Instance.CommitProgress();return true;}
  IEnumerator Start(){
   chapter=GetComponent<ChapterExpedition>();
   paper=new Material(Shader.Find("Standard"));paper.color=new Color(.64f,.51f,.31f);
   for(int i=0;i<CluePositions.Length;i++){
    var board=GameObject.CreatePrimitive(PrimitiveType.Cube);board.name="调查记录_"+Titles[i];board.transform.SetParent(transform,false);
    // Keep the upper landing's central walking lane clear; the note remains within reading range.
    float side=i>=2?1.2f:0;
    board.transform.position=CluePositions[i]+new Vector3(side,.83f,.8f);board.transform.localScale=new Vector3(.64f,.018f,.40f);board.GetComponent<Renderer>().sharedMaterial=paper;
    var table=GameObject.CreatePrimitive(PrimitiveType.Cube);table.name="阅读载体_工作台"+i;table.transform.SetParent(transform,false);table.transform.position=board.transform.position-Vector3.up*.07f;table.transform.localScale=new Vector3(.74f,.09f,.52f);table.GetComponent<Renderer>().sharedMaterial=paper;
    for(int leg=0;leg<4;leg++){var support=GameObject.CreatePrimitive(PrimitiveType.Cube);support.name="工作台支脚_"+i+"_"+leg;support.transform.SetParent(transform,false);support.transform.position=CluePositions[i]+new Vector3(side+(leg%2==0?-.29f:.29f),.37f,.8f+(leg<2?-.18f:.18f));support.transform.localScale=new Vector3(.045f,.74f,.045f);support.GetComponent<Renderer>().sharedMaterial=paper;}
   }
   yield return null; // Include investigation-side collision deck generated during Start.
   var meshes=GetComponentsInChildren<MeshFilter>();
   for(int floor=0;floor<2;floor++){
    var pixels=new Color32[Width*Height];for(int i=0;i<pixels.Length;i++)pixels[i]=new Color32(18,29,29,255);
    float level=floor==0?0:12.2f;int count=0;
    foreach(var filter in meshes){
     if(!filter.name.StartsWith("Environment_")||!filter.sharedMesh||!filter.GetComponent<Collider>())continue;
     var vertices=filter.sharedMesh.vertices;var indices=filter.sharedMesh.triangles;
     for(int i=0;i<indices.Length;i+=3){
      Vector3 a=filter.transform.TransformPoint(vertices[indices[i]]),b=filter.transform.TransformPoint(vertices[indices[i+1]]),c=filter.transform.TransformPoint(vertices[indices[i+2]]);
      float low=Mathf.Min(a.y,Mathf.Min(b.y,c.y)),high=Mathf.Max(a.y,Mathf.Max(b.y,c.y));
      if(low<level-1.1f||high>level+.6f||high-low>.45f)continue;
      var normal=Vector3.Cross(b-a,c-a).normalized;if(normal.y<.65f)continue;
      Raster(pixels,WorldUV(a),WorldUV(b),WorldUV(c));
     }
     if(++count%8==0)yield return null;
    }
    // Draw actual wall/column intersections at eye height after all floor surfaces.
    foreach(var filter in meshes){
     if(!filter.name.StartsWith("Environment_")||!filter.sharedMesh||!filter.GetComponent<Collider>())continue;
     var v=filter.sharedMesh.vertices;var tris=filter.sharedMesh.triangles;
     for(int i=0;i<tris.Length;i+=3){var a=filter.transform.TransformPoint(v[tris[i]]);var b=filter.transform.TransformPoint(v[tris[i+1]]);var c=filter.transform.TransformPoint(v[tris[i+2]]);Vector3 first=Vector3.zero,second=Vector3.zero;int hits=0;Cut(a,b,level+1,ref first,ref second,ref hits);Cut(b,c,level+1,ref first,ref second,ref hits);Cut(c,a,level+1,ref first,ref second,ref hits);if(hits>=2)Wall(pixels,WorldUV(first),WorldUV(second));}
     if(++count%8==0)yield return null;
    }
    var tex=new Texture2D(Width,Height,TextureFormat.RGBA32,false);tex.name="Broadcast geometry floor "+floor;tex.filterMode=FilterMode.Point;tex.wrapMode=TextureWrapMode.Clamp;
    tex.SetPixels32(pixels);tex.Apply();Floors[floor]=tex;
    PaperFloors[floor]=StyleMap(pixels,floor,false);InkFloors[floor]=StyleMap(pixels,floor,true);
   }
   Ready=true;
  }
  static float Cross(Vector2 a,Vector2 b){return a.x*b.y-a.y*b.x;}
  static void Cut(Vector3 a,Vector3 b,float y,ref Vector3 first,ref Vector3 second,ref int hits){if((a.y<y)==(b.y<y)||Mathf.Abs(b.y-a.y)<.0001f)return;var p=Vector3.Lerp(a,b,(y-a.y)/(b.y-a.y));if(hits==0)first=p;else second=p;hits++;}
  static void Wall(Color32[] pixels,Vector2 a,Vector2 b){a=Vector2.Scale(a,new Vector2(Width,Height));b=Vector2.Scale(b,new Vector2(Width,Height));int steps=Mathf.CeilToInt(Vector2.Distance(a,b));for(int i=0;i<=steps;i++){var p=Vector2.Lerp(a,b,steps==0?0:(float)i/steps);int x=Mathf.RoundToInt(p.x),y=Mathf.RoundToInt(p.y);if(x>=0&&x<Width&&y>=0&&y<Height)pixels[y*Width+x]=new Color32(210,178,113,255);}}
  static void Raster(Color32[] pixels,Vector2 a,Vector2 b,Vector2 c){
   a=Vector2.Scale(a,new Vector2(Width,Height));b=Vector2.Scale(b,new Vector2(Width,Height));c=Vector2.Scale(c,new Vector2(Width,Height));
   float area=Cross(b-a,c-a);if(Mathf.Abs(area)<.001f)return;
   int x0=Mathf.Clamp(Mathf.FloorToInt(Mathf.Min(a.x,Mathf.Min(b.x,c.x))),0,Width-1),x1=Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(a.x,Mathf.Max(b.x,c.x))),0,Width-1);
   int y0=Mathf.Clamp(Mathf.FloorToInt(Mathf.Min(a.y,Mathf.Min(b.y,c.y))),0,Height-1),y1=Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(a.y,Mathf.Max(b.y,c.y))),0,Height-1);
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){var p=new Vector2(x+.5f,y+.5f);float u=Cross(b-p,c-p)/area,v=Cross(c-p,a-p)/area;if(u>=-.001f&&v>=-.001f&&u+v<=1.001f)pixels[y*Width+x]=new Color32(105,128,113,255);}
  }
  static Texture2D StyleMap(Color32[] source,int floor,bool dark){
   const int scale=2;int w=Width*scale,h=Height*scale;var result=new Color32[w*h];
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int sx=x/scale,sy=y/scale;bool surface=source[sy*Width+sx].r==105,wall=source[sy*Width+sx].r==210;
    bool edge=false;for(int d=0;d<4;d++){int nx=sx+(d==0?-1:d==1?1:0),ny=sy+(d==2?-1:d==3?1:0);if(nx>=0&&nx<Width&&ny>=0&&ny<Height&&(source[ny*Width+nx].r==105)!=surface)edge=true;}
    Color32 c=new Color32(0,0,0,0);
    if(surface){byte a=(byte)(floor==0?(dark?85:24):235);c=new Color32(49,74,65,a);if(floor==1&&(x%24==0||y%24==0))c=new Color32(107,124,103,a);}
    if(edge&&floor==1)c=dark?new Color32(190,163,109,255):new Color32(155,131,88,255);
    if(wall)c=dark?new Color32(212,180,118,255):new Color32(93,70,43,255);
    result[y*w+x]=c;
   }
   var texture=new Texture2D(w,h,TextureFormat.RGBA32,false);texture.SetPixels32(result);texture.Apply();texture.filterMode=FilterMode.Bilinear;texture.wrapMode=TextureWrapMode.Clamp;return texture;
  }
  void OnDestroy(){foreach(var t in Floors)if(t)Destroy(t);foreach(var t in PaperFloors)if(t)Destroy(t);foreach(var t in InkFloors)if(t)Destroy(t);if(paper)Destroy(paper);}
 }
}
