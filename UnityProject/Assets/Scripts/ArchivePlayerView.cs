using UnityEngine;
using System.Collections.Generic;
namespace SoundSmuggler
{
    public sealed class ArchivePlayerView:MonoBehaviour
    {
        public bool PreferBlender;
        public bool ThirdPerson {get;private set;}
        public bool HasModel=>model;
        public bool HasPbrModel {get;private set;}
        public bool HasClip(string name){if(!clips)return false;foreach(AnimationState clip in clips)if(clip.name.IndexOf(name,System.StringComparison.OrdinalIgnoreCase)>=0)return true;return false;}
        CharacterController body;GameObject model;Renderer[] meshes;Animation clips;ArchiveProp held;
        readonly List<Material> owned=new List<Material>();string playing;
        float interactionUntil;
        string interactionAction="Interact";
        public void PlayInteraction(){PlayAction("Interact",.7f);}
        public void PlayAction(string action,float seconds=.7f){
            interactionAction=HasClip(action)?action:HasClip("Attack")&&action.Contains("Strike")?"Attack":HasClip("Attack")&&action.Contains("Slash")?"Attack":HasClip("Interact")?"Interact":"Idle";
            interactionUntil=Time.time+Mathf.Max(.05f,seconds);
            // Repeated strikes must restart even when the requested action has not changed.
            playing=null;
            if(clips)foreach(AnimationState state in clips)if(state.name.IndexOf(interactionAction,System.StringComparison.OrdinalIgnoreCase)>=0){state.time=0;clips.Stop(state.name);break;}
        }
        void Start()
        {
            body=GetComponentInParent<CharacterController>();held=GetComponentInChildren<ArchiveProp>();
            var prefab=PreferBlender?null:Resources.Load<GameObject>("ArchiveActors/TripoPlayer");HasPbrModel=prefab!=null;
            if(!prefab)prefab=Resources.Load<GameObject>("ArchiveActors/Player");if(!body||!prefab)return;
            model=new GameObject("Blender player gameplay model");model.transform.SetParent(body.transform,false);
            Instantiate(prefab,model.transform,false);
            clips=model.GetComponentInChildren<Animation>();
            if(clips)foreach(AnimationState state in clips)if(state.name.Contains("Idle")){clips.Play(state.name);state.time=0;clips.Sample();playing="Idle";break;}
            meshes=model.GetComponentsInChildren<Renderer>();Bounds bounds=new Bounds();bool first=true;
            foreach(var renderer in meshes){if(first){bounds=renderer.bounds;first=false;}else bounds.Encapsulate(renderer.bounds);if(HasPbrModel)continue;var source=renderer.sharedMaterials;for(int i=0;i<source.Length;i++){Color color=source[i]&&source[i].HasProperty("_Color")?source[i].color:new Color(.15f,.2f,.16f);var mat=new Material(Resources.Load<Shader>("ChapterEnvironment"));mat.color=color;mat.SetFloat("_Glossiness",.22f);owned.Add(mat);source[i]=mat;}renderer.sharedMaterials=source;}
            // Imported animated bounds can be 100x larger than actual posed vertices.
            first=true;
            foreach(var renderer in meshes)
            {
                Mesh mesh=null;bool temporary=false;var skin=renderer as SkinnedMeshRenderer;
                if(skin){mesh=new Mesh();skin.BakeMesh(mesh);temporary=true;skin.updateWhenOffscreen=true;}
                else {var filter=renderer.GetComponent<MeshFilter>();if(filter)mesh=filter.sharedMesh;}
                if(mesh)foreach(var vertex in mesh.vertices){var point=renderer.transform.TransformPoint(vertex);if(first){bounds=new Bounds(point,Vector3.zero);first=false;}else bounds.Encapsulate(point);}
                if(temporary)Destroy(mesh);
            }
            if(!first&&bounds.size.y>.001f){float factor=1.76f/bounds.size.y;model.transform.localScale*=factor;model.transform.localPosition=new Vector3(0,(body.transform.position.y-bounds.min.y)*factor,0);}
            model.transform.localRotation=Quaternion.identity;clips=model.GetComponentInChildren<Animation>();ApplyVisibility();
            Debug.Log("PLAYER_MODEL_BOUNDS source="+bounds+" scale="+model.transform.localScale+" position="+model.transform.localPosition);
            StartCoroutine(NormalizeEvaluatedPose());
        }
        System.Collections.IEnumerator NormalizeEvaluatedPose()
        {
            // FBX animation evaluates its unit conversion after Start, not during import.
            for(int frame=0;frame<4;frame++)yield return null;
            if(!model||meshes.Length==0)yield break;
            Bounds bounds=meshes[0].bounds;foreach(var renderer in meshes)bounds.Encapsulate(renderer.bounds);
            if(bounds.size.y>0.000001f)
            {
                float factor=1.76f/bounds.size.y;float bottomOffset=bounds.min.y-model.transform.position.y;
                model.transform.localScale*=factor;model.transform.localPosition=new Vector3(0,-bottomOffset*factor,0);
                Debug.Log("PLAYER_EVALUATED_HEIGHT="+bounds.size.y.ToString("F6")+" factor="+factor);
            }
        }
        public void Toggle(){ThirdPerson=!ThirdPerson;ApplyVisibility();if(ThirdPerson&&meshes.Length>0)Debug.Log("PLAYER_VISIBLE bounds="+meshes[0].bounds+" root="+model.transform.position+" camera="+transform.position+" enabled="+meshes[0].enabled);}
        void ApplyVisibility(){if(meshes!=null)foreach(var r in meshes)r.enabled=ThirdPerson;if(held)held.gameObject.SetActive(!ThirdPerson);}
        void LateUpdate()
        {
            if(!body||!model)return;
            if(ArchiveFrontEnd.Active&&ArchiveFrontEnd.Instance.Paused)return;
            if(ArchiveBindings.Down("view"))Toggle();
            float horizontalSpeed=new Vector2(body.velocity.x,body.velocity.z).magnitude;
            var locomotion=ArchiveAnimationRules.LocomotionFor(horizontalSpeed,body.isGrounded);
            bool hasRun=HasClip("Run");
            string action=Time.time<interactionUntil?interactionAction:ArchiveAnimationRules.ClipName(locomotion,hasRun);
            if(clips&&playing!=action)foreach(AnimationState state in clips)if(state.name.Contains(action)){state.wrapMode=action=="Walk"||action=="Run"||action=="Idle"?WrapMode.Loop:WrapMode.ClampForever;clips.CrossFade(state.name,.15f);playing=action;break;}
            if(clips&&action=="Walk")foreach(AnimationState state in clips)if(state.name.Contains("Walk"))state.speed=Mathf.Clamp(horizontalSpeed/1.8f,.65f,2.2f);
            if(!ThirdPerson){transform.localPosition=Vector3.up*1.64f;return;}
            Vector3 origin=body.transform.position+Vector3.up*1.5f;
            Vector3 direction=-transform.forward;float distance=2.8f;
            foreach(var hit in Physics.SphereCastAll(origin,.14f,direction,2.8f,~0,QueryTriggerInteraction.Ignore))
                if(hit.collider!=body&&!hit.transform.IsChildOf(body.transform))distance=Mathf.Min(distance,Mathf.Max(.15f,hit.distance-.10f));
            transform.position=origin+direction*distance;
        }
        void OnDestroy(){foreach(var material in owned)Destroy(material);if(model)Destroy(model);}
    }
}
