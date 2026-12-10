using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    enum SwordCut { Horizontal, Vertical, Backhand, Spin }
    SwordCut swordCut = SwordCut.Vertical;
    static readonly string[] SwordCutLabels = { "Horizontal cut", "Vertical cut", "Backhand cut", "Spinning cut" };

    bool captureSwordCuts;
    Vector3 previousBladeCenterTip;
    Quaternion bladeGripRotation;
    bool swordGripBound;
    bool hasBladeCenterTip;
    float minimumEdgeAlignment;
    const float SwordPlaybackEnd = 1.42f;
    const float SwordTempo = 1.30f;
    int edgeSamples;
    const float SwordBladeLength = .64f;
    const float SwordEdgeOffset = .057f;

    float SwordImpactTime => (swordCut == SwordCut.Spin ? .73f :
        swordCut == SwordCut.Vertical ? SwordStrikeTime : .57f) / SwordTempo;
    float LeadingEdgeSide => swordCut == SwordCut.Horizontal ? -1f : 1f;
    Vector3 SwordLeadingEdge => blade.right * LeadingEdgeSide;

    // Both bevels are sharpened. The attack selects the leading edge through its pose.
    void CreateSwordBlade()
    {
        var mesh = new Mesh { name = "Double edge sword blockout" };
        var oppositeEdge = new Vector3(-SwordEdgeOffset,0,0);
        var ridgeTop = new Vector3(0,.016f,0);
        var edge = new Vector3(SwordEdgeOffset,0,0);
        var ridgeBottom = new Vector3(0,-.016f,0);
        var section = new[] {oppositeEdge,ridgeTop,edge,ridgeBottom};
        var vertices = new System.Collections.Generic.List<Vector3>();
        var body = new System.Collections.Generic.List<int>();
        var bevel = new System.Collections.Generic.List<int>();

        void Face(System.Collections.Generic.List<int> indices, Vector3 a, Vector3 b, Vector3 c)
        {
            int start = vertices.Count;
            vertices.Add(a);
            vertices.Add(b);
            vertices.Add(c);
            indices.Add(start);
            indices.Add(start+1);
            indices.Add(start+2);
        }

        for (int i=0;i<section.Length;i++)
        {
            int next=(i+1)%section.Length;
            var a=section[i]+Vector3.forward*.018f;
            var b=section[next]+Vector3.forward*.018f;
            var c=section[i]*.82f+Vector3.forward*.53f;
            var d=section[next]*.82f+Vector3.forward*.53f;
            var surface=bevel;
            Face(surface,a,c,b);
            Face(surface,b,c,d);
            Face(surface,c,new Vector3(0,0,SwordBladeLength),d);
        }
        for(int i=1;i<section.Length-1;i++)
            Face(body,section[0]+Vector3.forward*.018f,section[i]+Vector3.forward*.018f,section[i+1]+Vector3.forward*.018f);

        mesh.SetVertices(vertices);
        mesh.subMeshCount=2;
        mesh.SetTriangles(body,0);
        mesh.SetTriangles(bevel,1);
        mesh.RecalculateNormals();
        var part=PartRoot("Blade with bright cutting bevel",blade,Vector3.zero);
        part.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
        var edgeMaterial=Standard(new Color(.92f,.78f,.64f));
        edgeMaterial.SetFloat("_Glossiness",.74f);
        part.gameObject.AddComponent<MeshRenderer>().sharedMaterials=new[]{rose,edgeMaterial};
    }

    Vector3 SwordEdgeTip => blade.TransformPoint(new Vector3(0,0,SwordBladeLength));

    void BindSwordGrip()
    {
        if(!swordGripBound)
        {
            // Bind once against a shared neutral pose. Every cut animates the wrist and
            // the weapon keeps the same local grip throughout the clip.
            var neutralDirection = Quaternion.AngleAxis(12,Vector3.up) * motionForward;
            var neutralRight = Quaternion.AngleAxis(12,Vector3.up) * motionRight;
            neutralDirection = (neutralDirection*.777f+Vector3.up*.629f).normalized;
            var neutralUp = Vector3.Cross(neutralDirection,neutralRight);
            var neutralGrip = Quaternion.LookRotation(neutralDirection,neutralUp)
                * Quaternion.AngleAxis(-45f,Vector3.forward);
            bladeGripRotation=Quaternion.Inverse(rightHand.rotation)*neutralGrip;
            var fingers=anim.GetBoneTransform(HumanBodyBones.RightMiddleProximal);
            var palm=fingers?Vector3.Lerp(rightHand.position,fingers.position,.62f):rightHand.position;
            blade.SetParent(rightHand,true);
            blade.localRotation=bladeGripRotation;
            blade.localPosition=rightHand.InverseTransformPoint(palm+neutralDirection*.09f);
            swordGripBound=true;
        }
    }

    void OrientSword(float time)
    {
        var referenceUp = Vector3.Cross(swordDirection,swordReferenceRight);
        var weaponPose = Quaternion.LookRotation(swordDirection,referenceUp)
            * Quaternion.AngleAxis(swordCut == SwordCut.Vertical ? -90f : 0f,Vector3.forward);
        rightHand.rotation=weaponPose*Quaternion.Inverse(bladeGripRotation);

        var tip=SwordEdgeTip;
        var travel=hasBladeCenterTip ? tip-previousBladeCenterTip : Vector3.zero;
        previousBladeCenterTip=tip;
        hasBladeCenterTip=true;
        var lateral=Vector3.ProjectOnPlane(travel,blade.forward);
        if(time>=SwordImpactTime-.025f&&time<=SwordImpactTime+.025f&&lateral.sqrMagnitude>.000001f)
        {
            minimumEdgeAlignment=Mathf.Min(minimumEdgeAlignment,Vector3.Dot(SwordLeadingEdge,lateral.normalized));
            edgeSamples++;
        }
    }
}


