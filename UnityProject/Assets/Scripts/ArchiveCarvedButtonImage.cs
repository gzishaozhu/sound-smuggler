using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Sprites;
namespace SoundSmuggler {
 // UI mesh follows the carved silhouette; no rectangular paper surrounds the button.
 public sealed class ArchiveCarvedButtonImage:Image {
  public bool ornate;
  protected override void OnPopulateMesh(VertexHelper vh){
   if(!sprite){base.OnPopulateMesh(vh);return;}
   vh.Clear();var r=rectTransform.rect;var uv=DataUtility.GetOuterUV(sprite);
   Vector2[] points=ornate?new[]{new Vector2(0,.5f),new Vector2(.06f,.69f),new Vector2(.05f,.81f),new Vector2(.10f,.94f),new Vector2(.21f,.97f),new Vector2(.79f,.97f),new Vector2(.90f,.94f),new Vector2(.95f,.81f),new Vector2(.94f,.69f),new Vector2(1,.5f),new Vector2(.94f,.31f),new Vector2(.95f,.19f),new Vector2(.90f,.06f),new Vector2(.79f,.03f),new Vector2(.21f,.03f),new Vector2(.10f,.06f),new Vector2(.05f,.19f),new Vector2(.06f,.31f)}:new[]{new Vector2(.02f,.24f),new Vector2(.07f,.06f),new Vector2(.93f,.06f),new Vector2(.98f,.24f),new Vector2(.98f,.76f),new Vector2(.93f,.94f),new Vector2(.07f,.94f),new Vector2(.02f,.76f)};
   vh.AddVert(r.center,color,new Vector2((uv.x+uv.z)/2,(uv.y+uv.w)/2));
   foreach(var p in points)vh.AddVert(new Vector2(r.x+p.x*r.width,r.y+p.y*r.height),color,new Vector2(Mathf.Lerp(uv.x,uv.z,p.x),Mathf.Lerp(uv.y,uv.w,p.y)));
   for(int i=0;i<points.Length;i++)vh.AddTriangle(0,1+i,1+(i+1)%points.Length);
  }
 }
}
