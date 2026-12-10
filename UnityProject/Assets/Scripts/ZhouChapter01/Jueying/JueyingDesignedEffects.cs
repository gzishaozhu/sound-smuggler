using System.Collections;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    static readonly Color Garnet=new Color(.93f,.13f,.31f,.43f);
    static readonly Color Ember=new Color(1,.42f,.24f,.87f);
    static readonly Color Hot=new Color(1,.85f,.66f,.92f);
    static readonly Color JadeSmoke=new Color(.16f,.58f,.48f,.18f);

    Vector3 LeadingHand()
    {
        var f=actor.transform.forward;
        return Vector3.Dot(rightHand.position-leftHand.position,f)>=0?rightHand.position:leftHand.position;
    }
    Vector3 LeadingFoot()
    {
        var f=actor.transform.forward;
        return rightFoot.position.y>=leftFoot.position.y?rightFoot.position:leftFoot.position;
    }
    Vector3 StrikeAxis(Vector3 hand,Vector3 forward)
    {
        bool right=(rightHand.position-hand).sqrMagnitude<(leftHand.position-hand).sqrMagnitude;
        var elbow=anim.GetBoneTransform(right?HumanBodyBones.RightLowerArm:HumanBodyBones.LeftLowerArm);
        var limb=(hand-elbow.position).normalized;
        return (forward*.63f+limb*.37f).normalized;
    }
    void EmitDesigned()
    {
        var f=actor.transform.forward;var up=Vector3.up;
        
        var hand=LeadingHand();
        if(selected==Punch2&&finalStrikeSockets[Punch2])
        {
            var fingers=anim.GetBoneTransform(finalStrikeSockets[Punch2]==rightHand?
                HumanBodyBones.RightMiddleProximal:HumanBodyBones.LeftMiddleProximal);
            hand=fingers?fingers.position:finalStrikeSockets[Punch2].position;
        }
        var boot=selected==Kick1&&finalStrikeSockets[Kick1]?finalStrikeSockets[Kick1]:
            strikeSocket?strikeSocket:(rightFoot.position.y>=leftFoot.position.y?rightFoot:leftFoot);
        var foot=BootContact(boot);
        switch(selected)
        {
            case Punch1: EmitStrikingDart(hand,StrikeAxis(hand,f));break;
            case Punch2: EmitFinalContact(hand,StrikeAxis(hand,f),false);break;
            case Punch3: EmitLimbContact(hand,StrikeAxis(hand,f),.31f,7);break;
            case Kick1:
                EmitFinalContact(foot,(foot-boot.position+f*.12f).normalized,true);
                break;
            case Kick2: EmitStrikingCrescent(foot,f,true);break;
            case Guard: EmitCeladonGuard((guardPalm?guardPalm:leftHand).position);break;
            case Riposte: break;
            case Shoulder:
                var a=anim.GetBoneTransform(HumanBodyBones.LeftUpperArm).position+up*.085f;
                var b=anim.GetBoneTransform(HumanBodyBones.RightUpperArm).position+up*.085f;
                int side=Vector3.Dot(a-b,cam.transform.right)>0?1:-1;
                EmitShoulderFiligree(a,side);
                EmitShoulderFiligree(b,-side);
                break;
            case Vent: EmitCoolingVfx();break;
            case Melee: EmitSaberCrystal();break;
            case Ranged:
                var muzzle=projector.TransformPoint(new Vector3(0,.04f,.25f));
                var end=target.position+up*.71f-f*.057f;
                EmitPrecisionGun(muzzle,end);
                break;
        }
    }
    void EmitLimbContact(Vector3 socket,Vector3 axis,float size,int sparkCount)
    {
        var view=CameraNormal(socket);
        var center=socket+axis*.055f+view*.035f;
        float roll=Mathf.Atan2(Vector3.Dot(axis,cam.transform.up),Vector3.Dot(axis,cam.transform.right))*Mathf.Rad2Deg;
        ArtSprite(impactArt,center,view,size,size*.65f,
            new Color(1.46f,.98f,.65f,.92f),.19f,.31f,roll:roll);
        DirectionalSparks(center,axis,sparkCount,.77f,Ember);
    }

    IEnumerator ProjectorImpact(Vector3 p,Vector3 aim,float generation,float flight)
    {
        yield return new WaitForSeconds(flight);
        if(selected!=Ranged||muted||generation!=started)yield break;
        var view=CameraNormal(p);var wavePlane=(aim*.52f+view*.48f).normalized;ArtSprite(sonicArt,p+view*.15f,wavePlane,1.19f,1.19f,new Color(.62f,1.18f,1.1f,1f),.62f,.53f);
        Pulse(p,aim,.19f,Aqua,.47f,1.25f);Pulse(p+aim*.025f,aim,.13f,Gold,.25f,1.10f);
        ArtSprite(impactArt,p+view*.31f,view,.36f,.27f,new Color(.06f,1.17f,1.38f,1f),.35f,.12f);
        DirectionalSparks(p,-aim,14,.51f,Aqua);
        Line(new[]{p-aim*.38f,p-aim*.21f,p},new Color(.39f,1.08f,1.16f,.83f),.054f,.18f,Vector3.zero);
    }
    void PunchPulse(Vector3 p,Vector3 f,float radius,bool sharp)
    {
        ArtSprite(impactArt,p+f*.10f,CameraNormal(p),radius*4.4f,radius*2.8f,new Color(1,.91f,.85f,.92f),.25f,.32f);
        Pulse(p+f*.045f,f,radius,Ember,.30f,.54f);
        Pulse(p+f*.055f,f,radius*.88f,Hot,.15f,.26f);
        if(sharp)Line(new[]{p,p+f*.22f,p+f*.39f},Hot,.030f,.15f,f*.16f);
        DirectionalSparks(p,f,sharp?9:13,.53f,Ember);
    }
    void DirectionalSparks(Vector3 p,Vector3 f,int count,float speed,Color tint)
    {
        for(int i=0;i<count;i++)
        {
            var d=(f*.62f+UnityEngine.Random.onUnitSphere*.75f).normalized;
            float size=.04f+.014f*(i%5);
            Line(new[]{p+d*.06f,p+d*(.06f+size)},i%4==0?Hot:tint,.009f+.003f*(i%3),.17f+.035f*(i%5),d*(speed+.07f*(i%5)));
        }
    }
    static Vector3 Radial(Vector3 axis,float angle)
    {
        var u=Vector3.Cross(axis,Mathf.Abs(Vector3.Dot(axis,Vector3.up))>.9f?Vector3.forward:Vector3.up).normalized;
        var v=Vector3.Cross(axis,u).normalized;
        return u*Mathf.Cos(angle)+v*Mathf.Sin(angle);
    }
    void Sweep(Vector3 p,Vector3 axis,float radius,float angle,float width,float life,float start,bool warm=false,float roll=-13)
    {
        ArtSprite(arcArt,p+actor.transform.forward*.24f,CameraNormal(p),radius*2.3f,radius*1.07f,warm?new Color(1.4f,.94f,.55f,1f):new Color(1.13f,.90f,.86f,.78f),life,.11f,warm?3:roll,warm?1:0);
        Ribbon(p,axis,radius,width,start,angle,warm?new Color(1,.53f,.28f,.45f):Garnet,life,mode:1);
        Ribbon(p,axis,radius+width*.43f,.021f,start+.06f,angle*.94f,Hot,life*.72f);
        Ribbon(p+axis*.037f,axis,radius-width*.55f,.038f,start-.15f,angle*.83f,Ember,life*.83f);
        Ribbon(p-axis*.024f,axis,radius-width*.26f,width*.68f,start-.16f,angle*.96f,new Color(.65f,.04f,.19f,.35f),life*1.15f,mode:1);
        Ribbon(p+axis*.026f,axis,radius+width*.26f,.009f,start+.22f,angle*.69f,new Color(1,.61f,.42f,.55f),life*.9f);
    }
    void Pulse(Vector3 p,Vector3 axis,float radius,Color color,float life,float expand)
    {
        Ribbon(p,axis,radius,.025f,0,Mathf.PI*2,color,life,expand);
    }
    void Shield(Vector3 p,Vector3 axis,bool broken)
    {
        if(!broken)ArtSprite(jadeArt,p,axis,1.19f,1.19f,new Color(.86f,1,.95f,.84f),.82f,.04f);
        const float start=.42f, span=5.52f, radius=.51f;
        float duration=broken?.42f:.82f;
        for(int i=0;i<4;i++)
        {
            float s=start+i*(span/4f);
            var c=p+(broken?Radial(axis,s+.6f)*.18f:Vector3.zero);
            Ribbon(c,axis,radius,.087f,s,span/4f-.085f,broken?Aqua:JadeSmoke,duration);
            Ribbon(c,axis,radius+.033f,.016f,s,span/4f-.085f,Gold,duration);
            if(broken){
                for(int n=0;n<4;n++){var ray=Radial(axis,s+n*.27f);var point=c+ray*(radius+.05f);Line(new[]{point,point+ray*.11f+axis*.065f},new Color(.60f,.83f,.63f,.72f),.025f,duration,ray*.32f-axis*.16f);}
            }else{
                Ribbon(c,axis,.26f,.47f,s,span/4f-.042f,new Color(.28f,.76f,.63f,.48f),duration*.96f,mode:2);
                Ribbon(c+axis*.009f,axis,.45f,.023f,s,span/4f-.089f,new Color(.42f,.82f,.69f,.52f),duration);
                Ribbon(c,axis,.49f,.070f,s+.56f,.24f,new Color(.91f,.51f,.32f,.68f),duration,mode:1);
            }
        }
        if(!broken){ArtSprite(sonicArt,p+axis*.33f,axis,1.48f,1.48f,new Color(.51f,.84f,.78f,.45f),.65f,.24f);Pulse(p+axis*.06f,axis,.32f,Aqua,.57f,.76f);Ribbon(p+axis*.09f,axis,.46f,.12f,start,span,JadeSmoke,.62f,.35f);}
    }
    void Seal(Vector3 p,Vector3 f)
    {
        var n=CameraNormal(p);ArtSprite(sealArt,p+n*.083f,n,.31f,.26f,new Color(1.27f,.96f,.64f,1f),.63f,.23f);
        Pulse(p+n*.033f,f,.097f,Gold,.61f,.39f);
        Ribbon(p+f*.014f,f,.074f,.019f,Mathf.PI/4,Mathf.PI*2,Hot,.47f,0,4);
    }
    void Ribbon(Vector3 p,Vector3 axis,float radius,float width,float start,float span,Color color,float life,float expand=0,int segments=72,int mode=0)
    {
        var mesh=new Mesh{name="Jueying VFX ribbon"};
        var verts=new Vector3[(segments+1)*2];var uv=new Vector2[verts.Length];var triangles=new int[segments*6];
        for(int i=0;i<=segments;i++)
        {
            float t=(float)i/segments;
            float taper=span>6.26f?1f:Mathf.Pow(Mathf.Max(.09f,Mathf.Sin(Mathf.PI*t)),.62f);
            var d=Radial(axis,start+span*t);
            verts[2*i]=p+d*(radius-width*taper*.5f);verts[2*i+1]=p+d*(radius+width*taper*.5f);
            uv[2*i]=new Vector2(t,0);uv[2*i+1]=new Vector2(t,1);
            if(i==segments)continue;
            int j=2*i,k=6*i;
            triangles[k]=j;triangles[k+1]=j+1;triangles[k+2]=j+2;
            triangles[k+3]=j+1;triangles[k+4]=j+3;triangles[k+5]=j+2;
        }
        mesh.vertices=verts;mesh.uv=uv;mesh.triangles=triangles;mesh.RecalculateBounds();
        var go=new GameObject("Jueying design ribbon");
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        var mat=new Material(glow){color=color};mat.SetFloat("_Mode",mode);
        go.AddComponent<MeshRenderer>().sharedMaterial=mat;
        flashes.Add(new Flash{go=go,mesh=mesh,material=mat,color=color,since=Time.time,life=life,pivot=p,expand=expand});
    }
}










