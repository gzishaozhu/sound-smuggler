using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    void EmitTurningKick(Vector3 foot)
    {
        var view=CameraNormal(foot);
        var right=cam.transform.right;
        var up=cam.transform.up;
        var center=foot-right*.60f-up*.18f;
        ArtSprite(turnKickArt,center+view*.06f,view,2.07f,1.03f,
            new Color(1.11f,1.04f,1.02f,.92f),.49f,.11f,fadeIn:.066f);
        ArtSprite(impactArt,foot+view*.045f,view,.22f,.14f,
            new Color(1.33f,.91f,.60f,.61f),.23f,.16f);
        for(int i=0;i<4;i++)
        {
            var position=actor.transform.position+right*(.10f+i*.23f)+Vector3.up*(.13f+i*.016f);
            var tint=new Color(.84f,.56f,.33f,.47f-i*.048f);
            ArtSprite(Texture2D.whiteTexture,position,CameraNormal(position),.48f,.21f,
                tint,.47f+i*.04f,.38f,roll:-10,dust:true,velocity:right*.28f+up*.12f,fadeIn:.084f);
        }
        DirectionalSparks(foot,right,9,.71f,Ember);
    }

    void EmitShoulderFiligree(Vector3 socket,int side)
    {
        var left=anim.GetBoneTransform(HumanBodyBones.LeftUpperArm);
        var right=anim.GetBoneTransform(HumanBodyBones.RightUpperArm);
        var anchor=(socket-left.position).sqrMagnitude<(socket-right.position).sqrMagnitude?left:right;
        var view=CameraNormal(socket);var outward=cam.transform.right*side;
        int first=flashes.Count;
        ArtSprite(shoulderCrown35,socket+outward*.18f-cam.transform.up*.070f+view*.085f,
            view,.45f,.29f,new Color(1.20f,1.10f,1.04f,.86f),2.4f,.045f,
            roll:side*7,flipX:side<0,fadeIn:.22f,respectAlpha:true);
        ArtSprite(impactArt,socket+outward*.025f-cam.transform.up*.015f+view*.11f,
            view,.09f,.07f,new Color(1.55f,.84f,.51f,.55f),2.30f,.02f,fadeIn:.20f);
        for(int p=0;p<7;p++)
        {
            float u=p/6f;
            var position=socket+outward*(.08f+u*.20f)+cam.transform.up*(.015f+Mathf.Sin(u*2.4f)*.095f)+view*.10f;
            float size=.006f+.003f*(p%3);
            ArtSprite(impactArt,position,view,size,size*.8f,new Color(1.8f,1.12f,.70f,.72f),
                2.1f+p*.025f,.08f,velocity:cam.transform.up*.008f+outward*.008f,fadeIn:.20f+p*.018f);
        }
        for(int i=first;i<flashes.Count;i++)
        {
            flashes[i].anchor=anchor;flashes[i].anchorAt=anchor.position;flashes[i].hold=.60f;
        }
        Debug.Log("JUEYING_SHOULDER35 sculptedProjection="+!!shoulderCrown35);
    }
    Vector3 previousSwordTip;
    bool sampledSwordTip;

    void UpdateSwordTrail(float time)
    {
        UpdateSwordSilk(time);
    }

    void EmitSaberCrystal()
    {

        var tip=SwordEdgeTip;
        saberImpactPosition=tip;
        var view=CameraNormal(tip);
        var gold=new Color(1.65f,1.14f,.78f,.86f);
        ArtSprite(impactArt,tip,view,.19f,.14f,gold,.16f,.17f);
        DirectionalSparks(tip,SwordLeadingEdge,9,.82f,gold);
        var bevel=blade.TransformPoint(new Vector3(SwordEdgeOffset*LeadingEdgeSide,0,.06f));
        Line(new[]{bevel,tip},new Color(1.26f,.58f,.38f,.55f),.010f,.21f,Vector3.zero);
    }

    void EmitSaberEcho()
    {
        var shader=Resources.Load<Shader>("JueyingActionEcho");
        if(!shader)return;
        var renderers=actor.GetComponentsInChildren<SkinnedMeshRenderer>();
        for(int copy=1;copy<=2;copy++)
        {
            foreach(var source in renderers)
            {
                if(!source.enabled)continue;
                var mesh=new Mesh{name="Baked action echo"};
                source.BakeMesh(mesh,true);
                var go=new GameObject("Saber movement echo");
                var rotation=source.transform.rotation;
                var vertical=Quaternion.Inverse(rotation)*Vector3.up;
                float bottom=float.PositiveInfinity;
                float top=float.NegativeInfinity;
                foreach(var vertex in mesh.vertices)
                {
                    float height=Vector3.Dot(vertex,vertical);
                    bottom=Mathf.Min(bottom,height);
                    top=Mathf.Max(top,height);
                }
                var head=anim.GetBoneTransform(HumanBodyBones.Head);
                float ground=actor.transform.position.y+.02f;
                float poseHeight=head.position.y+.14f-ground;
                float scale=poseHeight/Mathf.Max(top-bottom,.001f);
                go.transform.SetPositionAndRotation(source.transform.position+cam.transform.right*(copy*.20f),rotation);
                go.transform.localScale=Vector3.one*scale;
                var position=go.transform.position;
                position.y=ground-bottom*scale;
                go.transform.position=position;

                go.AddComponent<MeshFilter>().sharedMesh=mesh;
                var tint=new Color(.75f,.38f,.34f,copy==1?.15f:.080f);
                var material=new Material(shader){color=tint};
                var renderer=go.AddComponent<MeshRenderer>();
                var materials=new Material[mesh.subMeshCount];
                for(int i=0;i<materials.Length;i++)materials[i]=material;
                renderer.sharedMaterials=materials;
                flashes.Add(new Flash{go=go,mesh=mesh,material=material,color=tint,
                    since=Time.time,life=.42f,velocity=cam.transform.right*.12f});
            }
        }
    }

    void EmitJabVfx(Vector3 fist,Vector3 forward)
    {
        var right=cam.transform.right;
        var up=cam.transform.up;
        var view=CameraNormal(fist);
        var core=fist+right*.10f+view*.05f;
        var roseGold=new Color(1.78f,.98f,.63f,.92f);
        CrystalShard(core-up*.11f,core+up*.11f,right*.047f,roseGold,.23f,right*.29f);
        Ribbon(core,(forward*.62f+view*.38f).normalized,.16f,.018f,0,6.283f,roseGold,.30f,.35f);
        ArtSprite(impactArt,core,view,.39f,.27f,new Color(1.43f,1.02f,.75f,.81f),.24f,.23f);
        DirectionalSparks(core,right,12,1.14f,Ember);
    }
}










