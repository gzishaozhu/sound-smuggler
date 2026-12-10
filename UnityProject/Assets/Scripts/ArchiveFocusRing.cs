using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler
{
    // Small ivory focus mark; the ring only expands while a calibration is underway.
    public sealed class ArchiveFocusRing : MaskableGraphic
    {
        float progress;
        public float Progress
        {
            set { float next=Mathf.Clamp01(value);if(Mathf.Abs(next-progress)>.001f){progress=next;SetVerticesDirty();} }
        }
        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();Vector2 center=rectTransform.rect.center;
            Stroke(mesh,center+Vector2.left*2,center+Vector2.right*2,2,color);
            if(progress<=0)return;
            Color faint=color;faint.a*=.25f;
            for(int i=0;i<80;i++)
            {
                float a=Mathf.PI*.5f-i*Mathf.PI*2/80,b=Mathf.PI*.5f-(i+1)*Mathf.PI*2/80;
                Vector2 start=center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*23;
                Vector2 end=center+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*23;
                Stroke(mesh,start,end,2,i/80f<progress?color:faint);
            }
        }
        static void Stroke(VertexHelper mesh,Vector2 start,Vector2 end,float width,Color tint)
        {
            Vector2 normal=new Vector2(-(end-start).y,(end-start).x).normalized*width*.5f;int first=mesh.currentVertCount;
            mesh.AddVert(start-normal,tint,Vector2.zero);mesh.AddVert(start+normal,tint,Vector2.zero);
            mesh.AddVert(end+normal,tint,Vector2.zero);mesh.AddVert(end-normal,tint,Vector2.zero);
            mesh.AddTriangle(first,first+1,first+2);mesh.AddTriangle(first,first+2,first+3);
        }
    }
}
