using System.Collections.Generic;
using UnityEngine;

// Local-space geometry: curved shell, bevelled ribs and independently moving crystals.
[DefaultExecutionOrder(200)]
public sealed class JueyingCrystalVfx30 : MonoBehaviour
{
    sealed class Piece { public Transform transform; public Vector3 position; public Quaternion rotation; public float phase,amplitude; public bool crystal; }
    readonly List<Material> materials=new List<Material>();
    readonly List<Mesh> meshes=new List<Mesh>();
    readonly List<GameObject> shoulderOverlays=new List<GameObject>();
    readonly List<Piece> pieces=new List<Piece>();
    Transform anchor;
    Vector3 anchorAt,origin;
    Quaternion anchorRotation,orientation;
    Shader shader;
    float since,duration;
    bool shoulder;
    int side;
    static readonly Color Gold30=new Color(.88f,.43f,.29f,.96f);
    static readonly Color Glow30=new Color(1.48f,.85f,.66f,.77f);
    static readonly Color Ruby30=new Color(.64f,.045f,.12f,.67f);

    public void Initialize(Transform socket,Vector3 position,Quaternion rotation,bool isShoulder,int direction)
    {
        anchor=socket;anchorAt=socket.position;anchorRotation=socket.rotation;
        origin=position;orientation=rotation;shoulder=isShoulder;side=direction;
        duration=shoulder?2.4f:3f;since=Time.time;
        transform.SetPositionAndRotation(position,rotation);
        shader=Resources.Load<Shader>("JueyingCrystalSurface30");
        if(!shader||!shader.isSupported)throw new System.InvalidOperationException("Crystal VFX surface shader unavailable");
        if(shoulder)BuildShoulder();else BuildShield();
        Debug.Log($"JUEYING_CRYSTAL30 {(shoulder?"Shoulder":"Guard")} meshes={meshes.Count} duration={duration:F2} anchor={socket.name}");
    }

    Transform MeshPart(string label,Vector3[] vertices,int[] triangles,Vector2[] uv,Color color,int kind,float phase=0,float hover=0)
    {
        foreach(var v in vertices)
            if(float.IsNaN(v.sqrMagnitude)||float.IsInfinity(v.sqrMagnitude))
                throw new System.InvalidOperationException("Non-finite crystal VFX geometry: "+label);
        var mesh=new Mesh{name=label};mesh.vertices=vertices;mesh.triangles=triangles;mesh.uv=uv;mesh.RecalculateNormals();mesh.RecalculateBounds();meshes.Add(mesh);
        var mat=new Material(shader){color=color};mat.SetFloat("_Kind",kind);mat.SetFloat("_Visibility",0);
        if(kind==1)mat.SetTexture("_MainTex",Resources.Load<Texture2D>("Jueying_CrystalInlay30"));
        if(kind==4)
        {
            var art=Resources.Load<Texture2D>("Jueying_AegisFace30");
            if(!art)throw new System.InvalidOperationException("Approved aegis artwork missing");
            mat.SetTexture("_MainTex",art);
        }
        materials.Add(mat);
        var go=new GameObject(label);go.transform.SetParent(transform,false);
        go.AddComponent<MeshFilter>().sharedMesh=mesh;go.AddComponent<MeshRenderer>().sharedMaterial=mat;
        pieces.Add(new Piece{transform=go.transform,position=Vector3.zero,rotation=Quaternion.identity,phase=phase,amplitude=hover,crystal=kind==3});
        return go.transform;
    }

    void Tube(string label,Vector3[] points,float radius,Color color,float phase=0)
    {
        const int sides=5;
        var verts=new Vector3[points.Length*sides];var uv=new Vector2[verts.Length];var tri=new int[(points.Length-1)*sides*6];
        for(int i=0;i<points.Length;i++)
        {
            var tangent=(points[Mathf.Min(i+1,points.Length-1)]-points[Mathf.Max(i-1,0)]).normalized;
            var a=Vector3.Cross(tangent,Vector3.forward).normalized;if(a.sqrMagnitude<.01f)a=Vector3.right;
            var b=Vector3.Cross(tangent,a).normalized;
            float u=i/(points.Length-1f);float taper=Mathf.Lerp(.25f,1f,Mathf.Sin(u*Mathf.PI));
            for(int j=0;j<sides;j++)
            {
                float angle=j*Mathf.PI*2/sides;int k=i*sides+j;
                verts[k]=points[i]+(a*Mathf.Cos(angle)+b*Mathf.Sin(angle))*radius*taper;uv[k]=new Vector2(u,j/(sides-1f));
                if(i==points.Length-1)continue;
                int t=(i*sides+j)*6,n=i*sides+(j+1)%sides;
                tri[t]=k;tri[t+1]=n;tri[t+2]=k+sides;tri[t+3]=n;tri[t+4]=n+sides;tri[t+5]=k+sides;
            }
        }
        MeshPart(label,verts,tri,uv,color,2,phase);
    }

