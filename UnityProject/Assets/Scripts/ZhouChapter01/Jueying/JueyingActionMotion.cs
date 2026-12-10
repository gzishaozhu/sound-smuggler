using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    static Vector4 Key(float time, float x, float y, float z) => new Vector4(x, y, z, time);

    // Shared tangents carry velocity through the breakdown poses.
    static Vector3 Motion(float time, Vector4[] keys)
    {
        if (time <= keys[0].w) return keys[0];
        if (time >= keys[keys.Length - 1].w) return keys[keys.Length - 1];
        int i = 0;
        while (time > keys[i + 1].w) i++;
        var a = keys[i];
        var b = keys[i + 1];
        float duration = b.w - a.w;
        float u = (time - a.w) / duration;
        float v = 1 - u;
        Vector3 startTangent = i == 0 ? Vector3.zero :
            (Vector3)(b - keys[i - 1]) * (duration / (b.w - keys[i - 1].w));
        Vector3 endTangent = i + 2 == keys.Length ? Vector3.zero :
            (Vector3)(keys[i + 2] - a) * (duration / (keys[i + 2].w - a.w));
        return (Vector3)a * (v * v * (1 + 2 * u)) + startTangent * (u * v * v)
            + (Vector3)b * (u * u * (3 - 2 * u)) - endTangent * (v * u * u);
    }

    Vector3 motionRight, motionForward;
    Vector3 rightPlant, leftPlant;
    Quaternion rightPlantRotation, leftPlantRotation;
    bool actionStanceReady;

    void CaptureActionStance()
    {
        if (actionStanceReady) return;
        actionStanceReady = true;
        motionRight = actor.transform.right;
        motionForward = actor.transform.forward;
        rightPlant = rightFoot.position;
        leftPlant = leftFoot.position;
        rightPlantRotation = rightFoot.rotation;
        leftPlantRotation = leftFoot.rotation;
        if(selected==Melee)CaptureSwordCoordination();
    }

    Vector3 ActionOffset(Vector3 offset) =>
        motionRight * offset.x + Vector3.up * offset.y + motionForward * offset.z;

    void PoseActionBody(Vector3 shift, Vector3 pelvisAngles, Vector3 torsoAngles, float headYaw)
    {
        var hips = anim.GetBoneTransform(HumanBodyBones.Hips);
        var spine = anim.GetBoneTransform(HumanBodyBones.Spine);
        var head = anim.GetBoneTransform(HumanBodyBones.Head);
        hips.position += ActionOffset(shift);
        hips.rotation = ActionRotation(pelvisAngles) * hips.rotation;
        spine.rotation = ActionRotation(torsoAngles) * spine.rotation;
        head.rotation = Quaternion.AngleAxis(headYaw, Vector3.up) * head.rotation;
    }

    Quaternion ActionRotation(Vector3 angles) =>
        Quaternion.AngleAxis(angles.x, Vector3.up)
        * Quaternion.AngleAxis(angles.y, motionRight)
        * Quaternion.AngleAxis(angles.z, motionForward);

    void PoseActionArm(bool right, Vector3 offset, Vector3 pole, float weight)
    {
        var upper = anim.GetBoneTransform(right ? HumanBodyBones.RightUpperArm : HumanBodyBones.LeftUpperArm);
        var lower = anim.GetBoneTransform(right ? HumanBodyBones.RightLowerArm : HumanBodyBones.LeftLowerArm);
        var hand = right ? rightHand : leftHand;
        var goal = upper.position + ActionOffset(offset);
        var reach = goal - upper.position;
        goal = upper.position + Vector3.ClampMagnitude(reach, ChainLength(upper, lower, hand) * .94f);
        SolveTwoBone(upper, lower, hand, goal, ActionOffset(pole), weight);
    }

    void PoseActionFoot(bool right, Vector3 step, float weight, Vector3? bendDirection=null, Quaternion? footRotation=null)
    {
        var upper = anim.GetBoneTransform(right ? HumanBodyBones.RightUpperLeg : HumanBodyBones.LeftUpperLeg);
        var lower = anim.GetBoneTransform(right ? HumanBodyBones.RightLowerLeg : HumanBodyBones.LeftLowerLeg);
        var foot = right ? rightFoot : leftFoot;
        var target = (right ? rightPlant : leftPlant) + ActionOffset(step);
        var rotation = foot.rotation;
        SolveTwoBone(upper, lower, foot, target, bendDirection ?? motionForward, weight);
        foot.rotation = footRotation.HasValue ? Quaternion.Slerp(rotation,footRotation.Value,weight) : rotation;
    }

    static Vector3 ActionStep(float time, float start, float land, float returnStart, float end, Vector3 stride)
    {
        float outgoing = RiposteEase(start, land, time);
        float incoming = RiposteEase(returnStart, end, time);
        float lift = .065f * (Mathf.Sin(Mathf.PI * outgoing) + Mathf.Sin(Mathf.PI * incoming));
        return stride * (outgoing - incoming) + Vector3.up * lift;
    }
}




