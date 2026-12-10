using UnityEngine;

namespace SoundSmuggler
{
    // Uses the project's own generated test stems, not a historical recording or licensed pop song.
    // Replace these prototype timbres with approved production music without changing fragment IDs.
    public sealed class ZH01SoundSources : MonoBehaviour
    {
        public ZH01ChapterSession session;
        readonly AudioSource[] sources=new AudioSource[3];
        readonly AudioLowPassFilter[] filters=new AudioLowPassFilter[3];
        readonly RaycastHit[] hits=new RaycastHit[24];
        public void Initialize()
        {
            var targets=new[]{session.environment.mainSource,session.environment.optionalAccompaniment,session.environment.optionalRhythm};
            for(int i=0;i<3;i++)
            {
                var go=new GameObject("ZH01 prototype spatial stem "+i);go.transform.SetParent(transform);go.transform.position=targets[i].position;
                var audio=go.AddComponent<AudioSource>();audio.playOnAwake=false;audio.loop=true;audio.spatialBlend=1;audio.dopplerLevel=0;audio.minDistance=1.5f;audio.maxDistance=16;
                audio.rolloffMode=AudioRolloffMode.Linear;audio.clip=AudioClip.Create("Original prototype stem "+i,(int)(ArchiveStemPlayer.Duration*ArchiveStemPlayer.Rate),1,ArchiveStemPlayer.Rate,false);
                audio.clip.SetData(ArchiveStemPlayer.Generate(i),0);sources[i]=audio;filters[i]=go.AddComponent<AudioLowPassFilter>();audio.Play();
            }
        }
        void Update()
        {
            if(!session||!session.IsReady||!sources[0])return;
            var options=ArchiveV20Progression.ForSession(session.Rules.Data.guest).Options;
            float nearest=16;AudioSource display=null;
            for(int i=0;i<3;i++)
            {
                var source=sources[i];var delta=source.transform.position-session.playerCamera.transform.position;float distance=delta.magnitude;
                bool complete=i==0?session.Rules.MainRecorded:i==1?session.Rules.Data.accompRecorded:session.Rules.Data.rhythmRecorded;
                Vector3 origin=session.player.position+Vector3.up*1.4f;Vector3 path=source.transform.position-origin;
                int count=Physics.RaycastNonAlloc(origin,path.normalized,hits,path.magnitude,~0,QueryTriggerInteraction.Ignore);
                bool blocked=false;for(int h=0;h<count;h++)if(!hits[h].transform.IsChildOf(session.player)){blocked=true;break;}
                filters[i].cutoffFrequency=blocked?1000:6000;
                float level=options.soundVolume*(blocked?.14f:.35f)*(complete?0:1);
                source.spatialBlend=options.monoAssist?0:1;source.volume=options.monoAssist?level*Mathf.Clamp01(1-distance/16):level;
                if(!complete&&distance<nearest){nearest=distance;display=source;}
            }
            session.hud.monitoredAudio=display;
        }
        void OnDestroy(){foreach(var source in sources)if(source&&source.clip)Destroy(source.clip);}
    }
}
