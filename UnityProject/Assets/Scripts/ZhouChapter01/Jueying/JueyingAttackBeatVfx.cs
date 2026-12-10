using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    string EmitDistinctBeat(Vector3 point,Vector3 axis,bool kick,int beat)
    {
        if(kick)
        {
            if(beat==0)
            {
                EmitRoseKick(point,axis);
                return "RoseShock";
            }
            EmitShatteringKick(point,axis);
            return "CrystalShatter";
        }
        switch(beat)
        {
            case 0:
                EmitPiercingHook(point,axis);
                return "GoldPierce";
            case 1:
                EmitRisingHook(point,axis);
                return "CrimsonCrescent";
            default:
                EmitFinalContact(point,axis,false);
                return "CrimsonFeathers";
        }
    }

    void EmitPiercingHook(Vector3 contact,Vector3 axis)
    {
        var view=CameraNormal(contact);
        float roll=StrikeScreenAngle(axis);
        var screenAxis=Quaternion.AngleAxis(roll,view)*Vector3.Cross(view,Vector3.up).normalized;
        var point=contact+view*.04f;
        ArtSprite(goldDartArt,point-screenAxis*.18f,view,.58f,.34f,
            new Color(1.45f,1.10f,.70f,.97f),.17f,.08f,roll,velocity:axis*.38f);
        ArtSprite(impactArt,point,view,.20f,.12f,StrikeGold,.085f,.12f,roll);
        for(int i=0;i<5;i++)
        {
            var offset=Radial(axis,i*1.256f)*.055f;
            Line(new[]{point-axis*.23f+offset,point+axis*.06f+offset},
                StrikeGold,.008f,.12f,axis*.45f);
        }
        EmitStrikeShards(point,axis,6,.12f,.72f);
    }

    void EmitRisingHook(Vector3 contact,Vector3 axis)
    {
        var view=CameraNormal(contact);
        bool left=Vector3.Dot(axis,cam.transform.right)<0;
        var screen=cam.transform.right*(left?-1:1);
        var point=contact+view*.055f;
        float roll=left?28f:-28f;
        ArtSprite(turnKickArt,point-screen*.20f-cam.transform.up*.04f,view,.77f,.48f,
            new Color(1.50f,.62f,.56f,.97f),.23f,.13f,roll,
            flipX:left,velocity:cam.transform.up*.20f);
        ArtSprite(arcArt,point-screen*.17f-cam.transform.up*.075f,view,.63f,.28f,
            new Color(1.18f,.25f,.32f,.67f),.28f,.18f,roll+7,flipX:left);
        ArtSprite(impactArt,point,view,.23f,.16f,StrikeGold,.09f,.14f,roll);
        EmitStrikeShards(point,axis,9,.15f,.77f);
    }

    void EmitRoseKick(Vector3 contact,Vector3 axis)
    {
        var view=CameraNormal(contact);
        var point=contact+view*.04f;
        ArtSprite(sonicArt,point,view,.67f,.58f,
            new Color(1.50f,.72f,.55f,.96f),.26f,.55f,mono:1,velocity:axis*.12f);
        ArtSprite(impactArt,point+view*.02f,view,.28f,.16f,
            new Color(1.55f,1.08f,.76f,.87f),.10f,.22f,mono:1);
        for(int i=0;i<8;i++)
        {
            var ray=Radial(view,i*Mathf.PI*.25f);
            var root=point+ray*.13f;
            Line(new[]{root,root+ray*.065f},new Color(1.35f,.62f,.49f,.84f),
                .008f,.23f,ray*.34f+axis*.10f);
        }
    }

    void EmitShatteringKick(Vector3 contact,Vector3 axis)
    {
        var view=CameraNormal(contact);
        var point=contact+view*.055f;
        bool left=Vector3.Dot(axis,cam.transform.right)<0;
        var screen=cam.transform.right*(left?-1:1);
        ArtSprite(comboCrownArt,point-screen*.025f,view,.94f,.77f,
            new Color(1.50f,1.09f,.76f,.98f),.25f,.23f,flipX:left);
        ArtSprite(impactArt,point+view*.018f,view,.31f,.21f,StrikeGold,.10f,.24f);
        for(int i=0;i<5;i++)
        {
            float angle=Mathf.Lerp(-.95f,.95f,i/4f);
            var ray=(screen*Mathf.Cos(angle)+cam.transform.up*Mathf.Sin(angle)).normalized;
            var root=point+ray*.09f;
            var tangent=Vector3.Cross(view,ray);
            CrystalShard(root,root+ray*(.14f+.025f*(i%3)),tangent*.025f,
                i%2==0?StrikeGold:StrikeRose,.25f+i*.008f,ray*.75f);
        }
        EmitStrikeShards(point,axis,12,.21f,.94f);
    }
}
