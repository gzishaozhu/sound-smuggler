using System.Collections;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
namespace SoundSmuggler
{
    public sealed class ChapterTransitionTest:MonoBehaviour
    {
        IEnumerator Start()
        {
            DontDestroyOnLoad(gameObject);Application.runInBackground=true;
            var lines=new List<string>();bool ok=true;
            foreach(string name in new[]{"BroadcastSpine","UnheardMuseum","VerticalSlice"})
            {
                yield return SceneManager.LoadSceneAsync(name);yield return new WaitForSeconds(2);
                int newCount=FindObjectsOfType<ChapterExpedition>().Length,oldCount=FindObjectsOfType<SoundSmugglerBootstrap>().Length;
                bool valid=name=="VerticalSlice"?oldCount==1&&newCount==0:newCount==1&&oldCount==0;
                ok&=valid;lines.Add(name+": "+valid+" chapterBootstraps="+newCount+" originalBootstraps="+oldCount);
            }
            string folder=Path.Combine(Application.dataPath,"..","ChapterValidation");Directory.CreateDirectory(folder);
            lines.Add("RESULT="+(ok?"PASS":"FAIL"));File.WriteAllLines(Path.Combine(folder,"SceneTransitions.txt"),lines);
            Debug.Log("CHAPTER_TRANSITIONS "+ok);Application.Quit(ok?0:2);
        }
    }
}
