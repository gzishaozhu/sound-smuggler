using System.Collections;
using System.Collections.Generic;
using UnityEngine;
namespace SoundSmuggler
{
    public sealed class ArchiveWorkshop : MonoBehaviour
    {
        public bool Ready { get; private set; }
        readonly List<Material> materials = new List<Material>();
        IEnumerator Start()
        {
            var prefab = Resources.Load<GameObject>("ArchiveRooms/Workshop");
            if (!prefab) { Debug.LogError("WORKSHOP_MISSING: retaining collision-room visuals"); yield break; }
            var fallback = new List<Renderer>();
            foreach (var r in GetComponentsInChildren<MeshRenderer>())
                if (r.GetComponent<BoxCollider>()) fallback.Add(r);
            var room = Instantiate(prefab, transform, false);
            room.name = "Blender acoustic workshop";
            room.transform.localRotation = Quaternion.Euler(0,180,0);
            var renderers = room.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) { Destroy(room); yield break; }
            foreach (var r in renderers)
            {
                var source = r.sharedMaterials;
                for (int i=0;i<source.Length;i++)
                {
                    var m = new Material(Resources.Load<Shader>("ChapterEnvironment"));
                    m.color = source[i] ? source[i].color : new Color(.65f,.63f,.55f);
                    materials.Add(m); source[i]=m;
                }
                r.sharedMaterials=source;
            }
            Bounds b=renderers[0].bounds; foreach(var r in renderers)b.Encapsulate(r.bounds);
            if(b.size.y<.001f){Destroy(room);yield break;}
            float factor=5.35f/b.size.y;
            room.transform.localScale*=factor;
            room.transform.localPosition=Vector3.up*(-.2f-(b.min.y-transform.position.y)*factor);
            foreach(var r in fallback)r.enabled=false;
            Ready=true; Debug.Log("WORKSHOP_READY Blender room with preserved collision proxies");
            yield return null;
        }
        void OnDestroy(){foreach(var m in materials)if(m)Destroy(m);}
    }
}
