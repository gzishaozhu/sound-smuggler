using System.Collections.Generic;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Texture2D swordSilkArt,gunPrecisionArt,riposteJadeArt;
    struct SwordTrailPoint { public Vector3 root,tip; public float time; }
    readonly List<SwordTrailPoint> swordTrailPoints=new List<SwordTrailPoint>();
    GameObject swordTrailObject;
    Mesh swordTrailMesh;
    Material swordTrailMaterial;

    void LoadPrecisionVfx()
    {
        swordSilkArt=Resources.Load<Texture2D>("Jueying_SwordSilk20");
        gunPrecisionArt=Resources.Load<Texture2D>("Jueying_GunPrecision20");
        riposteJadeArt=Resources.Load<Texture2D>("Jueying_RiposteJade20");
        Debug.Log($"JUEYING_PRECISION_ART sword={!!swordSilkArt} gun={!!gunPrecisionArt} riposte={!!riposteJadeArt}");
    }

    void ResetSwordSilk()
    {
        swordTrailPoints.Clear();
        if(swordTrailObject)Destroy(swordTrailObject);
        if(swordTrailMesh)Destroy(swordTrailMesh);
        if(swordTrailMaterial)Destroy(swordTrailMaterial);
    }

    void UpdateSwordSilk(float elapsed)
    {
        if(selected!=Melee||muted||!swordSilkArt)return;
        float phase=elapsed*SwordTempo;
        float end=swordCut==SwordCut.Spin?.88f:.76f;
        float duration=swordCut==SwordCut.Spin?.20f:.15f;
        if(phase>=.43f&&phase<=end)
        {
            var tip=SwordEdgeTip;
            swordTrailPoints.Add(new SwordTrailPoint {
                root=tip-blade.forward*(swordCut==SwordCut.Vertical?.53f:.46f),
                tip=tip+blade.forward*.075f,time=Time.time
            });
        }
        swordTrailPoints.RemoveAll(point=>Time.time-point.time>duration);
        if(swordTrailPoints.Count<2)
        {
            if(swordTrailObject)swordTrailObject.SetActive(false);
            return;
        }
        if(!swordTrailObject)
        {
            swordTrailObject=new GameObject("Jueying sampled blade silk");
            swordTrailMesh=new Mesh {name="Actual sword sweep"};
            swordTrailMaterial=new Material(spriteShader) {mainTexture=swordSilkArt};
            swordTrailObject.AddComponent<MeshFilter>().sharedMesh=swordTrailMesh;
            swordTrailObject.AddComponent<MeshRenderer>().sharedMaterial=swordTrailMaterial;
        }
        swordTrailObject.SetActive(true);
        // Resample the path so the bright outer edge is a smooth curve at 30 fps.
        var smoothPath=new List<Vector3>();
        for(int j=0;j<swordTrailPoints.Count-1;j++)
        {
            Vector3 a=swordTrailPoints[Mathf.Max(0,j-1)].tip;
            Vector3 b=swordTrailPoints[j].tip;
            Vector3 c=swordTrailPoints[j+1].tip;
            Vector3 d=swordTrailPoints[Mathf.Min(swordTrailPoints.Count-1,j+2)].tip;
            for(int step=0;step<5;step++)
            {
                float t=step/5f,t2=t*t,t3=t2*t;
                smoothPath.Add(.5f*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t2+(-a+3*b-3*c+d)*t3));
            }
        }
        smoothPath.Add(swordTrailPoints[swordTrailPoints.Count-1].tip);
        int count=smoothPath.Count;
        var vertices=new Vector3[count*2];
        var uv=new Vector2[count*2];
        var indices=new int[(count-1)*6];
        for(int i=0;i<count;i++)
        {
            var point=smoothPath[i];
            float progress=i/(count-1f);
            // Give the real blade path a readable camera-facing cross section.
            // A flat horizontal fan becomes nearly invisible from the review camera.
            Vector3 tangent=smoothPath[Mathf.Min(count-1,i+1)]-
                smoothPath[Mathf.Max(0,i-1)];
            Vector3 side=Vector3.Cross(tangent.normalized,CameraNormal(point)).normalized;
            if(side.sqrMagnitude<.1f)side=cam.transform.up;
            float breadth=(swordCut==SwordCut.Spin?.22f:.17f)*Mathf.Sin(progress*Mathf.PI*.82f+.22f);
            vertices[i*2]=point-side*breadth;
            vertices[i*2+1]=point+side*breadth;
            uv[i*2]=new Vector2(progress,.405f);
            uv[i*2+1]=new Vector2(progress,.595f);
            if(i==count-1)continue;
            int n=i*6,v=i*2;
            indices[n]=v;indices[n+1]=v+1;indices[n+2]=v+2;
            indices[n+3]=v+1;indices[n+4]=v+3;indices[n+5]=v+2;
        }
        swordTrailMesh.Clear();
        swordTrailMesh.vertices=vertices;
        swordTrailMesh.uv=uv;
        swordTrailMesh.triangles=indices;
        swordTrailMesh.RecalculateBounds();
        float fade=1-Mathf.Clamp01((phase-end)/(.15f*SwordTempo));
        var tint=swordCut==SwordCut.Backhand?new Color(.78f,1.05f,1.04f,.90f*fade):
            swordCut==SwordCut.Spin?new Color(1.13f,.92f,.83f,.91f*fade):
            new Color(1.08f,1.01f,.96f,.94f*fade);
        tint.r*=1.85f;tint.g*=1.85f;tint.b*=1.85f;
        swordTrailMaterial.color=tint;
        if(phase<end&&sampledSwordTip)
            Line(new[]{previousSwordTip,SwordEdgeTip},new Color(1.38f,.96f,.63f,.58f),.012f,.10f,Vector3.zero);
        previousSwordTip=SwordEdgeTip;
        sampledSwordTip=true;
    }

    void PrecisionAtlas(Texture2D art,Vector3 center,Vector3 normal,float width,float height,
        Color tint,float life,Vector4 rect,float roll=0,float expand=.12f,Vector3 velocity=default)
    {
        if(!art)return;
        ArtSprite(art,center,normal,width,height,tint,life,expand,roll:roll,velocity:velocity,fadeIn:.018f);
        flashes[flashes.Count-1].material.SetVector("_UVRect",rect);
    }

    void EmitPrecisionGun(Vector3 muzzle,Vector3 end)
    {
        var aim=(end-muzzle).normalized;
        var view=CameraNormal(muzzle);
        var screen=new Vector2(Vector3.Dot(aim,cam.transform.right),Vector3.Dot(aim,cam.transform.up));
        float roll=Mathf.Atan2(screen.y,screen.x)*Mathf.Rad2Deg;
        PrecisionAtlas(gunPrecisionArt,muzzle+aim*.17f,view,.64f,.40f,
            new Color(1.06f,1.12f,1.10f,.93f),.14f,new Vector4(0,0,.5f,1),roll);
        ArtSprite(impactArt,muzzle,view,.14f,.09f,new Color(1.3f,1.15f,.90f,.75f),.075f);
        DirectionalSparks(muzzle,aim,7,.56f,new Color(.55f,1f,.91f,.72f));
        float flight=.18f;
        var velocity=(end-muzzle)/flight;
        Line(new[]{muzzle-aim*.18f,muzzle,muzzle+aim*.08f},
            new Color(.45f,1.20f,1.11f,.90f),.032f,flight,velocity);
        Line(new[]{muzzle-aim*.10f,muzzle+aim*.04f},
            new Color(1.28f,1.12f,.76f,.90f),.011f,flight,velocity);
        StartCoroutine(PrecisionGunImpact(end,aim,started,flight));
    }

    System.Collections.IEnumerator PrecisionGunImpact(Vector3 point,Vector3 aim,float generation,float flight)
    {
        yield return new WaitForSeconds(flight);
        if(selected!=Ranged||muted||generation!=started)yield break;
        var view=CameraNormal(point);
        PrecisionAtlas(gunPrecisionArt,point+view*.32f,view,.94f,.94f,
            new Color(.92f,1.1f,1.06f,.98f),.36f,new Vector4(.5f,0,.5f,1),expand:.24f);
        DirectionalSparks(point,-aim,14,.83f,new Color(.55f,.98f,.83f,.8f));
        ArtSprite(impactArt,point+view*.34f,view,.20f,.15f,
            new Color(1.2f,1.07f,.82f,.8f),.12f,.14f);
    }
}
