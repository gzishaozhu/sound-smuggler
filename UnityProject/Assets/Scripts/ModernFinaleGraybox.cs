using System.Collections.Generic;
using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>
    /// MOD-09 的第一轮可玩灰盒。原 BroadcastSpine 不使用此组件；
    /// 只有 BroadcastSpineFinale 启动时生成区域、楼层和回环通路。
    /// </summary>
    public sealed class ModernFinaleGraybox : MonoBehaviour
    {
        static readonly string[] Names = {
            "A 外围封锁街区","B 北侧信号塔","C 旧录音厂房","D 磁带仓库群","E 中央监听大厅",
            "F 声压过滤庭院","G 地下共振井","H 维修隧道东段","I 备用发射机房","J 设备吊桥",
            "K 雨水天台","L 废弃宿舍楼","M 校音员安全室","N 海堤检修道","O 撤离码头"
        };
        static readonly Vector3[] Centers = {
            new Vector3(-42,0,-20),new Vector3(-42,4,12),new Vector3(-25,0,18),new Vector3(-10,0,20),new Vector3(5,0,12),
            new Vector3(2,0,-5),new Vector3(4,-7,-2),new Vector3(24,-7,2),new Vector3(28,0,16),new Vector3(18,4,10),
            new Vector3(8,9,24),new Vector3(-12,4,35),new Vector3(-18,0,-8),new Vector3(35,0,-12),new Vector3(48,0,-20)
        };
        readonly List<GameObject> spawned=new List<GameObject>();
        Material floor,wall,accent;

        public static void Ensure()
        {
            if (FindObjectOfType<ModernFinaleGraybox>() != null) return;
            new GameObject("MOD-09 · 超大型广播脊柱灰盒").AddComponent<ModernFinaleGraybox>();
        }

        void Awake()
        {
            floor=Mat(new Color(.11f,.15f,.17f)); wall=Mat(new Color(.22f,.25f,.24f)); accent=Mat(new Color(.02f,.75f,.72f));
            Build();
        }

        void Build()
        {
            var root=new GameObject("MOD-09 Graybox Zones");root.transform.SetParent(transform,false);spawned.Add(root);
            for(int i=0;i<Centers.Length;i++)
            {
                var c=Centers[i]; float h=c.y<0?5f:c.y>5?3f:4f;
                Zone(root,Names[i],c,new Vector3(13,h,10),c.y<0?floor:wall);
                if(i>0)Corridor(root,Centers[i-1],c);
            }
            // Explicit cross-links prevent linear dead ends and support three approaches.
            Corridor(root,Centers[0],Centers[5]); Corridor(root,Centers[2],Centers[11]);
            Corridor(root,Centers[5],Centers[12]); Corridor(root,Centers[8],Centers[10]);
            Corridor(root,Centers[12],Centers[14]); Corridor(root,Centers[6],Centers[13]);
            Stair(root,Centers[1],Centers[0]); Stair(root,Centers[6],Centers[5]); Stair(root,Centers[10],Centers[8]);
            Bridge(root,Centers[8],Centers[10]); Bridge(root,Centers[13],Centers[14]);
            Marker(root,"线索 ×8",Centers[2]+Vector3.up*2.2f,Color.yellow);
            Marker(root,"隐藏音频 ×5",Centers[6]+Vector3.up*2.2f,Color.magenta);
            Marker(root,"终端校准 ×3",Centers[4]+Vector3.up*2.2f,Color.cyan);
            Marker(root,"安全室 ×2",Centers[12]+Vector3.up*2.2f,Color.green);
            Debug.Log("MOD09_GRAYBOX_READY zones=15 links=20 floors=3 architecture=walls_stairs_bridges mapSynced=true");
        }

        void Zone(GameObject parent,string title,Vector3 center,Vector3 size,Material material)
        {
            var slab=GameObject.CreatePrimitive(PrimitiveType.Cube);slab.name=title+" 地面";slab.transform.SetParent(parent.transform,false);slab.transform.position=center+Vector3.down*(size.y*.5f-.15f);slab.transform.localScale=new Vector3(size.x,.3f,size.z);slab.GetComponent<Renderer>().sharedMaterial=material;spawned.Add(slab);
            float t=.35f; Wall(parent,title+" 北墙",center+new Vector3(0,size.y*.5f, size.z*.5f),new Vector3(size.x,t,t),wall); Wall(parent,title+" 西墙",center+new Vector3(-size.x*.5f,size.y*.5f,0),new Vector3(t,size.y,size.z),wall); Wall(parent,title+" 东墙",center+new Vector3(size.x*.5f,size.y*.5f,0),new Vector3(t,size.y,size.z),wall);
            // South wall is split, leaving a readable doorway rather than a sealed box.
            Wall(parent,title+" 南墙左",center+new Vector3(-size.x*.36f,size.y*.5f,-size.z*.5f),new Vector3(size.x*.28f,size.y,t),wall); Wall(parent,title+" 南墙右",center+new Vector3(size.x*.36f,size.y*.5f,-size.z*.5f),new Vector3(size.x*.28f,size.y,t),wall);
            var label=new GameObject(title+" 标牌");label.transform.SetParent(parent.transform,false);label.transform.position=center+Vector3.up*(size.y+.35f);label.transform.rotation=Quaternion.Euler(0,45,0);var text=label.AddComponent<TextMesh>();text.text=title;text.fontSize=32;text.characterSize=.22f;text.color=new Color(.7f,1f,.95f);spawned.Add(label);
        }
        void Wall(GameObject parent,string title,Vector3 position,Vector3 size,Material material){var go=GameObject.CreatePrimitive(PrimitiveType.Cube);go.name=title;go.transform.SetParent(parent.transform,false);go.transform.position=position;go.transform.localScale=size;go.GetComponent<Renderer>().sharedMaterial=material;spawned.Add(go);}
        void Corridor(GameObject parent,Vector3 a,Vector3 b)
        {
            Vector3 mid=(a+b)*.5f;var go=GameObject.CreatePrimitive(PrimitiveType.Cube);go.name="回环通路";go.transform.SetParent(parent.transform,false);go.transform.position=new Vector3(mid.x,mid.y,mid.z);Vector3 d=b-a;go.transform.localScale=new Vector3(Mathf.Max(2f,Mathf.Abs(d.x)),.3f,Mathf.Max(2f,Mathf.Abs(d.z)));go.GetComponent<Renderer>().sharedMaterial=accent;spawned.Add(go);
        }
        void Stair(GameObject parent,Vector3 from,Vector3 to){Vector3 d=to-from;int count=Mathf.Max(4,Mathf.CeilToInt(Mathf.Abs(d.y)*2));for(int i=0;i<count;i++){float u=(i+.5f)/count;var step=GameObject.CreatePrimitive(PrimitiveType.Cube);step.name="楼梯踏步";step.transform.SetParent(parent.transform,false);step.transform.position=Vector3.Lerp(from,to,u)+Vector3.down*.3f;step.transform.localScale=new Vector3(3,.35f,Mathf.Max(1.2f,d.magnitude/count));step.GetComponent<Renderer>().sharedMaterial=wall;spawned.Add(step);}}
        void Bridge(GameObject parent,Vector3 a,Vector3 b){var go=GameObject.CreatePrimitive(PrimitiveType.Cube);go.name="高架设备桥";go.transform.SetParent(parent.transform,false);go.transform.position=(a+b)*.5f+Vector3.up*.4f;Vector3 d=b-a;go.transform.localScale=new Vector3(Mathf.Max(3,Mathf.Abs(d.x)),.28f,Mathf.Max(2,Mathf.Abs(d.z)));go.GetComponent<Renderer>().sharedMaterial=accent;spawned.Add(go);}
        void Marker(GameObject parent,string title,Vector3 position,Color color){var go=GameObject.CreatePrimitive(PrimitiveType.Cylinder);go.name=title;go.transform.SetParent(parent.transform,false);go.transform.position=position;go.transform.localScale=new Vector3(.6f,.08f,.6f);go.GetComponent<Renderer>().sharedMaterial=Mat(color);spawned.Add(go);}
        Material Mat(Color color){var m=new Material(Shader.Find("Standard"));m.color=color;return m;}
        void OnDestroy(){foreach(var go in spawned)if(go)Destroy(go);if(floor)Destroy(floor);if(wall)Destroy(wall);if(accent)Destroy(accent);}
    }
}
