using UnityEngine;
namespace SoundSmuggler
{
    public struct AcousticRecipe
    {
        public int band, rhythm, intensity;
        public static readonly string[] Rhythms={"持续","脉冲","短令"};
        public static readonly string[] Intensities={"轻声","常规","强声"};
        public static AcousticRecipe For(int chapter,int node)
        {
            return new AcousticRecipe {band=chapter==2?node+1:3-node,rhythm=chapter==2?node:(node+1)%3,intensity=chapter==2?(node==2?3:node+1):(node==0?1:2)};
        }
        public string Description => "声轨 "+band+" · "+Rhythms[rhythm]+" · "+Intensities[intensity-1];
        public bool Matches(int selectedBand,int selectedRhythm,int selectedIntensity) => band==selectedBand&&rhythm==selectedRhythm&&intensity==selectedIntensity;
        public AudioClip Clip(bool mono=false)
        {
            const int rate=22050;int count=rate*2;bool contrast=band==2&&rhythm==1;int channels=contrast&&!mono?2:1;var data=new float[count*channels];float frequency=band==1?165:band==2?330:660;
            for(int i=0;i<count;i++)
            {
                float t=(float)i/rate;
                float envelope=rhythm==0?1:rhythm==1?(Mathf.Repeat(t,.5f)<.22f?1:0):((t<.12f||t>.24f&&t<.36f||t>.60f&&t<.88f)?1:0);
                float fade=Mathf.Min(1,Mathf.Min(t/.03f,(2-t)/.08f));
                float target=Mathf.Sin(t*frequency*Mathf.PI*2)*envelope*fade*(.10f+intensity*.06f);
                float interference=contrast?Mathf.Sin(t*165*Mathf.PI*2)*fade*.07f:0;
                if(channels==2){data[i*2]=target;data[i*2+1]=interference;}else data[i]=target+interference;
            }
            var clip=AudioClip.Create("声纹样本 "+Description,count,channels,rate,false);clip.SetData(data,0);return clip;
        }
    }
}
