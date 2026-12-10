using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    // Small real vector icons, not font glyphs; works independently of CJK fonts.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class ZH01HudGraphic : MaskableGraphic
    {
        public enum Shape { Player, Ring, Gate, Stairs, Wave, Diamond, Keycap }
        public Shape shape;
        public float[] samples;
        void Quad(VertexHelper vh, Vector2 a, Vector2 b, float width)
        {
            var n = (b - a).normalized; n = new Vector2(-n.y, n.x) * width * .5f;
            int k = vh.currentVertCount;
            vh.AddVert(a - n, color, Vector2.zero); vh.AddVert(a + n, color, Vector2.zero);
            vh.AddVert(b + n, color, Vector2.zero); vh.AddVert(b - n, color, Vector2.zero);
            vh.AddTriangle(k, k + 1, k + 2); vh.AddTriangle(k, k + 2, k + 3);
        }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float w = r.width, h = r.height;
            if(shape==Shape.Keycap)
            {
                float bevel=Mathf.Min(w,h)*.09f;
                var points=new[]{new Vector2(r.xMin+bevel,r.yMax-1),new Vector2(r.xMax-bevel,r.yMax-1),new Vector2(r.xMax-1,r.yMax-bevel),new Vector2(r.xMax-1,r.yMin+bevel),new Vector2(r.xMax-bevel,r.yMin+1),new Vector2(r.xMin+bevel,r.yMin+1),new Vector2(r.xMin+1,r.yMin+bevel),new Vector2(r.xMin+1,r.yMax-bevel)};
                for(int i=0;i<points.Length;i++)Quad(vh,points[i],points[(i+1)%points.Length],1.15f);
                return;
            }
            if(shape==Shape.Diamond)
            {
                var top=new Vector2(r.center.x,r.yMax);var right=new Vector2(r.xMax,r.center.y);var bottom=new Vector2(r.center.x,r.yMin);var left=new Vector2(r.xMin,r.center.y);
                Quad(vh,top,right,1.7f);Quad(vh,right,bottom,1.7f);Quad(vh,bottom,left,1.7f);Quad(vh,left,top,1.7f);return;
            }
            if (shape == Shape.Player)
            {
                vh.AddVert(new Vector2(r.center.x, r.yMax), color, Vector2.zero);
                vh.AddVert(new Vector2(r.xMin, r.yMin), color, Vector2.zero);
                vh.AddVert(new Vector2(r.center.x, r.yMin + h * .23f), color, Vector2.zero);
                vh.AddVert(new Vector2(r.xMax, r.yMin), color, Vector2.zero);
                vh.AddTriangle(0, 1, 2); vh.AddTriangle(0, 2, 3); return;
            }
            if (shape == Shape.Ring)
            {
                for (int i = 0; i < 32; i++)
                {
                    float a = i * Mathf.PI / 16, b = (i + 1) * Mathf.PI / 16;
                    Quad(vh, r.center + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * w * .38f, r.center + new Vector2(Mathf.Cos(b), Mathf.Sin(b)) * w * .38f, 2);
                }
                return;
            }
            if (shape == Shape.Wave)
            {
                if (samples == null || samples.Length < 2) return; // No fabricated ambient waveform.
                for (int i = 1; i < samples.Length; i++)
                    Quad(vh, new Vector2(r.xMin + (i - 1f) / (samples.Length - 1) * w, r.center.y + Mathf.Clamp(samples[i - 1], -1, 1) * h * .45f), new Vector2(r.xMin + (float)i / (samples.Length - 1) * w, r.center.y + Mathf.Clamp(samples[i], -1, 1) * h * .45f), 1.4f);
                return;
            }
            if (shape == Shape.Gate)
            {
                Quad(vh, new Vector2(r.xMin, r.yMax), new Vector2(r.xMax, r.yMax), 3);
                Quad(vh, new Vector2(r.xMin, r.yMax - h * .2f), new Vector2(r.xMax, r.yMax - h * .2f), 2);
                foreach (float x in new[] { r.xMin + w * .25f, r.xMax - w * .25f }) Quad(vh, new Vector2(x, r.yMin), new Vector2(x, r.yMax), 3);
            }
            else for (int i = 0; i < 4; i++) Quad(vh, new Vector2(r.xMin + i * w / 4, r.yMin + i * h / 4), new Vector2(r.xMin + (i + 1) * w / 4, r.yMin + i * h / 4), 2);
        }
        public void Refresh() { SetVerticesDirty(); }
    }
}
