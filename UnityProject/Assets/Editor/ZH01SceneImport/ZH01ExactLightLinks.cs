using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01ExactLightLinks
    {
        const string Path="Assets/Art/Environments/ZhouChapter01/SourceMetadata/exact_light_linking_v146.json";
        [Serializable] public class LightSource { public string name,shape;public int index;public bool linked;public float size,size_y,energy;public float[] right,up; }
        [Serializable] class ObjectMask { public string name,mask; }
        [Serializable] public class Group { public string mask;public int objects; }
        [Serializable] class Registry { public LightSource[] lights;public ObjectMask[] object_masks;public Group[] groups; }
        static Registry data;static Dictionary<string,ulong> objectMasks;static Dictionary<ulong,int> groupIds;
        public static bool Available=>File.Exists(Path);
        static void Load()
        {
            if(data!=null)return;data=JsonUtility.FromJson<Registry>(File.ReadAllText(Path));
            if(data.groups.Length>23)throw new Exception("Source light groups exceed available chapter classification IDs");
            objectMasks=data.object_masks.ToDictionary(o=>o.name,o=>ulong.Parse(o.mask));groupIds=new Dictionary<ulong,int>();for(int i=0;i<data.groups.Length;i++)groupIds[ulong.Parse(data.groups[i].mask)]=i;
        }
        public static int LayerFor(Transform source,bool water)
        {
            if(water)return 29;Load();ulong mask=0;var current=source;
            while(current){if(objectMasks.TryGetValue(current.name,out var found))mask|=found;current=current.parent;}
            if(!groupIds.TryGetValue(mask,out var group))throw new Exception("Unmapped inherited source receiver mask "+mask+" on "+source.name);
            return 8+group;
        }
        public static LightSource Source(string name){Load();return data.lights.Single(l=>l.name==name);}
        public static int GroupCount{get{Load();return data.groups.Length;}}
        public static float[] MembershipMasks()
        {
            Load();var masks=new float[33];foreach(var light in data.lights){uint bits=0;for(int g=0;g<data.groups.Length;g++)if(!light.linked||(ulong.Parse(data.groups[g].mask)&(1UL<<light.index))!=0)bits|=1u<<g;masks[light.index]=bits;}return masks;
        }
    }
}
