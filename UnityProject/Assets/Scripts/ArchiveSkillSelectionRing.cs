using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class ArchiveSkillSelectionRing:MaskableGraphic {
  protected override void OnPopulateMesh(VertexHelper vh){
   vh.Clear();var r=rectTransform.rect;Vector2 c=r.center;float outer=Mathf.Min(r.width,r.height)/2,inner=outer-2.5f;
   for(int i=0;i<72;i++){
    float a=i*Mathf.PI*2/72,b=(i+1)*Mathf.PI*2/72;int n=vh.currentVertCount;
    vh.AddVert(c+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*inner,color,Vector2.zero);
    vh.AddVert(c+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*outer,color,Vector2.zero);
    vh.AddVert(c+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*outer,color,Vector2.zero);
    vh.AddVert(c+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*inner,color,Vector2.zero);
    vh.AddTriangle(n,n+1,n+2);vh.AddTriangle(n,n+2,n+3);
   }
  }
 }
}
