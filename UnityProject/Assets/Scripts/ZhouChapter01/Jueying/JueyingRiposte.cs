using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    bool precisionParryEmitted;
    void UpdateRiposteAction(float elapsed)
    {
        if(elapsed<.22f||elapsed>1.24f)return;
        var forward=actor.transform.forward;
        var across=actor.transform.right;
        var up=Vector3.up;
        if(!precisionParryEmitted&&elapsed>=RiposteParryTime)
        {
            precisionParryEmitted=true;
            var palm=RiposteParryHand.position;
            var origin=palm+forward*.065f;
            var end=origin-across*.36f+up*.25f;
            var bow=up*.21f+across*.11f+forward*.035f;
            EtchedFlow37(origin-up*.14f,end,bow,.095f,.24f,Rose37,.11f);
            EtchedFlow37(origin-up*.11f,end+up*.018f,bow,.018f,.22f,Gold37,.12f);
            EtchedFlow37(origin-up*.075f,end-up*.048f,bow*.68f,.008f,.25f,Pearl37,.13f);
            ArtSprite(impactArt,origin,CameraNormal(origin),.21f,.22f,Gold37,.18f,.14f,fadeIn:.021f);
            var view=CameraNormal(origin);
            var fan=(end-origin).normalized;
            OrnateSprite38(ventCrystal38,origin+fan*.14f+view*.042f,fan,.45f,.35f,
                new Color(1.31f,1.06f,.93f,.88f),.30f,.16f,fan*.19f,.034f,
                Vector3.Dot(fan,cam.transform.right)<0);
            CrystalWake38(origin,fan,11,.25f,.79f);
            DirectionalSparks(origin,-across+up*.4f,10,.69f,Gold37);
        }
        if(!riposteDartFired&&elapsed>=RiposteReleaseTime)
        {
            riposteDartFired=true;
            var origin=RiposteLeadHand.position+forward*.075f;
            var drift=forward*.95f;
            var end=origin+forward*.94f+up*.065f;
            var view=CameraNormal(origin);
            OrnateSprite38(riposteCrystal38,origin+forward*.51f+view*.028f,forward,1.34f,.56f,
                new Color(1.26f,1.17f,1.06f,1.0f),.48f,.15f,drift,.029f,
                Vector3.Dot(forward,cam.transform.right)<0);
            CrystalWake38(origin,forward,24,.93f,1.35f);
            ArtSprite(impactArt,origin+forward*.52f,view,.64f,.23f,new Color(1.34f,.54f,.25f,.53f),
                .35f,.22f,velocity:drift,fadeIn:.028f);
            for(int side=-1;side<=1;side+=2)
            {
                var offset=across*(side*.022f);
                var bow=across*(side*.17f)+up*(side*.065f);
                EtchedFlow37(origin+offset,end,bow,.067f,.36f,Rose37,.14f,drift);
                EtchedFlow37(origin+offset,end,bow*1.07f,.013f,.35f,Gold37,.14f,drift);
            }
            EtchedFlow37(origin,end+forward*.11f,up*.023f,.038f,.32f,Pearl37,.13f,drift);
            ArtSprite(impactArt,origin,CameraNormal(origin),.23f,.20f,Gold37,.19f,.19f,fadeIn:.02f);
            var collar=origin+forward*.18f;
            Ribbon(collar,forward,.15f,.022f,0,6.28318f,Gold37,.23f,.75f);
            DirectionalSparks(origin,forward,15,1.06f,Gold37);
        }
    }
}
