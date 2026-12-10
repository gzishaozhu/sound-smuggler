using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
 // Quiet gold corner inlays retain mouse and keyboard focus without a box.
 public sealed class ArchiveFocusAccent : MaskableGraphic
 {
  protected override void OnPopulateMesh(VertexHelper vh)
  {
   vh.Clear();var r=rectTransform.rect;
   float size=Mathf.Clamp(Mathf.Min(r.width,r.height)*.13f,3,8);
   var gold=new Color(.91f,.74f,.43f,.88f);
   foreach(float x in new[]{r.xMin+5,r.xMax-5})
    foreach(float y in new[]{r.yMin+5,r.yMax-5}){
     int n=vh.currentVertCount;
     vh.AddVert(new Vector2(x-size*.5f,y),gold,Vector2.zero);
     vh.AddVert(new Vector2(x,y+size*.28f),gold,Vector2.zero);
     vh.AddVert(new Vector2(x+size*.5f,y),gold,Vector2.zero);
     vh.AddVert(new Vector2(x,y-size*.28f),gold,Vector2.zero);
     vh.AddTriangle(n,n+1,n+2);vh.AddTriangle(n,n+2,n+3);
    }
  }
 }
}
