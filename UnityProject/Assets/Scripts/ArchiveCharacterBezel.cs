using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
 // Independently rendered beveled plaque: no screenshot pixels or baked text.
 public sealed class ArchiveCharacterBezel : Image
 {
  public Color edge=new Color(.61f,.43f,.22f),upper=new Color(.12f,.20f,.20f),lower=new Color(.055f,.095f,.10f);
  public float cut=10;
  public bool carved;
  protected override void OnPopulateMesh(VertexHelper vh)
  {
   vh.Clear();var r=rectTransform.rect;
   if(carved){
    Add(vh,new Rect(r.x+1,r.y-2,r.width-2,r.height),cut,new Color(.02f,.022f,.022f,.72f),new Color(.015f,.012f,.010f,.72f));
    Add(vh,r,cut,new Color(.73f,.57f,.36f)*color,new Color(.44f,.30f,.16f)*color);
    Add(vh,new Rect(r.x+1.4f,r.y+1.4f,r.width-2.8f,r.height-2.8f),cut-1,new Color(.17f,.13f,.08f)*color,new Color(.14f,.09f,.04f)*color);
    Add(vh,new Rect(r.x+3.1f,r.y+3.1f,r.width-6.2f,r.height-6.2f),cut-2,upper*color,lower*color);
    var glint=new Color(.79f,.64f,.41f,.93f)*color;
    Add(vh,new Rect(r.xMin+6,r.center.y-2,4,4),2,glint,edge*color);
    Add(vh,new Rect(r.xMax-10,r.center.y-2,4,4),2,glint,edge*color);
    return;
   }
   Add(vh,r,cut,edge*color,new Color(.25f,.17f,.09f)*color);
   var inside=new Rect(r.x+2,r.y+2,r.width-4,r.height-4);
   if(inside.width>0&&inside.height>0)Add(vh,inside,Mathf.Max(0,cut-1),upper*color,lower*color);
  }
  static void Add(VertexHelper vh,Rect r,float cut,Color top,Color bottom)
  {
   cut=Mathf.Min(cut,Mathf.Min(r.width,r.height)*.45f);int start=vh.currentVertCount;
   Vector2[] points={new Vector2(r.xMin+cut,r.yMin),new Vector2(r.xMax-cut,r.yMin),new Vector2(r.xMax,r.yMin+cut),new Vector2(r.xMax,r.yMax-cut),new Vector2(r.xMax-cut,r.yMax),new Vector2(r.xMin+cut,r.yMax),new Vector2(r.xMin,r.yMax-cut),new Vector2(r.xMin,r.yMin+cut)};
   vh.AddVert(r.center,Color.Lerp(bottom,top,.5f),Vector2.zero);
   foreach(var p in points)vh.AddVert(p,Color.Lerp(bottom,top,Mathf.InverseLerp(r.yMin,r.yMax,p.y)),Vector2.zero);
   for(int i=0;i<8;i++)vh.AddTriangle(start,start+1+i,start+1+(i+1)%8);
  }
 }
}
