using System.Collections;
using UnityEngine;
namespace SoundSmuggler
{
    public sealed class ArchiveModelInstance:MonoBehaviour
    {
        public bool Ready {get;private set;}Animation clips;string current;
        public static ArchiveModelInstance Create(Transform parent,string resource,float height)
        {var root=new GameObject(resource+" Blender model");root.transform.SetParent(parent,false);var m=root.AddComponent<ArchiveModelInstance>();m.StartCoroutine(m.Load(resource,height));return m;}
        IEnumerator Load(string resource,float height)
        {
            var prefab=Resources.Load<GameObject>("ArchiveActors/"+resource);if(!prefab){Debug.LogError("ACTOR_MISSING "+resource);yield break;}
            var imported=Instantiate(prefab,transform,false);var renderers=imported.GetComponentsInChildren<Renderer>();clips=imported.GetComponentInChildren<Animation>();
            foreach(var r in renderers){r.forceRenderingOff=true;var skin=r as SkinnedMeshRenderer;if(skin)skin.updateWhenOffscreen=true;var mats=r.sharedMaterials;for(int i=0;i<mats.Length;i++){string name=mats[i]?mats[i].name.Replace(" (Instance)",""):"Graphite";mats[i]=Resources.Load<Material>("ArchiveProps/"+name)??Resources.Load<Material>("ArchiveProps/Graphite");}r.sharedMaterials=mats;}
            Animate("Idle");for(int i=0;i<5;i++)yield return null;
            if(renderers.Length==0)yield break;Bounds bounds=renderers[0].bounds;foreach(var r in renderers)bounds.Encapsulate(r.bounds);
            if(bounds.size.y>.000001f){float factor=height/bounds.size.y;float bottom=bounds.min.y-transform.position.y;transform.localScale*=factor;transform.localPosition=Vector3.up*(-bottom*factor);}
            foreach(var r in renderers)r.forceRenderingOff=false;Ready=true;Debug.Log("ACTOR_READY "+resource);
        }
        public void Animate(string name)
        {
            if(!clips)return;
            AnimationState selected=null;
            foreach(AnimationState state in clips)if(state.name.IndexOf(name,System.StringComparison.OrdinalIgnoreCase)>=0){selected=state;break;}
            if(selected==null){
                string fallback=name=="Hurt"||name=="PounceReady"||name=="AttackReady"?"Listen":"Idle";
                foreach(AnimationState state in clips)if(state.name.IndexOf(fallback,System.StringComparison.OrdinalIgnoreCase)>=0){selected=state;break;}
            }
            if(selected==null||current==selected.name)return;
            selected.wrapMode=selected.name.IndexOf("Idle",System.StringComparison.OrdinalIgnoreCase)>=0||selected.name.IndexOf("Walk",System.StringComparison.OrdinalIgnoreCase)>=0?WrapMode.Loop:WrapMode.ClampForever;
            clips.CrossFade(selected.name,.18f);current=selected.name;
        }
    }
}