    Vector3 ShieldPoint(float u,float lateral,float z=0)
    {
        float y=(u-.5f)*1.38f;
        return new Vector3(lateral*Mathf.Pow(Mathf.Max(0,Mathf.Sin(u*Mathf.PI)),.78f)+.045f*(u-.5f),y,z+.10f*Mathf.Sin(u*Mathf.PI));
    }

    void Blade(string label,Vector3[] path,float width,float depth,Color color,float phase,float hover=0,bool ruby=false)
    {
        const int profile=4;
        var vertices=new Vector3[path.Length*profile];var uv=new Vector2[vertices.Length];var indices=new int[(path.Length-1)*24];
        var highlight=new Vector3[path.Length];
        for(int i=0;i<path.Length;i++)
        {
            float u=i/(path.Length-1f);float taper=Mathf.Pow(Mathf.Max(0,Mathf.Sin(u*Mathf.PI)),.68f);
            var tangent=(path[Mathf.Min(i+1,path.Length-1)]-path[Mathf.Max(0,i-1)]).normalized;
            var across=Vector3.Cross(tangent,Vector3.forward).normalized;
            vertices[4*i]=path[i]+across*width*taper;
            vertices[4*i+1]=path[i]+Vector3.forward*depth*taper;
            vertices[4*i+2]=path[i]-across*width*taper;
            vertices[4*i+3]=path[i]-Vector3.forward*depth*.35f*taper;
            highlight[i]=vertices[4*i+1]+Vector3.forward*.001f;
            for(int j=0;j<4;j++)
            {
                uv[4*i+j]=new Vector2(u,j/3f);
                if(i==path.Length-1)continue;
                int k=(i*4+j)*6,a=i*4+j,b=i*4+(j+1)%4;
                indices[k]=a;indices[k+1]=b;indices[k+2]=a+4;indices[k+3]=b;indices[k+4]=b+4;indices[k+5]=a+4;
            }
        }
        MeshPart(label,vertices,indices,uv,color,ruby?3:1,phase,hover);
        // Edge thread shares the same hover phase as its bevelled parent surface.
        int first=pieces.Count;Tube(label+" fine luminous ridge",highlight,.0019f,Glow30,phase);
        pieces[first].amplitude=hover;
    }

    void Gem(Vector3 center,Vector3 direction,float length,float width,float phase)
    {
        var along=direction.normalized;var across=Vector3.Cross(along,Vector3.forward).normalized;
        var points=new[]{center-along*length*.5f,center+across*width,center+Vector3.forward*width*.7f,center-across*width,center-Vector3.forward*width*.7f,center+along*length*.5f};
        var tri=new[]{0,1,2,0,2,3,0,3,4,0,4,1,5,2,1,5,3,2,5,4,3,5,1,4};
        var uv=new[]{new Vector2(0,.5f),new Vector2(.4f,0),new Vector2(.4f,.5f),new Vector2(.4f,1),new Vector2(.4f,.5f),new Vector2(1,.5f)};
        MeshPart("Floating garnet prism",points,tri,uv,Ruby30,3,phase,.007f);
    }

    void Cloud(Vector3 center,float scale)
    {
        // Two interlocking spiral lobes and a long tapered trailing flourish.
        for(int lobe=0;lobe<2;lobe++)
        {
            var path=new Vector3[65];
            for(int i=0;i<path.Length;i++)
            {
                float u=i/(path.Length-1f),angle=u*8.4f;
                float radius=scale*(.46f-.40f*u);
                path[i]=center+new Vector3((lobe*.45f+Mathf.Cos(angle)*radius/scale)*scale,Mathf.Sin(angle)*radius*.69f,lobe*.001f);
            }
            Tube("Engraved cloud spiral",path,.00115f,new Color(1.02f,.57f,.33f,.57f));
        }
        var tail=new Vector3[41];
        for(int i=0;i<tail.Length;i++){float u=i/40f;tail[i]=center+new Vector3(scale*(.28f+u*1.7f),-scale*(.28f+Mathf.Sin(u*4.5f)*.12f),0);}
        Tube("Cloud trailing hairline",tail,.0011f,new Color(.96f,.51f,.29f,.50f));
    }

