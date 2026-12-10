using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler
{
    // Rounded geometry, not a square image with an outline painted on top.
    public sealed class ArchiveRoundedImage:Image
    {
        public float radius=24;
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();Rect r=rectTransform.rect;float rad=Mathf.Min(radius,Mathf.Min(r.width,r.height)*.5f);
            vh.AddVert(r.center,color,new Vector2(.5f,.5f));
            for(int c=0;c<4;c++)for(int i=0;i<=12;i++)
            {
                float a=(c*90+i*7.5f)*Mathf.Deg2Rad;
                Vector2 center=new Vector2(c==0||c==3?r.xMax-rad:r.xMin+rad,c<2?r.yMax-rad:r.yMin+rad);
                Vector2 pt=center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*rad;
                vh.AddVert(pt,color,new Vector2((pt.x-r.xMin)/r.width,(pt.y-r.yMin)/r.height));
            }
            for(int i=1;i<=52;i++)vh.AddTriangle(0,i,i==52?1:i+1);
        }
    }
    public sealed class ArchiveCardHover:MonoBehaviour,UnityEngine.EventSystems.IPointerEnterHandler,UnityEngine.EventSystems.IPointerExitHandler
    {
        public RectTransform card;
        float target=1;
        public void OnPointerEnter(UnityEngine.EventSystems.PointerEventData e){target=1.02f;}
        public void OnPointerExit(UnityEngine.EventSystems.PointerEventData e){target=1;}
        void Update(){if(card)card.localScale=Vector3.Lerp(card.localScale,Vector3.one*target,Time.unscaledDeltaTime*12);}
    }
}
