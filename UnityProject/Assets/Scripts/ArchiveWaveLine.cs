using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class ArchiveWaveLine:MaskableGraphic {
  public float Amplitude=.7f;public float Speed=1.2f;
  protected override void OnPopulateMesh(VertexHelper vh){vh.Clear();var r=rectTransform.rect;int count=82;for(int i=0;i<count-1;i++){float x1=r.xMin+r.width*i/(count-1f),x2=r.xMin+r.width*(i+1)/(count-1f);float y1=r.center.y+Mathf.Sin(i*.48f+Time.unscaledTime*Speed)*r.height*.32f*Amplitude*(.5f+.5f*Mathf.Sin(i*.18f));float y2=r.center.y+Mathf.Sin((i+1)*.48f+Time.unscaledTime*Speed)*r.height*.32f*Amplitude*(.5f+.5f*Mathf.Sin((i+1)*.18f));Vector2 a=new Vector2(x1,y1),b=new Vector2(x2,y2),d=(b-a).normalized,n=new Vector2(-d.y,d.x)*1.3f;int k=vh.currentVertCount;vh.AddVert(a-n,color,Vector2.zero);vh.AddVert(a+n,color,Vector2.zero);vh.AddVert(b+n,color,Vector2.zero);vh.AddVert(b-n,color,Vector2.zero);vh.AddTriangle(k,k+1,k+2);vh.AddTriangle(k,k+2,k+3);}}
  void Update(){SetVerticesDirty();}
 }
}
