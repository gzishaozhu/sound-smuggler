using System;
using System.Collections.Generic;
using UnityEngine;

namespace SoundSmuggler
{
    [Serializable]
    public sealed class ZH01HudClue
    {
        public string id, title, detail;
        public string regionId;
    }

    // Presentation data only. The gameplay controller owns progression and cooldowns.
    [Serializable]
    public sealed class ZH01HudState
    {
        public string chapter = "周代 · 庭前初声";
        public string objectiveTitle = "循声寻迹";
        public string objective = "寻找南侧门楼的移交记录";
        public string region = "南侧门楼";
        public int clueCount, clueRequired = 2;
        public bool mainRecorded;
        public float health = 100, maxHealth = 100;
        public int tone = 1;
        public float recordingProgress;
        public bool recording, canRecord;
        public string interaction = "靠近声源后录音";
        public float lureCooldown, jamCooldown;
        public string skillOneId = "decoy", skillTwoId = "pulse";
        public float lureDuration = 16, jamDuration = 24;
        public string status = "状态正常";
        public bool hasPlayerPosition;
        public Vector3 playerPosition;
        public float playerYaw;
        public readonly List<ZH01HudClue> clues = new List<ZH01HudClue>();
        public readonly HashSet<string> exploredRegions = new HashSet<string>();
    }

    [Serializable]
    public struct ZH01MapControlPoint
    {
        public Vector2 worldXZ;
        public Vector2 artworkUV;
    }

    // The approved map is perspective art, NOT a linear world-bounds projection.
    // Supply surveyed correspondence triangles for that specific art revision.
    [CreateAssetMenu(menuName = "Sound Smuggler/ZH01/Surveyed map projection")]
    public sealed class ZH01MapProjection : ScriptableObject
    {
        public string artworkRevision = "ZH01-map-v02";
        public bool verifiedInUnity;
        public ZH01MapControlPoint[] points = new ZH01MapControlPoint[0];
        public int[] triangles = new int[0];

        public bool IsReady(string revision)
        {
            if (!verifiedInUnity || artworkRevision != revision || points.Length < 4 || triangles.Length < 6 || triangles.Length % 3 != 0) return false;
            foreach (int i in triangles) if (i < 0 || i >= points.Length) return false;
            for (int i = 0; i < triangles.Length; i += 3)
            {
                var a = points[triangles[i]]; var b = points[triangles[i + 1]]; var c = points[triangles[i + 2]];
                if (Mathf.Abs(Cross(b.worldXZ - a.worldXZ, c.worldXZ - a.worldXZ)) < .00001f ||
                    Mathf.Abs(Cross(b.artworkUV - a.artworkUV, c.artworkUV - a.artworkUV)) < .00001f) return false;
            }
            return true;
        }

        static float Cross(Vector2 a, Vector2 b) { return a.x * b.y - a.y * b.x; }
        public bool TryProject(Vector3 world, string revision, out Vector2 uv)
        {
            uv = default(Vector2);
            if (!IsReady(revision)) return false;
            var p = new Vector2(world.x, world.z);
            for (int i = 0; i < triangles.Length; i += 3)
            {
                var a = points[triangles[i]]; var b = points[triangles[i + 1]]; var c = points[triangles[i + 2]];
                var v = b.worldXZ - a.worldXZ; var w = c.worldXZ - a.worldXZ;
                float den = Cross(v, w), s = Cross(p - a.worldXZ, w) / den, t = Cross(v, p - a.worldXZ) / den;
                if (s < -.0001f || t < -.0001f || s + t > 1.0001f) continue;
                uv = a.artworkUV * (1 - s - t) + b.artworkUV * s + c.artworkUV * t;
                return uv.x >= 0 && uv.x <= 1 && uv.y >= 0 && uv.y <= 1;
            }
            return false; // No extrapolation outside the surveyed polygon.
        }
    }
}
