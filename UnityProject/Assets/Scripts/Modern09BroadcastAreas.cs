using System;
using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>
    /// Logical area data for Modern 09. The coordinates are the same anchors
    /// used by MOD09_Marble_SceneManifest.json and can later be replaced by
    /// Transform references after the Unity scene is calibrated.
    /// </summary>
    public static class Modern09BroadcastAreas
    {
        public static readonly Area[] All =
        {
            new Area("A", "入口检查站", new Vector3(-96f, 0f, 42f), AreaLayer.Surface),
            new Area("B", "录音工厂", new Vector3(-55f, 0f, 42f), AreaLayer.Surface),
            new Area("C", "中央监听塔", new Vector3(0f, 0f, 38f), AreaLayer.Surface),
            new Area("D", "涡轮电力场", new Vector3(62f, 0f, 38f), AreaLayer.Surface),
            new Area("E", "档案居住翼", new Vector3(-55f, 0f, -42f), AreaLayer.Surface),
            new Area("F", "海堤提取码头", new Vector3(78f, 0f, -48f), AreaLayer.Surface),
            new Area("UG", "地下服务环", new Vector3(0f, -12f, -20f), AreaLayer.Underground),
            new Area("RT", "屋顶维护轨", new Vector3(0f, 24f, 20f), AreaLayer.Rooftop)
        };

        public static Area Find(string id)
        {
            for (var i = 0; i < All.Length; i++)
                if (string.Equals(All[i].Id, id, StringComparison.OrdinalIgnoreCase))
                    return All[i];
            return default;
        }

        public static Area Nearest(Vector3 position)
        {
            var result = All[0];
            var best = Vector3.SqrMagnitude(position - result.Position);
            for (var i = 1; i < All.Length; i++)
            {
                var distance = Vector3.SqrMagnitude(position - All[i].Position);
                if (distance < best)
                {
                    result = All[i];
                    best = distance;
                }
            }
            return result;
        }

        public enum AreaLayer
        {
            Surface,
            Underground,
            Rooftop
        }

        [Serializable]
        public struct Area
        {
            public string Id;
            public string Name;
            public Vector3 Position;
            public AreaLayer Layer;

            public Area(string id, string name, Vector3 position, AreaLayer layer)
            {
                Id = id;
                Name = name;
                Position = position;
                Layer = layer;
            }
        }
    }
}
