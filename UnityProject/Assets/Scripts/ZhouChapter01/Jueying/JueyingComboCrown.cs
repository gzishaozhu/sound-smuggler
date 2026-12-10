using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    void EmitComboCrown(Vector3 fist)
    {
        var right=cam.transform.right;
        var up=cam.transform.up;
        var front=CameraNormal(fist);
        var center=fist+right*.045f+front*.045f;
        var echo=center-right*.17f-up*.058f;
        var hot=new Color(2.1f,1.24f,.81f,.92f);
        var glass=new Color(1.31f,.26f,.32f,.81f);
        var dark=new Color(.87f,.28f,.35f,.39f);
        comboContactLight.transform.position=center;
        comboContactAt=Time.time;

        for(int i=0;i<5;i++)
            Ribbon(echo,front,.18f,.038f,i*1.16f,.59f,dark,.26f,.10f,18,1);

        for(int i=0;i<6;i++)
        {
            float angle=1.35f+i*.65f;
            var ray=right*Mathf.Cos(angle)+up*Mathf.Sin(angle);
            var point=echo+ray*.18f;
            CrystalShard(point,point+Vector3.Cross(front,ray)*(.053f+i*.007f),ray*.018f,
                new Color(.71f,.25f,.33f,.40f),.37f,ray*.09f);
        }

        ArtSprite(comboCrownArt,center-up*.035f,front,.87f,.74f,
            new Color(1.20f,1.07f,1.02f,1),.26f,.30f);

        for(int i=0;i<15;i++)
        {
            float a=i*2.39996f;
            var ray=right*Mathf.Cos(a)+up*Mathf.Sin(a);
            var tangent=Vector3.Cross(front,ray);
            float length=.076f+(i%5)*.040f;
            var origin=center+ray*(.11f+(i%4)*.052f);
            if(i%3==0&&Vector3.Dot(ray,right)>0)
                CrystalShard(origin,origin+ray*length,tangent*.015f,
                    i%4==0?hot:glass,.28f+(i%4)*.022f,ray*(.53f+i%5*.13f));
            Line(new[]{center+ray*.075f,center+ray*(.22f+length)},i%4==0?hot:Ember,
                .006f,.22f,ray*.58f);
        }
    }

    void CrystalShard(Vector3 root,Vector3 tip,Vector3 breadth,Color color,float life,Vector3 velocity)
    {
        var ridge=Vector3.Lerp(root,tip,.56f);
        var mesh=new Mesh{name="Resonant crystal facets"};
        mesh.vertices=new[]{root,ridge+breadth,tip,root,tip,ridge-breadth*.61f};
        mesh.uv=new[]{Vector2.zero,Vector2.right,Vector2.up,Vector2.zero,Vector2.right,Vector2.up};
        mesh.triangles=new[]{0,1,2,3,4,5};
        mesh.RecalculateBounds();
        var go=new GameObject("Resonant crystal shard");
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        var material=new Material(glow){color=color};
        material.SetFloat("_Mode",3);
        go.AddComponent<MeshRenderer>().sharedMaterial=material;
        flashes.Add(new Flash{go=go,mesh=mesh,material=material,color=color,since=Time.time,life=life,velocity=velocity});
    }
}
