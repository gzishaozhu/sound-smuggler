using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler
{
    // Geometric cut-corner key with inset brass rule, independent of image resolution.
    public sealed class ArchiveButtonImage:Image
    {
        public bool secondary,danger;
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();Rect r=rectTransform.rect;float cut=9;
            var outer=new[]{new Vector2(r.xMin+cut,r.yMin),new Vector2(r.xMax-cut,r.yMin),new Vector2(r.xMax,r.yMin+cut),new Vector2(r.xMax,r.yMax-cut),new Vector2(r.xMax-cut,r.yMax),new Vector2(r.xMin+cut,r.yMax),new Vector2(r.xMin,r.yMax-cut),new Vector2(r.xMin,r.yMin+cut)};
            Color edge=danger?new Color(.57f,.30f,.22f):new Color(.64f,.54f,.35f);edge*=color;
            Color fill=danger?new Color(.25f,.105f,.075f,.94f):secondary?new Color(.89f,.87f,.81f,.96f):new Color(.10f,.17f,.14f,.97f);fill*=color;
            vh.AddVert(r.center,fill,Vector2.zero);
            for(int i=0;i<8;i++){var inner=r.center+(outer[i]-r.center)*new Vector2((r.width-3)/r.width,(r.height-3)/r.height);var shade=fill;shade.r+=inner.y>r.center.y?.02f:0;shade.g+=inner.y>r.center.y?.025f:0;vh.AddVert(inner,shade,Vector2.zero);}
            for(int i=0;i<8;i++)vh.AddTriangle(0,1+i,1+(i+1)%8);
            for(int i=0;i<8;i++)vh.AddVert(outer[i],edge,Vector2.zero);
            for(int i=0;i<8;i++){int n=(i+1)%8;vh.AddTriangle(i+1,i+9,n+9);vh.AddTriangle(i+1,n+9,n+1);}
        }
    }
}
