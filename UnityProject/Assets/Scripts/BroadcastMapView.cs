using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class BroadcastMapView:MaskableGraphic {
  public ChapterExpedition Chapter;
  public bool Mini;
  public int SelectedFloor;
  public bool PaperStyle,FixedOverview;
  public float Zoom=1;
  RawImage background;
  Rect uv=new Rect(0,0,1,1);
  Text[] areaLabels;
  static Font regionFont;
  void Labels(int floor){
   if(areaLabels==null){areaLabels=new Text[BroadcastAreas.Names.Length];for(int i=0;i<areaLabels.Length;i++){
    var go=new GameObject("区域名_"+i,typeof(RectTransform),typeof(Text));go.transform.SetParent(transform,false);
    var t=go.GetComponent<Text>();t.raycastTarget=false;if(!regionFont)regionFont=Font.CreateDynamicFontFromOSFont("Microsoft YaHei",14);t.font=regionFont;t.fontSize=Mini?11:14;t.alignment=TextAnchor.MiddleCenter;
    t.color=PaperStyle?new Color(.23f,.18f,.1f):new Color(.95f,.87f,.66f);t.rectTransform.sizeDelta=new Vector2(Mini?rectTransform.rect.width-12:110,Mini?22:25);areaLabels[i]=t;
   }}
   for(int i=0;i<areaLabels.Length;i++){var t=areaLabels[i];if(Mini){t.gameObject.SetActive(i==0);if(i==0){t.text=BroadcastAreas.Here(Chapter.PlayerPosition);t.rectTransform.localPosition=new Vector3(0,rectTransform.rect.yMin+14,0);}}else{
    var p=BroadcastAreas.Positions[i];bool visible=Visible(p,floor);t.gameObject.SetActive(visible);if(visible){t.text=BroadcastAreas.Names[i];t.rectTransform.localPosition=Project(p);}
   }}
  }
  protected override void Awake(){base.Awake();raycastTarget=false;var go=new GameObject("场景几何底图",typeof(RectTransform),typeof(RawImage));go.transform.SetParent(transform.parent,false);go.transform.SetSiblingIndex(transform.GetSiblingIndex());background=go.GetComponent<RawImage>();background.raycastTarget=false;var r=background.rectTransform;r.anchorMin=rectTransform.anchorMin;r.anchorMax=rectTransform.anchorMax;r.pivot=rectTransform.pivot;r.anchoredPosition=rectTransform.anchoredPosition;r.sizeDelta=rectTransform.sizeDelta;}
  protected override void OnDestroy(){if(background)Destroy(background.gameObject);base.OnDestroy();}
  protected override void OnEnable(){base.OnEnable();if(background)background.enabled=false;}
  protected override void OnDisable(){if(background)background.enabled=false;base.OnDisable();}
  void Update(){
   if(!Chapter)Chapter=FindObjectOfType<ChapterExpedition>();if(!Chapter||!Chapter.Survey){background.enabled=false;return;}
   int floor=Mathf.Clamp(Mini?BroadcastSurvey.Floor(Chapter.PlayerPosition):SelectedFloor,0,1);
   if(Mini&&!FixedOverview){var p=BroadcastSurvey.WorldUV(Chapter.PlayerPosition);float w=42f/104,h=42f*rectTransform.rect.height/rectTransform.rect.width/82;uv=new Rect(Mathf.Clamp(p.x-w/2,0,1-w),Mathf.Clamp(p.y-h/2,0,1-h),w,h);}else {float scale=1/Mathf.Max(1,Zoom);uv=new Rect(.5f-scale/2,Mathf.Clamp(.4634f-scale/2,0,1-scale),scale,scale);}
   background.texture=PaperStyle?Chapter.Survey.PaperFloors[floor]:Chapter.Survey.InkFloors[floor];background.enabled=background.texture!=null;background.uvRect=uv;Labels(floor);SetVerticesDirty();
  }
  Vector2 Project(Vector3 p){var n=BroadcastSurvey.WorldUV(p);var r=rectTransform.rect;return new Vector2(r.xMin+(n.x-uv.x)/uv.width*r.width,r.yMin+(n.y-uv.y)/uv.height*r.height);}
  bool Visible(Vector3 p,int floor){return BroadcastSurvey.Floor(p)==floor&&uv.Contains(BroadcastSurvey.WorldUV(p));}
  protected override void OnPopulateMesh(VertexHelper vh){
   vh.Clear();if(!Chapter||!Chapter.Survey)return;int floor=Mini?BroadcastSurvey.Floor(Chapter.PlayerPosition):SelectedFloor;
   int known=Chapter.SampleMask|Chapter.ArchiveMask;
   if(Chapter.MapNodes!=null)for(int i=0;i<3;i++)if((known&(1<<i))!=0&&Visible(Chapter.MapNodes[i],floor))Diamond(vh,Project(Chapter.MapNodes[i]),Mini?3:6,new Color(.32f,.91f,.79f));
   for(int i=0;i<BroadcastSurvey.CluePositions.Length;i++)if((Chapter.Survey.FoundMask&(1<<i))!=0&&Visible(BroadcastSurvey.CluePositions[i],floor)){var p=Project(BroadcastSurvey.CluePositions[i]);float s=Mini?.6f:1;Box(vh,p,new Vector2(12,17)*s,new Color(.22f,.18f,.12f));Box(vh,p,new Vector2(9,14)*s,new Color(.90f,.78f,.53f));for(int k=-1;k<=1;k++)Box(vh,p+Vector2.up*k*3*s,new Vector2(6,1)*s,new Color(.25f,.20f,.13f));}
   int tracked=Chapter.Survey.Tracked;if(tracked>=0&&BroadcastSurvey.Floor(BroadcastSurvey.Regions[tracked])==floor){var center=Project(BroadcastSurvey.Regions[tracked]);float radius=5f/104/uv.width*rectTransform.rect.width;for(int n=0;n<60;n++){if(n%3==2)continue;float a=n*Mathf.PI/30,b=(n+1)*Mathf.PI/30;var p=center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*radius;var end=center+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*radius;if(rectTransform.rect.Contains(p)&&rectTransform.rect.Contains(end))Line(vh,p,end,Mini?1:2,new Color(.87f,.60f,.20f,.95f));}}
   var lift=new Vector3(0,floor==0?0:12.2f,-18);if(Visible(lift,floor)){var p=Project(lift);Box(vh,p,new Vector2(12,13),new Color(.84f,.71f,.47f));Box(vh,p,new Vector2(8,9),new Color(.15f,.23f,.21f));for(int i=-1;i<=1;i++)Box(vh,p+Vector2.up*i*3,new Vector2(7,1),new Color(.84f,.71f,.47f));}
   if(Visible(Chapter.PlayerPosition,floor)){var c=Project(Chapter.PlayerPosition);float angle=Camera.main?-Camera.main.transform.eulerAngles.y:0;var q=Quaternion.Euler(0,0,angle);int start=vh.currentVertCount;float s=Mini?1:1.4f;foreach(var v in new[]{new Vector3(0,8),new Vector3(-5,-5),new Vector3(5,-5)})vh.AddVert(c+(Vector2)(q*(v*s)),new Color(1,.93f,.74f),Vector2.zero);vh.AddTriangle(start,start+1,start+2);}
  }
  static void Diamond(VertexHelper vh,Vector2 p,float r,Color c){int n=vh.currentVertCount;vh.AddVert(p+Vector2.up*r,c,Vector2.zero);vh.AddVert(p+Vector2.right*r,c,Vector2.zero);vh.AddVert(p+Vector2.down*r,c,Vector2.zero);vh.AddVert(p+Vector2.left*r,c,Vector2.zero);vh.AddTriangle(n,n+1,n+2);vh.AddTriangle(n,n+2,n+3);}
  static void Box(VertexHelper vh,Vector2 p,Vector2 size,Color c){int n=vh.currentVertCount;vh.AddVert(p+new Vector2(-size.x,-size.y)/2,c,Vector2.zero);vh.AddVert(p+new Vector2(size.x,-size.y)/2,c,Vector2.zero);vh.AddVert(p+size/2,c,Vector2.zero);vh.AddVert(p+new Vector2(-size.x,size.y)/2,c,Vector2.zero);vh.AddTriangle(n,n+1,n+2);vh.AddTriangle(n,n+2,n+3);}
  static void Line(VertexHelper vh,Vector2 a,Vector2 b,float width,Color c){Vector2 d=(b-a).normalized,normal=new Vector2(-d.y,d.x)*width/2;int n=vh.currentVertCount;vh.AddVert(a-normal,c,Vector2.zero);vh.AddVert(a+normal,c,Vector2.zero);vh.AddVert(b+normal,c,Vector2.zero);vh.AddVert(b-normal,c,Vector2.zero);vh.AddTriangle(n,n+1,n+2);vh.AddTriangle(n,n+2,n+3);}
 }
}