    void BuildShield()
    {
        const int rings=20,segments=96;
        var vertices=new Vector3[(rings+1)*(segments+1)];var uv=new Vector2[vertices.Length];var tri=new int[rings*segments*6];
        for(int r=0;r<=rings;r++)for(int a=0;a<=segments;a++)
        {
            float radius=r/(float)rings,angle=a*Mathf.PI*2/segments;
            float x=Mathf.Sin(angle)*.43f*radius,y=Mathf.Cos(angle)*.68f*radius;
            int k=r*(segments+1)+a;vertices[k]=new Vector3(x,y,.21f*(1-radius*radius));uv[k]=new Vector2(x/.86f+.5f,y/1.36f+.5f);
            if(r==rings||a==segments)continue;
            int t=(r*segments+a)*6,n=k+segments+1;
            tri[t]=k;tri[t+1]=k+1;tri[t+2]=n;tri[t+3]=k+1;tri[t+4]=n+1;tri[t+5]=n;
        }
        MeshPart("Convex translucent garnet energy membrane",vertices,tri,uv,new Color(.52f,.035f,.095f,.28f),0);
        const int columns=28,rows=40;
        var face=new Vector3[(columns+1)*(rows+1)];var faceUv=new Vector2[face.Length];var faceTri=new int[columns*rows*6];
        for(int y=0;y<=rows;y++)for(int x=0;x<=columns;x++)
        {
            float u=x/(float)columns,v=y/(float)rows;int k=y*(columns+1)+x;
            face[k]=new Vector3((u-.5f)*.98f,(v-.5f)*1.44f,.12f*(1-Mathf.Pow(u*2-1,2))-.095f);
            faceUv[k]=new Vector2(u,v);
            if(x==columns||y==rows)continue;
            int t=(y*columns+x)*6,n=k+columns+1;
            faceTri[t]=k;faceTri[t+1]=k+1;faceTri[t+2]=n;faceTri[t+3]=k+1;faceTri[t+4]=n+1;faceTri[t+5]=n;
        }
        MeshPart("Approved sculpted aegis face on curved shell",face,faceTri,faceUv,new Color(1.18f,1.08f,1.04f,.94f),4);
        float[] offsets={-.42f,.45f};
        for(int rib=0;rib<offsets.Length;rib++)
        {
            var path=new Vector3[73];
            float from=.025f+rib*.031f,to=.91f+rib*.018f;
            for(int i=0;i<path.Length;i++)
            {
                float u=Mathf.Lerp(from,to,i/72f);
                path[i]=ShieldPoint(u,offsets[rib],rib%2==0?.025f:.15f);
                path[i].x+=(rib-2)*.027f+Mathf.Cos(u*Mathf.PI)*.055f;
            }
            // A dark ruby spine, bevelled gilt edge and hairline occupy separate depths.
            Blade("Garnet inlay spine "+rib,path,.018f,.014f,new Color(.53f,.10f,.16f,.24f),rib*.75f,.006f);
            var edge=new Vector3[path.Length];
            for(int i=0;i<path.Length;i++)edge[i]=path[i]+new Vector3(.013f,0,-.013f);
            Blade("Suspended rose gold crescent "+rib,edge,.008f,.009f,new Color(.88f,.43f,.29f,.24f),rib*.75f,.006f);
            for(int j=0;j<2;j++)
            {
                int sample=18+j*35;
                var root=path[sample];
                var thorn=new Vector3[25];
                for(int k=0;k<thorn.Length;k++){float s=k/24f;thorn[k]=root+new Vector3((rib%2==0?1:-1)*.065f*Mathf.Sin(s*2.2f),s*.105f,-s*.035f);}
                Blade("Crescent swept barb",thorn,.016f,.010f,Gold30,rib*.75f,.006f);
                Gem(root+Vector3.forward*.018f,Vector3.up,.055f,.012f,rib+j);
                // Fine intertwined scrolls engraved along the broad crescent face.
                for(int scroll=0;scroll<3;scroll++)
                {
                    var decoration=path[12+scroll*21]-Vector3.forward*.022f;
                    Cloud(decoration,.017f);
                }
            }
        }
        for(int i=0;i<5;i++)
        {
            var arc=new Vector3[91];
            for(int j=0;j<arc.Length;j++)
            {
                float u=j/90f,angle=-2.4f+u*(.80f+i*.07f)+i*1.02f;
                arc[j]=new Vector3(Mathf.Sin(angle)*(.49f+i*.014f),Mathf.Cos(angle)*(.72f+i*.008f),.05f+Mathf.Sin(angle*2+i)*.075f);
            }
            Tube("Orbiting wine red energy filament",arc,.0038f+i*.0004f,new Color(1.12f,.25f,.35f,.19f),i);
        }
        for(int i=0;i<14;i++)
        {
            float a=i*2.39996f;var p=new Vector3(Mathf.Sin(a)*(.48f+.025f*(i%3)),Mathf.Cos(a)*(.74f+.014f*(i%4)),.08f+.045f*(i%3));
            Gem(p,new Vector3(.4f+Mathf.Cos(a),1,0),.032f+(i%3)*.008f,.008f,i*.71f);
        }
    }

