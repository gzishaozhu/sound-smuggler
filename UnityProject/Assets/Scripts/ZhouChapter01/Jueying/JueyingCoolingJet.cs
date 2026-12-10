using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    Texture2D coolingFlourishArt;
    Shader coolingFlourishShader;
    Light coolingLight;

    void LoadCoolingArt()
    {
        coolingFlourishArt = Resources.Load<Texture2D>("Jueying_CoolingFlourish41");
        coolingFlourishShader = Resources.Load<Shader>("JueyingCoolingFlourish");
        var lightObject = new GameObject("Cooling core reflected light");
        coolingLight = lightObject.AddComponent<Light>();
        coolingLight.type = LightType.Point;
        coolingLight.color = new Color(1f, .43f, .20f);
        coolingLight.range = .85f;
        coolingLight.intensity = 0;
        Debug.Log($"JUEYING_COOLING41 texture={!!coolingFlourishArt} shader={!!coolingFlourishShader}");
    }

    Vector3 CoolingOutlet(int side)
    {
        var hip = anim.GetBoneTransform(side < 0 ? HumanBodyBones.LeftUpperLeg : HumanBodyBones.RightUpperLeg);
        return hip.position + actor.transform.right * (side * .047f) +
            Vector3.up * .082f + actor.transform.forward * .045f;
    }

    void EmitCoolingVfx()
    {
        var left = CoolingOutlet(-1);
        var right = CoolingOutlet(1);
        int mainSide = Vector3.Dot(left - right, cam.transform.right) < 0 ? -1 : 1;
        for (int side = -1; side <= 1; side += 2)
        {
            bool main = side == mainSide;
            var root = CoolingOutlet(side);
            var view = CameraNormal(root);
            var outward = actor.transform.right * side;
            var anchor = anim.GetBoneTransform(side < 0 ? HumanBodyBones.LeftUpperLeg : HumanBodyBones.RightUpperLeg);
            int first = flashes.Count;
            CreateCoolingFlourish(root + view * .035f, outward, main ? 1.04f : .39f, main);
            ArtSprite(impactArt, root + view * .048f, view, main ? .15f : .09f, main ? .12f : .075f,
                new Color(1.25f, .72f, .39f, .86f), 1.95f, .08f, fadeIn: .18f);
            for (int line = 0; line < 3; line++)
            {
                var p = root + Vector3.up * (.015f - line * .032f);
                var path = new[] {
                    p + outward * .032f,
                    p - outward * .030f + Vector3.up * .034f,
                    p - outward * .083f + Vector3.up * .047f,
                    p - outward * .109f + Vector3.up * .028f
                };
                Line(path, new Color(1.12f, .63f, .27f, .52f), .004f, 1.90f, Vector3.zero);
                flashes[flashes.Count - 1].fadeIn = .19f + line * .045f;
            }
            for (int i = first; i < flashes.Count; i++)
            {
                flashes[i].anchor = anchor;
                flashes[i].anchorAt = anchor.position;
                flashes[i].hold = .48f;
            }
            for (int mote = 0; mote < (main ? 19 : 7); mote++)
            {
                float t = mote / (main ? 18f : 6f);
                float angle = t * 5.3f;
                float scale = main ? 1f : .40f;
                var p = root + outward * ((.13f + .47f * Mathf.Sin(t * 2.8f)) * scale)
                    + Vector3.up * ((.06f + t * .76f) * scale) + view * .025f;
                p += cam.transform.right * (Mathf.Sin(angle * 3.1f) * .037f);
                float size = .008f + mote % 4 * .0035f;
                ArtSprite(impactArt, p, view, size, size * 1.3f,
                    new Color(1.20f, .92f, .53f, .70f), 1.65f + t * .49f, .08f,
                    velocity: Vector3.up * .033f + outward * .014f, fadeIn: .26f + t * .31f);
            }
        }
    }

    void UpdateCoolingVfx(float elapsed)
    {
        if (!coolingLight) return;
        if (selected != Vent || muted || !emitted) { coolingLight.intensity = 0; return; }
        float age = elapsed - shotTime;
        coolingLight.transform.position = CoolingOutlet(-1) + actor.transform.forward * .10f;
        coolingLight.intensity = .85f * Mathf.SmoothStep(0, 1, age / .23f) *
            (1 - Mathf.SmoothStep(1.30f, 2.20f, age));
    }

    void CreateCoolingFlourish(Vector3 root, Vector3 outward, float size, bool main)
    {
        if (!coolingFlourishArt || !coolingFlourishShader) return;
        var view = CameraNormal(root);
        var horizontal = Vector3.Cross(view, Vector3.up).normalized;
        if (Vector3.Dot(horizontal, outward) > 0) horizontal = -horizontal;
        var up = Vector3.Cross(Vector3.Cross(view, Vector3.up).normalized, view).normalized;
        const int steps = 32;
        var vertices = new Vector3[(steps + 1) * (steps + 1)];
        var uv = new Vector2[vertices.Length];
        var triangles = new int[steps * steps * 6];
        var pivot = new Vector2(.91f, .24f);
        for (int y = 0; y <= steps; y++)
        {
            for (int x = 0; x <= steps; x++)
            {
                int vertex = y * (steps + 1) + x;
                var point = new Vector2(x / (float)steps, y / (float)steps);
                uv[vertex] = point;
                vertices[vertex] = root + horizontal * ((point.x - pivot.x) * size)
                    + up * ((point.y - pivot.y) * size);
                if (x == steps || y == steps) continue;
                int tri = (y * steps + x) * 6;
                triangles[tri] = vertex;
                triangles[tri + 1] = vertex + 1;
                triangles[tri + 2] = vertex + steps + 1;
                triangles[tri + 3] = vertex + 1;
                triangles[tri + 4] = vertex + steps + 2;
                triangles[tri + 5] = vertex + steps + 1;
            }
        }
        var mesh = new Mesh { name = "Cooling flourish flowing surface" };
        mesh.vertices = vertices;
        mesh.uv = uv;
        mesh.triangles = triangles;
        mesh.RecalculateBounds();
        var surface = new GameObject(main ? "Main garnet gold cooling flourish" : "Far-side cooling flourish");
        surface.AddComponent<MeshFilter>().sharedMesh = mesh;
        var material = new Material(coolingFlourishShader) {
            mainTexture = coolingFlourishArt,
            color = new Color(1f, .97f, .93f, main ? .89f : .69f)
        };
        surface.AddComponent<MeshRenderer>().sharedMaterial = material;
        flashes.Add(new Flash {
            go = surface, mesh = mesh, material = material,
            color = material.color, since = Time.time, life = 2.35f, fadeIn = .17f, pivot = root
        });
    }
}
