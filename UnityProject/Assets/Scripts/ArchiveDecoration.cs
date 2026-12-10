using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler
{
    public sealed class ArchiveDecoration:MaskableGraphic
    {
        public bool stamp;
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();var r=rectTransform.rect;
            if(stamp)
            {
                for(int ring=0;ring<2;ring++)for(int i=0;i<96;i++)
                {
                    float a=i*Mathf.PI*2/96,b=(i+1)*Mathf.PI*2/96,rad=r.width*(ring==0?.46f:.36f);
                    Vector2 center=r.center;
                    Quad(vh,center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*rad,center+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*rad,center+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*(rad-1.6f),center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*(rad-1.6f));
                }
            }
            else
            {
                // Uneven ink edges, vector geometry stays crisp at any resolution.
                for(int i=0;i<60;i++)
                {
                    float x=r.xMin+r.width*i/60,x2=r.xMin+r.width*(i+1)/60;
                    float edge=Mathf.Max(0,1-Mathf.Min(i,60-i)/5f),edge2=Mathf.Max(0,1-Mathf.Min(i+1,59-i)/5f);
                    float y=2+Mathf.Abs(Mathf.Sin(i*7.19f))*2+edge*edge*r.height*.43f,y2=2+Mathf.Abs(Mathf.Sin((i+1)*7.19f))*2+edge2*edge2*r.height*.43f;
                    Quad(vh,new Vector2(x,r.yMin+y),new Vector2(x2,r.yMin+y2),new Vector2(x2,r.yMax-y2),new Vector2(x,r.yMax-y));
                }
            }
        }
        void Quad(VertexHelper h,Vector2 a,Vector2 b,Vector2 c,Vector2 d)
        {
            int n=h.currentVertCount;h.AddVert(a,color,Vector2.zero);h.AddVert(b,color,Vector2.zero);h.AddVert(c,color,Vector2.zero);h.AddVert(d,color,Vector2.zero);h.AddTriangle(n,n+1,n+2);h.AddTriangle(n,n+2,n+3);
        }
    }
    public sealed class ArchiveMenuHover:MonoBehaviour,IPointerEnterHandler,IPointerExitHandler,ISelectHandler,IDeselectHandler
    {
        public Graphic brush;public Text label;public Color normal;
        void Set(bool on){brush.enabled=on;label.color=on?new Color(.97f,.95f,.87f):normal;}
        public void OnPointerEnter(PointerEventData e){Set(true);}
        public void OnPointerExit(PointerEventData e){Set(EventSystem.current&&EventSystem.current.currentSelectedGameObject==gameObject);}
        public void OnSelect(BaseEventData e){Set(true);}
        public void OnDeselect(BaseEventData e){Set(false);}
    }
}
