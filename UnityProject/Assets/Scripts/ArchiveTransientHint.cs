using UnityEngine;
using UnityEngine.UI;

namespace SoundSmuggler
{
    // Uses scaled time: reading a pause menu never consumes a notification.
    public sealed class ArchiveTransientHint : MonoBehaviour
    {
        Text label;
        string previous;
        float shownAt;
        void Awake(){label=GetComponent<Text>();}
        void LateUpdate()
        {
            if(!label)return;
            // Distance counters must not continuously restart a toast.
            string signature=System.Text.RegularExpressions.Regex.Replace(label.text,@"\d+","#");
            if(signature!=previous){previous=signature;shownAt=Time.time;}
            float age=Time.time-shownAt;
            Color color=label.color;color.a=1-Mathf.Clamp01((age-4f)/.6f);label.color=color;
        }
    }
}
