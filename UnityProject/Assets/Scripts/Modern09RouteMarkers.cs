using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>Persistent marker data created by the Modern 09 editor setup tool.</summary>
    public sealed class Modern09RouteAnchor : MonoBehaviour
    {
        public string id;
        public string displayName;
        public string layerName;
    }

    /// <summary>Route polyline metadata used by the map and debug overlays.</summary>
    public sealed class Modern09RouteDefinition : MonoBehaviour
    {
        public string routeId;
        public string[] nodes;
    }

    public sealed class Modern09ClueMarker : MonoBehaviour
    {
        public string clueId;
        public string areaId;
        public string kind;
    }

    public sealed class Modern09GuardSpawnMarker : MonoBehaviour
    {
        public string spawnId;
        public string areaId;
        public string kind;
        public string patrol;
    }
}
