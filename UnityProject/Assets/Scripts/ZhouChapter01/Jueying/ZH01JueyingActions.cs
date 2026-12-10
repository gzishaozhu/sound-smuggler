using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;

public sealed partial class ZH01JueyingActions : MonoBehaviour
{
    public GameObject actor;
    Animator anim;
    Transform rightHand,leftHand,rightFoot,leftFoot,blade,projector,target,targetFace;
    Material metal,rose,jade,stage,glow,floor;
    Camera cam;
    Light comboContactLight,comboRimLight;
    float comboContactAt;
    Vector3 saberImpactPosition;
    float started,shotTime,delay,capturedAt;
    readonly Transform[] finalStrikeSockets=new Transform[17];
    readonly float[] finalStrikeTimes=new float[17];
    int selected;
    bool emitted,auto=true,muted;
    internal bool SuppressEffectsForTiming { get; set; }
    internal int ActiveEffectsForTiming => flashes.Count;
    bool captureActions,captureVfxSuite,captureUnarmed,captureOrnate,captureShowcase,captureRedesign37,captureVentOnly;
    int showcaseCursor;
    readonly int[] showcaseActions={Punch1,Punch2,Punch3,Kick1,Kick2,Guard,Shoulder,Vent,Melee,Melee,Melee,Melee,Riposte,Ranged};
    bool capture,captureMotion,captured,secondPunch,flightCaptured,guardOnly,meleeOnly,comboOnly,firstBeatCaptured; readonly float[] strikePeaks=new float[17];
    const int Punch1=5,Punch2=6,Punch3=7,Kick1=8,Kick2=9,Guard=10,Riposte=11,Shoulder=12,Vent=13,Melee=14,Ranged=15;
    static readonly string[] Labels={"Idle","Run","Jump","Stairs","Swim","Jab","Hook","Combo","Front kick","Turning kick","Guard stance","Riposte","Shoulder brace","Heat vent","Rose-gold blade","Impact projector","Walk"};
    static readonly string[] Names={"Idle","Run","Jump","Stairs","Swim","AttackPlaceholder","Box2","Box3","Kick1","Kick2","Idle","Idle","Idle","Idle","Idle","Ranged","Walk"};
    static readonly string[] Clips={"idle","run","jump","run_upstairs","swim","box_01","box_02","box_03","front_kick_01","front_kick_02","idle","idle","idle","idle","idle","fire","walk"};
    static readonly Color Pink=new Color(1,.45f,.52f,.9f), Gold=new Color(1,.74f,.35f,.85f), Aqua=new Color(.33f,.95f,.91f,.85f);
    readonly List<Flash> flashes=new List<Flash>();
    sealed class Flash { public GameObject go; public Material material; public Color color; public float since,life; public Vector3 velocity; public Mesh mesh; public Vector3 pivot; public float expand,fadeIn,hold; public bool shaderControlsOpacity; public Transform anchor; public Vector3 anchorAt,anchorOffset; }
    Material Standard(Color color)
    {
        var m=new Material(Shader.Find("Standard")){color=color};m.SetFloat("_Glossiness",.48f);return m;
    }
    Transform Primitive(PrimitiveType type,string name,Vector3 position,Vector3 scale,Material material,Transform parent=null)
    {
        var g=GameObject.CreatePrimitive(type);g.name=name;
        g.transform.SetParent(parent,false);g.transform.localPosition=position;g.transform.localScale=scale;
        g.GetComponent<Renderer>().sharedMaterial=material;Destroy(g.GetComponent<Collider>());
        return g.transform;
    }
    Transform PartRoot(string name,Transform parent,Vector3 localPosition)
    {
        var t=new GameObject(name).transform;t.SetParent(parent,false);t.localPosition=localPosition;return t;
    }
    void Start()
    {
        anim=actor.GetComponentInChildren<Animator>();
        rightHand=anim.GetBoneTransform(HumanBodyBones.RightHand);leftHand=anim.GetBoneTransform(HumanBodyBones.LeftHand);
        rightFoot=anim.GetBoneTransform(HumanBodyBones.RightFoot);leftFoot=anim.GetBoneTransform(HumanBodyBones.LeftFoot);
        cam=motor.viewCamera;
        metal=Standard(new Color(.27f,.29f,.29f));rose=Standard(new Color(.77f,.37f,.31f));
        jade=Standard(new Color(.12f,.48f,.45f));stage=Standard(Color.black);floor=Standard(Color.black);
        glow=new Material(Resources.Load<Shader>("ReviewGlow"));
        target=new GameObject("Jueying aim").transform;targetFace=new GameObject("Jueying aim face").transform;
        blade=PartRoot("Rose-gold blade blockout",null,Vector3.zero);
        Primitive(PrimitiveType.Cylinder,"Grip",new Vector3(0,0,-.09f),new Vector3(.04f,.09f,.04f),metal,blade).localRotation=Quaternion.Euler(90,0,0);
        Primitive(PrimitiveType.Cube,"Wing guard",Vector3.zero,new Vector3(.20f,.039f,.054f),rose,blade);
        CreateSwordBlade();
        projector=PartRoot("Impact projector blockout",null,Vector3.zero);
        Primitive(PrimitiveType.Cube,"Grip",new Vector3(0,-.07f,-.10f),new Vector3(.074f,.16f,.09f),metal,projector);
        Primitive(PrimitiveType.Cube,"Housing",new Vector3(0,.04f,.04f),new Vector3(.16f,.14f,.40f),rose,projector);
        for(int i=0;i<12;i++){
            float a=i*30*Mathf.Deg2Rad;
            var part=Primitive(PrimitiveType.Cube,"Isolation ring",new Vector3(Mathf.Cos(a)*.108f,.045f+Mathf.Sin(a)*.108f,.245f),new Vector3(.036f,.048f,.054f),metal,projector);
            part.localRotation=Quaternion.Euler(0,0,i*30);
        }
        Primitive(PrimitiveType.Sphere,"Core",new Vector3(0,.045f,.25f),new Vector3(.091f,.091f,.038f),jade,projector);
        comboContactLight=new GameObject("Jueying contact light").AddComponent<Light>();
        comboContactLight.type=LightType.Point;comboContactLight.range=1.9f;comboContactLight.color=new Color(1,.66f,.44f);
        comboRimLight=new GameObject("Jueying rim").AddComponent<Light>();
        comboRimLight.type=LightType.Point;comboRimLight.range=.8f;comboRimLight.intensity=0;

        LoadEffectArt();InitializeMovement();MeasureStrikePeaks();
        Play(0);
        ready=true;

    }
    void Lamp(Vector3 pos,Color tint,float power)
    {
        var l=new GameObject("Review light").AddComponent<Light>();l.type=LightType.Directional;
        l.color=tint;l.intensity=power;if(pos.x>0){l.shadows=LightShadows.Soft;l.shadowStrength=.63f;}l.transform.rotation=Quaternion.LookRotation(-pos);
    }
    void Play(int index)
    {
        foreach(var flash in flashes){Destroy(flash.go);Destroy(flash.material);if(flash.mesh)Destroy(flash.mesh);}flashes.Clear();
        ResetStrikeMotion();

        selected=index;started=Time.time;emitted=false;captured=false;secondPunch=false;flightCaptured=false;firstBeatCaptured=false;
        anim.SetFloat("AirPhase",0);anim.SetInteger("State",StateFor(index));
        if(actionActive)anim.Play("Base Layer."+Names[index],0,0);
        var clip=anim.runtimeAnimatorController.animationClips.Single(c=>c.name==Clips[index]);
        delay=index<=4?2.7f:Mathf.Min(clip.length,3.1f)+.65f;
        if(index==Melee)delay=SwordPlaybackEnd+.22f;
        if(index==Riposte)delay=RiposteEndTime+.20f;
        if(index==Guard)delay=4.4f;
        if(index==Shoulder)delay=3.3f;
        shotTime=index==Melee?SwordImpactTime:index==Riposte?RiposteReleaseTime:strikePeaks[index]>.01f?strikePeaks[index]:index==Punch3?.48f:index==Ranged?.39f:.48f;
        if(index==Punch2||index==Kick1)shotTime=finalStrikeTimes[index];
        blade.gameObject.SetActive(index==Melee);projector.gameObject.SetActive(index==Ranged);target.gameObject.SetActive(index==Ranged);targetFace.gameObject.SetActive(index==Ranged);
    }
    void MeasureStrikePeaks()
    {
        foreach(int index in new[]{Punch1,Punch2,Kick1,Kick2})
        {
            var clip=anim.runtimeAnimatorController.animationClips.Single(c=>c.name==Clips[index]);
            float best=float.NegativeInfinity;
            var f=actor.transform.forward;
            var torso=anim.GetBoneTransform(HumanBodyBones.Chest);
            var pelvis=anim.GetBoneTransform(HumanBodyBones.Hips);
            bool foot=index==Kick1||index==Kick2;
            anim.SetInteger("State",StateFor(index));
            for(float t=.18f;t<Mathf.Min(clip.length-.12f,1.65f);t+=1f/24)
            {
                anim.Play("Base Layer."+Names[index],0,t/clip.length);
                anim.Update(0);
                var origin=foot?pelvis.position:torso.position;
                var left=(foot?leftFoot:leftHand).position-origin;
                var right=(foot?rightFoot:rightHand).position-origin;
                float score=Mathf.Max(Vector3.Dot(left,f),Vector3.Dot(right,f));
                if(foot)score=Mathf.Max(new Vector2(left.x,left.z).magnitude+.80f*left.y,new Vector2(right.x,right.z).magnitude+.80f*right.y);
                if(score>best){best=score;strikePeaks[index]=t;}
            }
            Debug.Log("JUEYING_STRIKE_PEAK "+Labels[index]+" "+strikePeaks[index].ToString("F3"));
            if(index==Punch2||index==Kick1)MeasureFinalStrike(index,clip);
        }
    }
    static int StateFor(int i)
    {
        switch(i){case Walk:return 1;case 0:return 0;case 1:return 2;case 2:return 6;case 3:return 7;case 4:return 8;
        case Punch1:return 4;case Riposte:return 0;case Punch2:return 9;case Melee:return 0;case Punch3:return 10;
        case Kick1:return 11;case Kick2:return 12;case Guard:return 0;case Shoulder:return 0;case Ranged:return 14;default:return 0;}
    }
    void LateUpdate()
    {
        if(!anim)return;
        if(!ready)return;
        if(!session||!session.IsReady||session.hud.Paused)return;
        if(!session.Rules.Alive||session.Rules.Frozen){CancelAction();ClearRuntimeFlashes();return;}
        if(actionActive&&Time.time>=actionEnd){actionActive=false;Play(0);}
        if(!actionActive)
        {
            int state=driver.CurrentState;
            int motion=state==1?Walk:state==2?1:state==6?2:state==7?3:state==8?4:0;
            if(selected!=motion){ClearRuntimeFlashes();ResetStrikeMotion();selected=motion;started=Time.time;ResetMovementEcho();}
        }
        var elapsed=Time.time-started;
        cam=motor.viewCamera;
        comboContactLight.transform.position=actor.transform.position+Vector3.up;
        comboRimLight.transform.position=actor.transform.position+Vector3.up;
        var shotOrigin=actor.transform.position+Vector3.up*1.08f+actor.transform.forward*.40f;
        var shotEnd=shotOrigin+actor.transform.forward*12f;
        if(selected==Ranged&&Physics.Raycast(shotOrigin,actor.transform.forward,out var shotHit,12f,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore))
            shotEnd=shotHit.point;
        target.position=shotEnd-Vector3.up*.71f+actor.transform.forward*.057f;

        float contact=selected==Punch3&&secondPunch&&!muted?1-Mathf.Clamp01((Time.time-comboContactAt)/.28f):0;
        comboRimLight.intensity=selected==Punch3&&!muted&&!SuppressEffectsForTiming?.30f:0f;
        comboContactLight.intensity=1.8f*contact*contact;
        if(floor.HasProperty("_Impact"))
        {
            var point=comboContactLight.transform.position;
            float guard=selected==Guard&&emitted&&!muted?1-Mathf.Clamp01((elapsed-shotTime)/3.0f):0;
            if(guard>0)point=(guardPalm?guardPalm:leftHand).position;
            float saber=selected==Melee&&emitted&&!muted?1-Mathf.Clamp01((elapsed-shotTime)/.42f):0;
            if(saber>0)point=saberImpactPosition;
            float kick=selected==Kick2&&emitted&&!muted?1-Mathf.Clamp01((elapsed-shotTime)/.50f):0;
            if(kick>0)point=actor.transform.position+cam.transform.right*.46f;
            floor.SetVector("_Impact",new Vector4(point.x,point.z,
                contact*contact+guard*.68f+saber*saber*.80f+kick*kick*.62f,guard>0?1:0));
        }
        if(!SuppressEffectsForTiming) UpdateMovementVfx(elapsed);

        AlignImpactPose(elapsed);

        if(selected==Melee)OrientSword(elapsed);
        if(selected==Ranged){projector.position=rightHand.position;projector.rotation=Quaternion.LookRotation((target.position+Vector3.up*.7f-rightHand.position).normalized);}
        UpdateStrikeMotion(elapsed);
        if(!SuppressEffectsForTiming)
        {
            UpdateStrikeBeats(elapsed);
            UpdateSwordTrail(elapsed);
            UpdateCoolingVfx(elapsed);
            if(selected>=Punch1&&selected<=Ranged&&selected!=Punch2&&selected!=Kick1&&!muted&&!emitted&&elapsed>=shotTime){EmitDesigned();emitted=true;}
            if(!muted&&selected==Punch3&&elapsed>=.95f&&!secondPunch)
            {
                secondPunch=true;
                EmitComboCrown(LeadingHand());
            }
        }
        for(int i=flashes.Count-1;i>=0;i--){
            var f=flashes[i];float t=(Time.time-f.since)/f.life;
            if(t>=1){Destroy(f.go);Destroy(f.material);if(f.mesh)Destroy(f.mesh);flashes.RemoveAt(i);continue;}
            float age=Time.time-f.since;
            if(f.anchor)f.go.transform.position-=f.anchorOffset;
            float scale=1+f.expand*t;
            if(f.expand!=0)
            {
                f.go.transform.localScale=Vector3.one*scale;
                f.go.transform.position=f.pivot*(1-scale)+f.velocity*age;
            }
            else f.go.transform.position+=f.velocity*Time.deltaTime;
            if(f.anchor){f.anchorOffset=f.anchor.position-f.anchorAt;f.go.transform.position+=f.anchorOffset;}
            var col=f.color;
            float fade=1-t;
            if(f.fadeIn>0)fade=Mathf.SmoothStep(0,1,age/f.fadeIn)*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.20f,1,t)));
            if(f.hold>0)fade=Mathf.SmoothStep(0,1,age/Mathf.Max(.001f,f.fadeIn))*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(f.hold,1,t)));
            if(!f.shaderControlsOpacity)col.a*=fade;
            f.material.color=col;
            f.material.SetFloat("_Age",t);
        }

    }
    void SetReviewCamera()
    {

    }
    void Ring(Vector3 origin,Vector3 axis,float radius,Color color,float life,float drift)
    { Arc(origin,axis,radius,color,life,Mathf.PI*2,.027f,0,axis*drift); }
    void Arc(Vector3 origin,Vector3 axis,float radius,Color color,float life,float span,float width,float phase=0,Vector3 drift=default)
    {
        var u=Vector3.Cross(axis,Mathf.Abs(Vector3.Dot(axis,Vector3.up))>.9f?Vector3.forward:Vector3.up).normalized;
        var v=Vector3.Cross(axis,u).normalized;var points=new Vector3[41];
        for(int i=0;i<points.Length;i++){
            float a=phase+span*i/(points.Length-1);
            points[i]=origin+radius*(u*Mathf.Cos(a)+v*Mathf.Sin(a));
        }
        Line(points,color,width,life,drift);
    }
    void Burst(Vector3 origin,Color c,int count,float speed)
    {
        for(int i=0;i<count;i++){
            var dir=UnityEngine.Random.onUnitSphere;var tint=i%3==0?Gold:c;
            Line(new[]{origin+dir*.05f,origin+dir*(.09f+(i%3)*.04f)},tint,.014f,.22f+i%4*.04f,dir*speed);
        }
    }
    void Line(Vector3[] points,Color color,float width,float life,Vector3 velocity)
    {
        var go=new GameObject("Review VFX");
        var r=go.AddComponent<LineRenderer>();r.useWorldSpace=false;r.positionCount=points.Length;r.SetPositions(points);
        r.widthMultiplier=width;r.numCapVertices=3;
        r.widthCurve=new AnimationCurve(new Keyframe(0,.27f),new Keyframe(.18f,1),new Keyframe(.70f,.82f),new Keyframe(1,.20f));
        var m=new Material(glow){color=color};r.sharedMaterial=m;
        flashes.Add(new Flash{go=go,material=m,color=color,since=Time.time,life=life,velocity=velocity});
    }
    void OnGUI()
    {

    }
}
























