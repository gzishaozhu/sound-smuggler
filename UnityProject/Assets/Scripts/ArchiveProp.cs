using UnityEngine;
namespace SoundSmuggler
{
    public sealed class ArchiveProp:MonoBehaviour
    {
        Renderer[] lamps;
        MaterialPropertyBlock properties;
        Vector3 rest;
        bool held;
        float impulse;
        public static ArchiveProp Place(string asset,Transform parent,Vector3 position,Quaternion rotation,float height,bool handheld=false)
        {
            var prefab=Resources.Load<GameObject>("ArchiveProps/"+asset);
            if(!prefab){Debug.LogError("Missing authored prop "+asset);return null;}
            var model=Instantiate(prefab,parent,false);model.name="Authored "+asset;model.transform.localPosition=position;model.transform.localRotation=rotation*Quaternion.Euler(0,180,0);model.transform.localScale=Vector3.one*height;
            var prop=model.AddComponent<ArchiveProp>();prop.held=handheld;prop.rest=position;
            prop.lamps=System.Array.FindAll(model.GetComponentsInChildren<Renderer>(),r=>r.name.Contains("Amber")||r.name.Contains("Cyan"));prop.properties=new MaterialPropertyBlock();return prop;
        }
        public void Signal(float charge,bool complete)
        {
            foreach(var lamp in lamps)
            {
                Color tint=complete?new Color(.24f,.65f,.43f):lamp.sharedMaterial.color;
                properties.SetColor("_EmissionColor",tint*(complete?.65f:.2f+charge*.8f));lamp.SetPropertyBlock(properties);
            }
        }
        void Update()
        {
            if(!held||!ArchiveFrontEnd.Active||ArchiveFrontEnd.Instance.Paused)return;
            if(Input.GetKeyDown(KeyCode.Q)||Input.GetKeyDown(KeyCode.E))impulse=1;
            impulse=Mathf.MoveTowards(impulse,0,Time.deltaTime*2);
            float moving=Mathf.Clamp01(Mathf.Abs(Input.GetAxisRaw("Horizontal"))+Mathf.Abs(Input.GetAxisRaw("Vertical")));
            transform.localPosition=rest+new Vector3(Mathf.Sin(Time.time*7)*.004f*moving,Mathf.Sin(Time.time*14)*.003f*moving+impulse*.018f,-impulse*.025f);
            var chapter=FindObjectOfType<ChapterExpedition>();Signal(chapter?chapter.Calibration01:impulse,false);
        }
    }
}
