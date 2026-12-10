using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler
{
    // Resolution-independent authored line icons; no font-symbol dependencies.
    public sealed class ArchiveHudGlyph:MaskableGraphic
    {
        public string kind;public bool disc,selected;public float cooldown,amplitude=1;
        Vector2 center;float scale;VertexHelper mesh;Color tint;
        void Line(Vector2 a,Vector2 b,float width=1.5f){a=center+a*scale;b=center+b*scale;Vector2 n=(b-a).normalized; n=new Vector2(-n.y,n.x)*width*.5f;int v=mesh.currentVertCount;mesh.AddVert(a-n,tint,Vector2.zero);mesh.AddVert(a+n,tint,Vector2.zero);mesh.AddVert(b+n,tint,Vector2.zero);mesh.AddVert(b-n,tint,Vector2.zero);mesh.AddTriangle(v,v+1,v+2);mesh.AddTriangle(v,v+2,v+3);}
        void Ring(float radius,float start=0,float end=360,float width=1.2f){for(float a=start;a<end;a+=5){float b=Mathf.Min(end,a+5);Line(new Vector2(Mathf.Cos(a*Mathf.Deg2Rad),Mathf.Sin(a*Mathf.Deg2Rad))*radius,new Vector2(Mathf.Cos(b*Mathf.Deg2Rad),Mathf.Sin(b*Mathf.Deg2Rad))*radius,width);}}
        void Path(params Vector2[] points){for(int i=1;i<points.Length;i++)Line(points[i-1],points[i]);}
        Vector2 P(float x,float y)=>new Vector2(x,y);
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            mesh=vh;vh.Clear();center=rectTransform.rect.center;scale=Mathf.Min(rectTransform.rect.width,rectTransform.rect.height)/100;tint=color;
            if(disc){int v=vh.currentVertCount;vh.AddVert(center,new Color(.025f,.04f,.03f,.66f),Vector2.zero);for(int i=0;i<=72;i++){float a=i*5*Mathf.Deg2Rad;vh.AddVert(center+P(Mathf.Cos(a),Mathf.Sin(a))*48*scale,new Color(.025f,.04f,.03f,.66f),Vector2.zero);if(i>0)vh.AddTriangle(v,v+i,v+i+1);}tint=selected?new Color(.95f,.78f,.44f):new Color(color.r,color.g,color.b,.63f);Ring(48);Ring(44,20,340,.65f);if(cooldown>0){tint=new Color(.7f,.62f,.42f,.8f);Ring(46,90,90+Mathf.Clamp01(cooldown)*360,4);}tint=color;}
            switch(kind)
            {
                case "search":Ring(23,0,360,2);Line(P(17,-17),P(36,-36),3);break;
                case "shield":Path(P(0,35),P(29,23),P(24,-9),P(0,-34),P(-24,-9),P(-29,23),P(0,35));Line(P(0,22),P(0,-17));Line(P(-14,7),P(14,7));break;
                case "wave":float stretch=rectTransform.rect.width/Mathf.Max(1,rectTransform.rect.height);for(int i=-5;i<=5;i++){float h=2+23*amplitude*Mathf.Exp(-i*i*.20f)*(.65f+.35f*Mathf.Cos(i*2));Line(P(i*6*stretch,-h),P(i*6*stretch,h),2);}Line(P(-40*stretch,0),P(40*stretch,0));break;
                case "cassette":tint=selected?new Color(.94f,.76f,.43f):color;Path(P(-41,-29),P(-41,29),P(41,29),P(41,-29),P(-41,-29));Path(P(-34,-21),P(-34,21),P(34,21),P(34,-21),P(-34,-21));Path(P(-22,-12),P(-16,0),P(16,0),P(22,-12),P(-22,-12));Line(P(-24,10),P(24,10));break;
                case "pause":Line(P(-13,-25),P(-13,25),5);Line(P(13,-25),P(13,25),5);break;
                case "bag":Path(P(-29,-32),P(-29,24),P(29,24),P(29,-32),P(-29,-32));Path(P(-12,24),P(-12,37),P(12,37),P(12,24));Line(P(-15,20),P(-15,-29));Line(P(15,20),P(15,-29));break;
                case "map":Path(P(0,-12),P(-19,14),P(-16,30),P(0,40),P(16,30),P(19,14),P(0,-12));Path(P(-24,1),P(-39,-33),P(39,-33),P(24,1));break;
                case "player":Path(P(0,37),P(-24,-27),P(0,-11),P(24,-27),P(0,37));break;
                case "reticle":Ring(45,0,360,1);Ring(4,0,360,2);break;
                case "record":tint=new Color(.80f,.26f,.19f);Ring(12,0,360,9);break;
                case "joystick":tint=new Color(.8f,.81f,.71f,.3f);Ring(38,0,360,.6f);break;
                case "knob":tint=new Color(.85f,.83f,.73f,.7f);Ring(44,0,360,4);break;
                case "hand":Path(P(-19,-26),P(-29,0),P(-22,6),P(-14,-6),P(-14,24),P(-7,26),P(-7,4),P(-3,32),P(4,32),P(4,6),P(9,29),P(16,26),P(16,4),P(22,20),P(27,16),P(24,-15),P(14,-28),P(-19,-26));break;
                case "decoy":Path(P(-26,-9),P(-14,-9),P(5,-26),P(5,26),P(-14,9),P(-26,9),P(-26,-9));Line(P(16,-17),P(23,-8));Line(P(23,-8),P(23,8));Line(P(23,8),P(16,17));break;
                case "cloak":Path(P(-26,-28),P(-21,5),P(-13,13),P(-10,28),P(0,34),P(10,28),P(13,13),P(21,5),P(26,-28));Line(P(-26,-28),P(26,-28));break;
                case "portrait":Path(P(-25,-32),P(-21,-17),P(-5,-9),P(-5,1),P(-13,12),P(-12,27),P(0,35),P(14,29),P(17,11),P(23,5),P(16,1),P(13,-10),P(4,-12),P(12,-20),P(25,-32));break;
                case "jump":Path(P(-29,-25),P(-5,1),P(11,-4),P(29,-19));Path(P(-5,1),P(8,19),P(25,26));Path(P(8,19),P(-12,23),P(-27,9));Line(P(8,24),P(12,31),5);break;
                case "shoe":Path(P(-31,-21),P(28,-21),P(32,-13),P(12,-4),P(3,24),P(-17,21),P(-13,-1),P(-31,-14),P(-31,-21));Line(P(-10,4),P(8,7));break;
                case "settings":Ring(27,0,360,2);Ring(9,0,360,3);for(int i=0;i<8;i++){float a=i*Mathf.PI/4;Line(P(Mathf.Cos(a)*29,Mathf.Sin(a)*29),P(Mathf.Cos(a)*38,Mathf.Sin(a)*38),3);}break;
                case "door":Path(P(-25,-34),P(25,-34),P(25,34),P(-25,34),P(-25,-34));Line(P(-25,10),P(12,10));Line(P(12,10),P(12,34));Line(P(12,10),P(27,10));break;
            }
        }
    }
}
