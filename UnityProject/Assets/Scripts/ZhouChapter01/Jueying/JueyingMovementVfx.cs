using System;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    const int Walk = 16;
    bool captureMovement;
    int movementCursor;
    readonly int[] movementActions = { Walk, 1, 2 };
    Vector3 movementHome;
    Transform stairStage;
    Shader movementEchoShader;
    float nextMovementEcho;

    void InitializeMovement()
    {
        movementHome=actor.transform.position;
        movementEchoShader=Resources.Load<Shader>("JueyingMovementEcho");
    }

    void ResetMovementEcho()
    {
        nextMovementEcho=.14f;
    }

    float StairSurface(Vector3 point)
    {
        int step = Mathf.FloorToInt((point.z - movementHome.z) / .32f);
        return point.z < .02f ? 0 : Mathf.Clamp(step + 1, 1, 9) * .14f;
    }

    void UpdateMovementVfx(float elapsed)
    {
        if(actionActive||motor.Swimming||!motor.ThirdPerson||!movementEchoShader)return;
        // Only the jump has a movement effect.
        if(selected!=2)return;
        if(elapsed<nextMovementEcho)return;
        const float interval=.060f;
        float sampleTime=nextMovementEcho;
        if(elapsed-sampleTime>=interval)sampleTime+=Mathf.Floor((elapsed-sampleTime)/interval)*interval;
        nextMovementEcho=sampleTime+interval;
        EmitMovementEcho(started+sampleTime,interval*2f);
    }

    void EmitMovementEcho(float bornAt, float lifetime)
    {

        var drift = -actor.transform.forward * .16f;
        foreach (var source in actor.GetComponentsInChildren<SkinnedMeshRenderer>())
        {
            if (!source.enabled || !source.sharedMesh) continue;
            var original = source.sharedMesh;
            var vertices = original.vertices;
            var normals = original.normals;
            var weights = original.boneWeights;
            var bindPoses = original.bindposes;
            var bones = source.bones;
            var matrices = new Matrix4x4[bones.Length];
            for (int bone = 0; bone < bones.Length; bone++)
                matrices[bone] = bones[bone].localToWorldMatrix * bindPoses[bone];
            var shift = -actor.transform.forward * (selected == Walk ? .035f : .045f);
            for (int v = 0; v < vertices.Length; v++)
            {
                var w = weights[v];
                var point = vertices[v];
                var normal = normals[v];
                vertices[v] =
                    matrices[w.boneIndex0].MultiplyPoint3x4(point) * w.weight0 +
                    matrices[w.boneIndex1].MultiplyPoint3x4(point) * w.weight1 +
                    matrices[w.boneIndex2].MultiplyPoint3x4(point) * w.weight2 +
                    matrices[w.boneIndex3].MultiplyPoint3x4(point) * w.weight3 + shift;
                normals[v] = (
                    matrices[w.boneIndex0].MultiplyVector(normal) * w.weight0 +
                    matrices[w.boneIndex1].MultiplyVector(normal) * w.weight1 +
                    matrices[w.boneIndex2].MultiplyVector(normal) * w.weight2 +
                    matrices[w.boneIndex3].MultiplyVector(normal) * w.weight3).normalized;
            }
            var mesh = Instantiate(original);
            mesh.name = "World-space frozen movement pose";
            mesh.vertices = vertices;
            mesh.normals = normals;
            mesh.RecalculateBounds();
            var echo = new GameObject("Movement pose afterimage");
            echo.AddComponent<MeshFilter>().sharedMesh = mesh;
            var tint = new Color(.86f, .26f, .31f, .70f);
            var material = new Material(movementEchoShader) { color = tint };
            if(source.sharedMaterial) material.mainTexture=source.sharedMaterial.mainTexture;
            var renderer = echo.AddComponent<MeshRenderer>();
            var materials = new Material[mesh.subMeshCount];
            for (int i = 0; i < materials.Length; i++) materials[i] = material;
            renderer.sharedMaterials = materials;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            flashes.Add(new Flash {
                go = echo, mesh = mesh, material = material, color = tint,
                since = bornAt, life = lifetime, velocity = drift, shaderControlsOpacity = true,
                anchor = actor.transform, anchorAt = actor.transform.position
            });
        }
    }
}
