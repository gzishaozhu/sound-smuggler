using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler
{
    public sealed class ArchiveTrackIcon:MaskableGraphic
    {
        bool selected;
        public bool Selected{set{if(selected!=value){selected=value;SetVerticesDirty();}}}
        protected override void OnPopulateMesh(VertexHelper h)
        {
            h.Clear();var r=rectTransform.rect;Vector2 center=r.center;float radius=r.width*.44f;
            Line(h,center+new Vector2(-28,-24),center+new Vector2(28,-24),selected?3:1);
            for(int i=-8;i<=8;i++){float height=(i==0?20:4+Mathf.Abs(Mathf.Sin(i*2.23f))*14)*(selected?1:.55f);Line(h,center+new Vector2(i*2.8f,-height/2),center+new Vector2(i*2.8f,height/2),1);}
        }
        void Line(VertexHelper h,Vector2 a,Vector2 b,float w)
        {
            Vector2 n=new Vector2(-(b-a).y,(b-a).x).normalized*w/2;int k=h.currentVertCount;
            var tint=color;tint.a*=selected?1:.55f;
            h.AddVert(a-n,tint,Vector2.zero);h.AddVert(a+n,tint,Vector2.zero);h.AddVert(b+n,tint,Vector2.zero);h.AddVert(b-n,tint,Vector2.zero);h.AddTriangle(k,k+1,k+2);h.AddTriangle(k,k+2,k+3);
        }
    }
}
