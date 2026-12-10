using System.Collections.Generic;
using UnityEngine;

[DefaultExecutionOrder(210)]
public sealed class JueyingGuardAura32 : MonoBehaviour
{
    readonly List<GameObject> overlays=new List<GameObject>();
    readonly List<Material> materials=new List<Material>();
    float since,duration;
    public void Initialize(GameObject actor,float life)
    {
        since=Time.time;duration=life;
        var shader=Resources.Load<Shader>("JueyingGuardAura32");
        if(!shader||!shader.isSupported)throw new System.InvalidOperationException("Protective aura shader unavailable");
        foreach(var source in actor.GetComponentsInChildren<SkinnedMeshRenderer>())
        {
            if(!source.enabled||source.gameObject.name.StartsWith("Shoulder conformal"))continue;
            var go=new GameObject("Protective wine-gold aura shell");go.transform.SetParent(source.transform,false);
            var renderer=go.AddComponent<SkinnedMeshRenderer>();
            renderer.sharedMesh=source.sharedMesh;renderer.bones=source.bones;renderer.rootBone=source.rootBone;
            renderer.localBounds=source.localBounds;renderer.updateWhenOffscreen=true;
            renderer.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;renderer.receiveShadows=false;
            var mat=new Material(shader);var slots=new Material[source.sharedMesh.subMeshCount];
            for(int i=0;i<slots.Length;i++)slots[i]=mat;
            renderer.sharedMaterials=slots;materials.Add(mat);overlays.Add(go);
        }
        Debug.Log("JUEYING_GUARD32 bodyAuraLayers="+overlays.Count);
    }
    void LateUpdate()
    {
        float age=Time.time-since,t=age/duration;
        if(t>=1){Destroy(gameObject);return;}
        float envelope=Mathf.SmoothStep(0,1,age/.28f)*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.76f,1,t)));
        foreach(var mat in materials){mat.SetFloat("_Visibility",envelope);mat.SetFloat("_Age",age);}
    }
    void OnDestroy(){foreach(var go in overlays)if(go)Destroy(go);foreach(var mat in materials)if(mat)Destroy(mat);}
}
