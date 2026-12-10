using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Texture2D finalImpactArt;
    static readonly Color StrikeGold = new Color(1.65f, 1.08f, .63f, .96f);
    static readonly Color StrikeRose = new Color(1.35f, .36f, .37f, .88f);

    float StrikeScreenAngle(Vector3 axis)
    {
        return -Mathf.Atan2(Vector3.Dot(axis, cam.transform.up),
            Vector3.Dot(axis, cam.transform.right)) * Mathf.Rad2Deg;
    }

    void EmitStrikingDart(Vector3 fist, Vector3 axis)
    {
        var view = CameraNormal(fist);
        var tip = fist + axis * .13f + view * .055f;
        float roll = StrikeScreenAngle(axis);
        var screenAxis = Quaternion.AngleAxis(roll, view) * Vector3.Cross(view, Vector3.up).normalized;
        ArtSprite(goldDartArt, tip - screenAxis * .27f, view, .93f, .62f,
            new Color(1.41f, 1.13f, .85f, .96f), .24f, roll: roll, velocity: axis * .57f);
        ArtSprite(comboCrownArt, tip + view * .025f, view, .71f, .59f,
            new Color(1.32f,.78f,.62f,.92f),.23f,.18f,roll-16);
        ArtSprite(impactArt, tip, view, .32f, .23f, StrikeGold, .12f, .28f, roll);
        var plane=(axis+view*.48f).normalized;
        Ribbon(tip,plane,.20f,.021f,.35f,4.8f,StrikeGold,.22f,.55f);
        Ribbon(tip-axis*.08f,plane,.27f,.033f,1.2f,3.9f,StrikeRose,.28f,.35f,mode:1);
        for(int strand=0;strand<2;strand++)
        {
            var points=new Vector3[33];
            for(int i=0;i<points.Length;i++)
            {
                float u=i/(points.Length-1f);
                var radial=Radial(axis,u*Mathf.PI*3.1f+strand*Mathf.PI);
                points[i]=fist-axis*(.40f*(1-u))+radial*(.048f+.050f*u);
            }
            Line(points,strand==0?StrikeGold:StrikeRose,.014f,.19f,axis*.18f);
        }
        EmitStrikeShards(tip, axis, 14, .24f, .86f);
    }

    void EmitFinalContact(Vector3 contact, Vector3 axis, bool kick,float strength=1f)
    {
        var view = CameraNormal(contact);
        bool left = Vector3.Dot(axis,cam.transform.right) < 0;
        float direction = left ? -1 : 1;
        float slope = Mathf.Clamp(Vector3.Dot(axis,cam.transform.up),-.24f,.24f);
        float roll = -Mathf.Atan(slope)*Mathf.Rad2Deg*direction;
        var point = contact + axis*.025f + view*.035f;
        float width = (kick ? 1.03f : .81f)*strength;
        var artCenter=point+cam.transform.right*(direction*width*.075f);
        ArtSprite(finalImpactArt,artCenter,view,width,width*.67f,
            new Color(1.25f,1.05f,.94f,.98f),Mathf.Lerp(.10f,.22f,strength),.14f,roll,
            flipX:left,velocity:axis*.22f,fadeIn:.012f);
        ArtSprite(impactArt,point+view*.012f,view,.22f,.13f,
            StrikeGold,.085f,.20f,roll);
        EmitStrikeShards(point,axis,Mathf.RoundToInt((kick?16:12)*strength),(kick?.19f:.15f)*strength,.90f);
        for(int strand=0;strand<3;strand++)
        {
            var points=new Vector3[21];
            var tangent=Radial(axis,strand*2.094f);
            for(int i=0;i<points.Length;i++)
            {
                float u=i/(points.Length-1f);
                points[i]=point-axis*(.30f*(1-u))+
                    tangent*(Mathf.Sin(u*Mathf.PI)*.065f);
            }
            Line(points,strand==0?StrikeGold:StrikeRose,.009f,.13f,axis*.25f);
        }
        Debug.Log($"JUEYING_FINAL_EMIT {Names[selected]} time={Time.time-started:F3} point={contact:F3}");
    }

    void EmitStrikingCrescent(Vector3 contact, Vector3 forward, bool kick)
    {
        var view = CameraNormal(contact);
        var axis = strikeTravel.sqrMagnitude > .22f ? strikeTravel.normalized : forward;
        float lateral = Vector3.Dot(axis, cam.transform.right);
        if (Mathf.Abs(lateral) < .28f)
            lateral = Vector3.Dot(forward, cam.transform.right);
        bool facingLeft = lateral < 0;
        float direction = facingLeft ? -1f : 1f;
        float rise = Mathf.Clamp(Vector3.Dot(axis, cam.transform.up), -.24f, .24f);
        var screenAxis = (cam.transform.right * direction + cam.transform.up * rise).normalized;
        float roll = -Mathf.Atan(rise) * Mathf.Rad2Deg * direction;
        float width = kick ? 1.66f : 1.12f;
        float height = kick ? .89f : .70f;
        var center = contact - screenAxis * (width * .32f) + view * .085f;
        ArtSprite(kick ? turnKickArt : arcArt, center, view, width, height,
            new Color(1.48f, 1.14f, 1.08f, .98f), kick ? .31f : .20f, .14f, roll, flipX:facingLeft);
        ArtSprite(kick ? arcArt : turnKickArt, center - screenAxis * .12f - cam.transform.up * .10f,
            view, width * 1.10f, height * .72f, new Color(1.09f, .39f, .36f, .51f),
            kick ? .38f : .23f, .21f, roll - 7 * direction, flipX:facingLeft);
        if(kick)ArtSprite(impactArt, contact + view * .11f, view, .44f, .26f,
            StrikeGold, .15f, .28f, roll);
        EmitStrikeShards(contact + view * .055f, axis, kick ? 15 : 10, kick ? .25f : .18f, .97f);
    }

    void EmitStrikeShards(Vector3 point, Vector3 axis, int count, float radius, float speed)
    {
        var view = CameraNormal(point);
        for (int i = 0; i < count; i++)
        {
            var ray = Radial(view, i * 2.39996f);
            var direction = (axis * .48f + ray).normalized;
            float length = .045f + (i % 5) * .024f;
            var root = point + ray * radius * (.34f + .13f * (i % 4));
            var tint = i % 3 == 0 ? StrikeGold : StrikeRose;
            var velocity = direction * speed * (.70f + .12f * (i % 5));
            if (i % 2 == 0)
                CrystalShard(root, root + direction * length, Vector3.Cross(view,ray) * .014f,
                    tint, .23f + .022f * (i % 4), velocity);
            else
                Line(new[]{root, root + direction * length}, tint, .010f, .20f, velocity);
        }
    }
}