    void BuildShoulder()
    {
        var animator=anchor.GetComponentInParent<Animator>();
        foreach(var skin in animator.GetComponentsInChildren<SkinnedMeshRenderer>())
        {
            if(!skin.enabled||skin.gameObject.name=="Shoulder conformal glow31")continue;
            var go=new GameObject("Shoulder conformal glow31");
            go.transform.SetParent(skin.transform,false);
            var overlay=go.AddComponent<SkinnedMeshRenderer>();
            overlay.sharedMesh=skin.sharedMesh;overlay.bones=skin.bones;overlay.rootBone=skin.rootBone;
            overlay.localBounds=skin.localBounds;overlay.updateWhenOffscreen=true;
            var mat=new Material(shader){color=new Color(1,.6f,.4f,.82f)};
            mat.SetFloat("_Kind",5);mat.SetFloat("_Visibility",0);
            mat.SetTexture("_MainTex",skin.sharedMaterial.mainTexture);
            var slots=new Material[skin.sharedMesh.subMeshCount];
            for(int i=0;i<slots.Length;i++)slots[i]=mat;
            overlay.sharedMaterials=slots;materials.Add(mat);shoulderOverlays.Add(go);
        }
        Debug.Log("JUEYING_SHOULDER33 armourInlayLayers="+shoulderOverlays.Count);
    }    void LateUpdate()
    {
        if(!anchor){Destroy(gameObject);return;}
        float age=Time.time-since,t=age/duration;
        if(t>=1){Destroy(gameObject);return;}
        var delta=shoulder?anchor.rotation*Quaternion.Inverse(anchorRotation):Quaternion.identity;
        transform.SetPositionAndRotation(anchor.position+delta*(origin-anchorAt),delta*orientation);
        float reveal=Mathf.SmoothStep(0,1,age/.20f),fade=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.76f,1,t));
        foreach(var mat in materials){mat.SetFloat("_Age",age);mat.SetFloat("_Visibility",reveal*fade);if(shoulder)mat.SetVector("_ShoulderPoint",anchor.position);}
        foreach(var p in pieces)
        {
            float hover=Mathf.Sin(age*1.9f+p.phase)*p.amplitude;
            float disperse=p.crystal?Mathf.SmoothStep(0,1,Mathf.InverseLerp(.82f,1,t))*.035f:0;
            p.transform.localPosition=p.position+new Vector3(hover*.35f+Mathf.Sin(p.phase)*disperse,hover+disperse*.8f,hover*.7f);
            if(p.crystal)p.transform.localRotation=p.rotation*Quaternion.AngleAxis(Mathf.Sin(age*1.5f+p.phase)*2.2f,Vector3.up);
        }
        float open=Mathf.SmoothStep(0,1,age/.24f);
        transform.localScale=shoulder?Vector3.one:new Vector3(Mathf.Lerp(.86f,1,open),Mathf.Lerp(.94f,1,open),Mathf.Lerp(.7f,1,open));
    }

    void OnDestroy(){foreach(var go in shoulderOverlays)if(go)Destroy(go);foreach(var m in materials)if(m)Destroy(m);foreach(var mesh in meshes)if(mesh)Destroy(mesh);}
}



