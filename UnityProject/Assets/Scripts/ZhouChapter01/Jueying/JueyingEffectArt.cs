using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Shader spriteShader;
    Texture2D shoulderSilk33;
    Texture2D shoulderCrown35;
    Texture2D impactArt,jadeArt,arcArt,sonicArt,sealArt,ventArt,comboCrownArt,coolingSilkArt,saberCrystalArt,goldDartArt,turnKickArt,riposteFlowArt;
    void LoadEffectArt()
    {
        spriteShader=Resources.Load<Shader>("JueyingArtSprite");
        shoulderSilk33=Resources.Load<Texture2D>("Jueying_ShoulderSilk33");
        shoulderCrown35=Resources.Load<Texture2D>("Jueying_ShoulderCrown35");
        LoadPrecisionVfx();
        LoadOrnate38();
        LoadCoolingArt();
        finalImpactArt=Resources.Load<Texture2D>("Jueying_FinalImpact26");
        Debug.Log($"JUEYING_FINAL_ART loaded={!!finalImpactArt}");
        riposteFlowArt=Resources.Load<Texture2D>("Jueying_RiposteFlow");
        goldDartArt=Resources.Load<Texture2D>("Jueying_GoldDart");
        turnKickArt=Resources.Load<Texture2D>("Jueying_TurnKick");
        Debug.Log($"JUEYING_ACTION_ART goldDart={!!goldDartArt} turnKick={!!turnKickArt}");
        coolingSilkArt=Resources.Load<Texture2D>("Jueying_CoolingSilk");
        saberCrystalArt=Resources.Load<Texture2D>("Jueying_SaberCrystal");
        comboCrownArt=Resources.Load<Texture2D>("Jueying_ComboCrownTex");
        impactArt=Resources.Load<Texture2D>("Jueying_ImpactTex");
        jadeArt=Resources.Load<Texture2D>("Jueying_JadeTex");
        arcArt=Resources.Load<Texture2D>("Jueying_ArcTex");
        sonicArt=Resources.Load<Texture2D>("Jueying_SonicTex");
        sealArt=Resources.Load<Texture2D>("Jueying_SealTex");ventArt=Resources.Load<Texture2D>("Jueying_VentTex");
        Debug.Log($"JUEYING_ART_READY impact={!!impactArt} jade={!!jadeArt} arc={!!arcArt} sonic={!!sonicArt} seal={!!sealArt} vent={!!ventArt}");
    }
    void ArtSprite(Texture2D texture,Vector3 center,Vector3 normal,float width,float height,Color color,float life,float expand=0,float roll=0,float mono=0,bool dust=false,bool flipX=false,Vector3 velocity=default,float fadeIn=0,bool respectAlpha=false)
    {
        if(!texture||!spriteShader)return;
        Vector3 right=Vector3.Cross(normal,Vector3.up).normalized;
        if(right.sqrMagnitude<.001f)right=Vector3.right;
        Vector3 up=Vector3.Cross(right,normal).normalized;
        var rotation=Quaternion.AngleAxis(roll,normal);
        right=rotation*right*width*.5f;
        up=rotation*up*height*.5f;
        var mesh=new Mesh{name="Jueying layered VFX texture"};
        mesh.vertices=new[]{center-right-up,center+right-up,center-right+up,center+right+up};
        mesh.uv=flipX?new[]{Vector2.right,Vector2.zero,Vector2.one,Vector2.up}:new[]{Vector2.zero,Vector2.right,Vector2.up,Vector2.one};
        mesh.triangles=new[]{0,1,2,2,1,3};
        mesh.RecalculateBounds();
        var go=new GameObject("Jueying layered design texture");
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        var m=new Material(spriteShader){mainTexture=texture,color=color};m.SetFloat("_Mono",mono);m.SetFloat("_Dust",dust?1:0);
        m.SetFloat("_RespectAlpha",respectAlpha?1:0);
        go.AddComponent<MeshRenderer>().sharedMaterial=m;
        flashes.Add(new Flash{go=go,mesh=mesh,material=m,color=color,since=Time.time,life=life,pivot=center,expand=expand,velocity=velocity,fadeIn=fadeIn});
    }
    Vector3 CameraNormal(Vector3 center)=>(cam.transform.position-center).normalized;
}




