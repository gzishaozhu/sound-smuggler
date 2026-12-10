using System.Collections.Generic;
using UnityEngine;

namespace SoundSmuggler
{
    // Passive interface between the imported environment and gameplay.
    // Does not spawn geometry, change lighting, or activate a player.
    public sealed class ZH01EnvironmentBindings : MonoBehaviour
    {
        public const string ChapterId = "ZH-01";
        public const string SceneId = "ZhouChapter01";
        public string sourceRevision = "v145";
        public Transform spawn, extraction, mainSource, optionalRhythm, optionalAccompaniment;
        public Transform clueEntry, clueHome, workshopNote, instrument;
        public Transform[] patrolPoints;
        public Bounds mapBounds;
        public bool coordinatesVerified;

        public bool Validate(out string reason)
        {
            var missing = new List<string>();
            if (!spawn) missing.Add("出生点");
            if (!extraction) missing.Add("撤离点");
            if (!mainSource) missing.Add("主声源");
            if (!optionalRhythm) missing.Add("可选节奏");
            if (!optionalAccompaniment) missing.Add("可选伴奏");
            if (!clueEntry) missing.Add("入口线索");
            if (!clueHome) missing.Add("路线一线索");
            if (!workshopNote || !instrument) missing.Add("路线二线索");
            if (!coordinatesVerified) missing.Add("Unity坐标实测确认");
            if (mapBounds.size.x <= 0 || mapBounds.size.z <= 0) missing.Add("地图XZ范围");
            reason = string.Join("、", missing.ToArray());
            if (missing.Count > 0) return false;
            foreach (var t in new[] { spawn, extraction, mainSource, optionalRhythm, optionalAccompaniment, clueEntry, clueHome, workshopNote, instrument })
            {
                // Height does not affect a top-down map's footprint check.
                var p = t.position;
                if (p.x < mapBounds.min.x || p.x > mapBounds.max.x || p.z < mapBounds.min.z || p.z > mapBounds.max.z)
                { reason = "地图范围不包含挂点：" + t.name; return false; }
            }
            return true;
        }

        public Vector2 WorldToMap(Vector3 world)
        {
            return new Vector2(mapBounds.size.x > 0 ? (world.x - mapBounds.min.x) / mapBounds.size.x : 0,
                mapBounds.size.z > 0 ? (world.z - mapBounds.min.z) / mapBounds.size.z : 0);
        }
    }
}
