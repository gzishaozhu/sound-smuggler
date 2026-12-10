using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    static readonly Color Rose37=new Color(1.18f,.24f,.31f,.82f);
    static readonly Color Gold37=new Color(1.45f,.89f,.51f,.93f);
    static readonly Color Pearl37=new Color(1.25f,1.07f,.86f,.90f);

    Texture2D ventCrystal38, riposteCrystal38;
    void LoadOrnate38()
    {
        ventCrystal38=Resources.Load<Texture2D>("Jueying_VentCrystal38");
        riposteCrystal38=Resources.Load<Texture2D>("Jueying_RiposteCrystal38");
        Debug.Log($"JUEYING_ORNATE38 vent={!!ventCrystal38} riposte={!!riposteCrystal38}");
    }

    void OrnateSprite38(Texture2D art,Vector3 center,Vector3 direction,float width,float height,Color tint,
        float life,float grow,Vector3 velocity,float fade,bool flipY=false)
    {
        var view=CameraNormal(center);
        var baseX=Vector3.Cross(view,Vector3.up).normalized;
        var aim=Vector3.ProjectOnPlane(direction,view).normalized;
        if(aim.sqrMagnitude<.01f)aim=baseX;
        var angle=Vector3.SignedAngle(baseX,flipY?-aim:aim,view);
        ArtSprite(art,center,view,width,height,tint,life,grow,angle,flipX:flipY,velocity:velocity,fadeIn:fade,respectAlpha:true);
    }

    void CrystalWake38(Vector3 origin,Vector3 axis,int count,float reach,float pace)
    {
        axis.Normalize();
        for(int i=0;i<count;i++)
        {
            float t=(i+.5f)/count;
            var radial=Radial(axis,i*2.399963f);
            var p=origin+axis*(.07f+t*reach*.70f)+radial*(.035f+(i%4)*.040f);
            var vel=(axis*.72f+radial*.45f)*pace*(.7f+t*.45f);
            float length=.027f+(i%5)*.023f;
            var tip=p+(axis+radial*.37f).normalized*length;
            var c=i%4==0?Gold37:new Color(.95f,.16f,.29f,.85f);
            CrystalShard(p,tip,Vector3.Cross(CameraNormal(p),axis)*length*.38f,c,.27f+t*.38f,vel);
            if(i%2==0)Line(new[]{p,tip},Pearl37,.006f,.29f+t*.25f,vel);
        }
    }
    void EtchedFlow37(Vector3 start,Vector3 end,Vector3 bow,float width,float life,Color color,float grow,Vector3 drift=default)
    {
        const int count=33;
        var pts=new Vector3[count];
        for(int i=0;i<count;i++)
        {
            float t=i/(count-1f);
            pts[i]=Vector3.Lerp(start,end,t)+bow*(4*t*(1-t));
        }
        Line(pts,color,width,life,drift);
        var f=flashes[flashes.Count-1];
        f.fadeIn=.04f; f.expand=grow; f.pivot=start;
    }
}
