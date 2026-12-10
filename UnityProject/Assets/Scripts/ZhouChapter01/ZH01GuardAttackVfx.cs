using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace SoundSmuggler
{
    // Driven by the same committed attack and animation impact as guard damage.
    public sealed class ZH01GuardAttackVfx : MonoBehaviour
    {
        sealed class Stroke
        {
            public LineRenderer line;
            public Vector3[] points;
            public Vector3 velocity;
            public float age, life, width;
            public Color color;
        }

        readonly List<Stroke> strokes = new List<Stroke>();
        ZH01GuardAgent guard;
        Material material;
        bool charging;
        float chargeAge, chargeDuration;
        LineRenderer chargeRing;
        readonly Vector3[] ringPoints = new Vector3[65];
        static readonly Color Gold = new Color(1f, .63f, .17f, .95f);
        static readonly Color Core = new Color(1f, .94f, .72f, 1f);
        static readonly Color Cyan = new Color(.28f, .88f, 1f, .8f);

        bool Bell => guard && guard.actorId == "E01_NPC02";
        bool Paused => guard && guard.session && guard.session.hud && guard.session.hud.Paused;

        void Awake()
        {
            guard = GetComponent<ZH01GuardAgent>();
            var shader = Resources.Load<Shader>("ZH01GuardAttackGlow");
            if (shader) material = new Material(shader) { name = "Guard attack glow" };
        }

        public void BeginWindup(float seconds)
        {
            Cancel();
            if (!material) return;
            charging = true;
            chargeAge = 0;
            chargeDuration = Mathf.Max(.1f, seconds);
            chargeRing = CreateLine("Guard attack charge", 65, .025f, Gold);
        }

        public void Release(bool hit, Vector3 hitPoint, float reach)
        {
            StopCharge();
            if (!material) return;
            Vector3 forward = transform.forward;
            Vector3 right = transform.right;
            Vector3 center = transform.position + Vector3.up * 1.15f;
            if (Bell)
            {
                for (int ring = 0; ring < 3; ring++)
                    Ring(center + forward * (.35f + ring * .28f), right, Vector3.up,
                        .3f + ring * .12f, .48f, ring == 1 ? Cyan : Gold, forward * (2.2f + ring));
            }
            else
            {
                Vector3 start = center + right * .22f + forward * .25f;
                Vector3 end = center + forward * reach;
                Line(new[] { start, Vector3.Lerp(start, end, .42f) + Vector3.up * .04f, end },
                    .12f, Gold, .24f, Vector3.zero);
                Line(new[] { start, end }, .035f, Core, .2f, Vector3.zero);
                for (int side = -1; side <= 1; side += 2)
                    Line(new[] { start + right * side * .14f, end - forward * .25f },
                        .018f, Cyan, .3f, Vector3.zero);
                Ring(end, right, Vector3.up, .22f, .28f, Gold, forward * .35f);
            }
            // A miss still displays the release, but never the hit confirmation.
            if (!hit) return;
            Ring(hitPoint, right, Vector3.up, .14f, .32f, Core, Vector3.zero);
            for (int i = 0; i < 12; i++)
            {
                float angle = i * Mathf.PI * 2 / 12;
                Vector3 direction = (right * Mathf.Cos(angle) + Vector3.up * Mathf.Sin(angle) - forward * .3f).normalized;
                Line(new[] { hitPoint, hitPoint + direction * .13f }, .028f,
                    i % 3 == 0 ? Cyan : Gold, .2f + i % 3 * .06f, direction * 2.2f);
            }
        }

        LineRenderer CreateLine(string label, int count, float width, Color color)
        {
            var go = new GameObject(label);
            go.transform.SetParent(transform, false);
            var line = go.AddComponent<LineRenderer>();
            line.useWorldSpace = true;
            line.sharedMaterial = material;
            line.positionCount = count;
            line.widthMultiplier = width;
            line.startColor = line.endColor = color;
            line.numCapVertices = 3;
            line.shadowCastingMode = ShadowCastingMode.Off;
            line.receiveShadows = false;
            return line;
        }

        void Line(Vector3[] points, float width, Color color, float life, Vector3 velocity)
        {
            var line = CreateLine("Guard attack stroke", points.Length, width, color);
            line.SetPositions(points);
            strokes.Add(new Stroke { line = line, points = points, width = width,
                color = color, life = life, velocity = velocity });
        }

        void Ring(Vector3 center, Vector3 right, Vector3 up, float radius, float life, Color color, Vector3 velocity)
        {
            var points = new Vector3[65];
            for (int i = 0; i < points.Length; i++)
            {
                float a = i * Mathf.PI * 2 / 64;
                points[i] = center + (right * Mathf.Cos(a) + up * Mathf.Sin(a)) * radius;
            }
            Line(points, .035f, color, life, velocity);
        }

        void Update()
        {
            if (Paused) return;
            float dt = Time.deltaTime;
            if (charging && chargeRing)
            {
                chargeAge += dt;
                float phase = Mathf.Clamp01(chargeAge / chargeDuration);
                Vector3 center = transform.position + Vector3.up * 1.15f + transform.forward * .35f;
                float radius = Mathf.Lerp(.38f, .16f, phase);
                for (int i = 0; i < ringPoints.Length; i++)
                {
                    float a = i * Mathf.PI * 2 / 64 + phase * 2;
                    ringPoints[i] = center + (transform.right * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * radius;
                }
                chargeRing.SetPositions(ringPoints);
                chargeRing.widthMultiplier = Mathf.Lerp(.016f, .045f, phase);
            }
            for (int i = strokes.Count - 1; i >= 0; i--)
            {
                var s = strokes[i];
                s.age += dt;
                if (s.age >= s.life)
                {
                    Destroy(s.line.gameObject);
                    strokes.RemoveAt(i);
                    continue;
                }
                for (int k = 0; k < s.points.Length; k++) s.points[k] += s.velocity * dt;
                s.line.SetPositions(s.points);
                Color color = s.color;
                color.a *= 1 - s.age / s.life;
                s.line.startColor = s.line.endColor = color;
                s.line.widthMultiplier = s.width * (1 - .6f * s.age / s.life);
            }
        }

        void StopCharge()
        {
            charging = false;
            if (chargeRing) Destroy(chargeRing.gameObject);
            chargeRing = null;
        }

        public void Cancel()
        {
            StopCharge();
            foreach (var stroke in strokes) if (stroke.line) Destroy(stroke.line.gameObject);
            strokes.Clear();
        }

        void OnDisable() { Cancel(); }
        void OnDestroy() { if (material) Destroy(material); }
    }
}
