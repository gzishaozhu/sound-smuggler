using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class LiyuanMapArrow:Graphic {
  protected override void OnPopulateMesh(VertexHelper vh){vh.Clear();var r=rectTransform.rect;vh.AddVert(new Vector3(r.center.x,r.yMax),color,Vector2.zero);vh.AddVert(new Vector3(r.xMin,r.yMin),color,Vector2.zero);vh.AddVert(new Vector3(r.center.x,r.yMin+r.height*.24f),color,Vector2.zero);vh.AddVert(new Vector3(r.xMax,r.yMin),color,Vector2.zero);vh.AddTriangle(0,1,2);vh.AddTriangle(0,2,3);}
 }
}
