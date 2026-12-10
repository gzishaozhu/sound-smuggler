using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler {
// Isolated render stage: does not spawn gameplay controllers, write saves, or advance the level.
public sealed class ArchiveModelPreview:MonoBehaviour,IDragHandler,IScrollHandler {
 GameObject stage,anchor;Camera camera;RenderTexture target;Animation clips;string action="Idle";float clock,yaw=160;bool playing=true,weapon;static int serial;
 public bool Ready=>anchor&&anchor.GetComponentsInChildren<Renderer>().Length>0;
 public bool Playing=>playing;
 public float Playhead=>clock;
 public string Error {get;private set;}="";
 float radius=1,zoom=1;
 Renderer[] renderers;Light[] studioLights;
 readonly System.Collections.Generic.Dictionary<SkinnedMeshRenderer,Mesh> bakedMeshes=new System.Collections.Generic.Dictionary<SkinnedMeshRenderer,Mesh>();
 Bounds GeometryBounds(){
  bool found=false;Bounds total=new Bounds(anchor.transform.position,Vector3.zero);
  foreach(var renderer in renderers){
   if(!renderer.enabled||!renderer.gameObject.activeInHierarchy)continue;
   Bounds local;var skin=renderer as SkinnedMeshRenderer;
   if(skin){Mesh baked;if(!bakedMeshes.TryGetValue(skin,out baked)){baked=new Mesh();bakedMeshes.Add(skin,baked);}skin.BakeMesh(baked,false);baked.RecalculateBounds();local=baked.bounds;}
   else {var filter=renderer.GetComponent<MeshFilter>();if(!filter||!filter.sharedMesh)continue;local=filter.sharedMesh.bounds;}
   for(int i=0;i<8;i++){var p=local.center+Vector3.Scale(local.extents,new Vector3((i&1)==0?-1:1,(i&2)==0?-1:1,(i&4)==0?-1:1));p=renderer.transform.TransformPoint(p);if(!found){total=new Bounds(p,Vector3.zero);found=true;}else total.Encapsulate(p);}
  }return total;
 }
 public float Zoom=>zoom;
 void ShowError(string text){
  Error=text;var label=new GameObject("预览错误",typeof(RectTransform),typeof(Text)).GetComponent<Text>();label.transform.SetParent(transform,false);
  var r=label.rectTransform;r.anchorMin=Vector2.zero;r.anchorMax=Vector2.one;r.offsetMin=r.offsetMax=Vector2.zero;
  label.font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","Arial"},22);label.fontSize=22;label.color=new Color(.92f,.78f,.52f);label.alignment=TextAnchor.MiddleCenter;label.text=text;label.raycastTarget=false;
 }
 public void Initialize(string resource,bool isWeapon,string clip="Idle"){
  weapon=isWeapon;action=clip;stage=new GameObject("Isolated model preview");stage.transform.position=new Vector3(1000+(serial++%10)*40,-1000,1000);
  anchor=new GameObject("Unanimated preview anchor");anchor.transform.SetParent(stage.transform,false);
  var prefab=Resources.Load<GameObject>(resource);if(!prefab){ShowError("模型资源缺失\n"+resource+"\n请检查完整安装包");return;}
  var center=new GameObject("Bounds centering");center.transform.SetParent(anchor.transform,false);
  var model=Instantiate(prefab,center.transform,false);
  foreach(var collider in model.GetComponentsInChildren<Collider>())Destroy(collider);
  foreach(var t in stage.GetComponentsInChildren<Transform>())t.gameObject.layer=30;
  clips=model.GetComponentInChildren<Animation>();
  if(clips){clips.enabled=false;Sample(0);}
  var rs=anchor.GetComponentsInChildren<Renderer>();renderers=rs;if(rs.Length>0){
   foreach(var r in rs){var skin=r as SkinnedMeshRenderer;if(skin)skin.updateWhenOffscreen=true;}
   Bounds b=GeometryBounds();
   float scale=1.8f/Mathf.Max(.001f,Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z)));
   center.transform.localPosition=-(b.center-stage.transform.position);
   anchor.transform.localScale=Vector3.one*scale;radius=b.extents.magnitude*scale;
  }
  else {ShowError("模型没有可显示的网格");return;}
  camera=new GameObject("Preview only camera").AddComponent<Camera>();camera.transform.SetParent(stage.transform,false);camera.transform.localPosition=new Vector3(0,.15f,-3.8f);camera.transform.LookAt(stage.transform.position);camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(.065f,.06f,.052f);
  camera.nearClipPlane=.1f;camera.farClipPlane=8;camera.cullingMask=1<<30;camera.enabled=false;camera.fieldOfView=34;
  foreach(var info in new[]{new Vector3(-2,3,-2),new Vector3(2,1,1)}){
   var light=new GameObject("Preview studio light").AddComponent<Light>();light.transform.SetParent(stage.transform,false);light.transform.localPosition=info;light.transform.LookAt(stage.transform.position);light.type=LightType.Directional;light.cullingMask=1<<30;light.intensity=1.5f;light.color=info.x<0?new Color(1,.85f,.64f):new Color(.6f,.85f,1);light.enabled=false;
  }
  studioLights=stage.GetComponentsInChildren<Light>();
  target=new RenderTexture(768,768,24);target.Create();camera.targetTexture=target;
  var raw=gameObject.AddComponent<RawImage>();raw.texture=target;raw.raycastTarget=true;
 }
 void Sample(float time){
  if(!clips)return;AnimationState chosen=null;
  foreach(AnimationState s in clips){s.enabled=false;s.weight=0;if(s.name.Contains(action))chosen=s;}
  if(chosen==null)foreach(AnimationState s in clips)if(s.name.Contains("Interact")||s.name.Contains("Idle")){chosen=s;break;}
  if(chosen!=null){chosen.enabled=true;chosen.weight=1;chosen.time=Mathf.Repeat(time,Mathf.Max(.01f,chosen.length));clips.Sample();}
 }
 public void Toggle(){playing=!playing;}public void Restart(){clock=0;playing=true;}
 public void OnDrag(PointerEventData e){yaw+=e.delta.x*.5f;}
 public void OnScroll(PointerEventData e){zoom=Mathf.Clamp(zoom-e.scrollDelta.y*.08f,.75f,1.6f);}
 void LateUpdate(){if(!camera)return;if(playing)clock+=Time.unscaledDeltaTime;Sample(clock);
  anchor.transform.localRotation=weapon?Quaternion.Euler(0,yaw+Mathf.Sin(clock*1.5f)*25,Mathf.Sin(clock*2)*22):Quaternion.Euler(0,yaw,0);
  camera.aspect=Mathf.Max(.1f,((RectTransform)transform).rect.width/Mathf.Max(1,((RectTransform)transform).rect.height));
  float half=Mathf.Atan(Mathf.Tan(camera.fieldOfView*Mathf.Deg2Rad*.5f)*Mathf.Min(1,camera.aspect));
  Bounds bounds=GeometryBounds();
  radius=Mathf.Max(.05f,bounds.extents.magnitude);
  float distance=radius/Mathf.Sin(half)*1.12f*zoom;camera.transform.position=bounds.center+Vector3.back*distance;camera.transform.LookAt(bounds.center);camera.farClipPlane=distance+radius+2;
  foreach(var light in studioLights)light.enabled=true;
  try{camera.Render();}finally{foreach(var light in studioLights)light.enabled=false;}
 }
 void OnDestroy(){foreach(var mesh in bakedMeshes.Values)if(mesh)Destroy(mesh);if(target){target.Release();Destroy(target);}if(stage)Destroy(stage);}
}
}
