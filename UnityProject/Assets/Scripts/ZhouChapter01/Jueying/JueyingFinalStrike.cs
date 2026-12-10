using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

public sealed partial class ZH01JueyingActions
{
    struct StrikeBeat
    {
        public float time;
        public Transform socket;
    }

    readonly List<StrikeBeat>[] strikeBeats = new List<StrikeBeat>[16];
    int strikeBeatCursor;

    void MeasureFinalStrike(int index, AnimationClip clip)
    {
        bool kick = index == Kick1;
        var leftOrigin = anim.GetBoneTransform(kick ? HumanBodyBones.LeftUpperLeg : HumanBodyBones.LeftUpperArm);
        var rightOrigin = anim.GetBoneTransform(kick ? HumanBodyBones.RightUpperLeg : HumanBodyBones.RightUpperArm);
        var leftSocket = kick ? leftFoot : leftHand;
        var rightSocket = kick ? rightFoot : rightHand;
        var scores = new List<float>();
        var times = new List<float>();
        var sockets = new List<Transform>();
        var csv = new System.Text.StringBuilder("seconds,leftReach,rightReach\n");
        float maximum = 0;
        for (float time = .16f; time < clip.length - .04f; time += 1f / 60f)
        {
            anim.SetInteger("State", StateFor(index));
            anim.Play("Base Layer." + Names[index], 0, time / clip.length);
            anim.Update(0);
            Vector3 left = leftSocket.position - leftOrigin.position;
            Vector3 right = rightSocket.position - rightOrigin.position;
            float leftScore = Vector3.ProjectOnPlane(left, Vector3.up).magnitude;
            float rightScore = Vector3.ProjectOnPlane(right, Vector3.up).magnitude;
            if (kick)
            {
                leftScore += Mathf.Max(0, left.y + .30f) * .18f;
                rightScore += Mathf.Max(0, right.y + .30f) * .18f;
            }
            float score = Mathf.Max(leftScore, rightScore);
            maximum = Mathf.Max(maximum, score);
            scores.Add(score);
            times.Add(time);
            sockets.Add(leftScore > rightScore ? leftSocket : rightSocket);
            csv.AppendFormat(CultureInfo.InvariantCulture, "{0:F4},{1:F4},{2:F4}\n", time, leftScore, rightScore);
        }
        int lastPeak = 0;
        for (int i = 1; i < scores.Count - 1; i++)
        {
            if (scores[i] >= maximum * .85f && scores[i] >= scores[i - 1] && scores[i] > scores[i + 1])
                lastPeak = i;
        }
        if (lastPeak == 0)
            lastPeak = scores.IndexOf(maximum);
        finalStrikeTimes[index] = times[lastPeak];
        finalStrikeSockets[index] = sockets[lastPeak];
        var beats = new List<StrikeBeat>();
        if (kick)
        {
            beats.Add(FindStrikeBeat(times,scores,sockets,clip.length*.25f,clip.length*.46f));
        }
        else
        {
            beats.Add(FindStrikeBeat(times,scores,sockets,clip.length*.40f,clip.length*.53f));
            beats.Add(FindStrikeBeat(times,scores,sockets,clip.length*.56f,clip.length*.68f));
        }
        beats.Add(new StrikeBeat {time=times[lastPeak],socket=sockets[lastPeak]});
        strikeBeats[index] = beats;
        Debug.Log($"JUEYING_FINAL_STRIKE {Names[index]} clipLength={clip.length:F3} time={times[lastPeak]:F3} socket={sockets[lastPeak].name}");
        if (capture)
            File.WriteAllText(Path.Combine(Application.dataPath, "FinalStrike_" + Names[index] + ".csv"), csv.ToString());
    }

    static StrikeBeat FindStrikeBeat(List<float> times,List<float> scores,List<Transform> sockets,
        float start,float end)
    {
        int peak=0;
        float best=float.NegativeInfinity;
        for(int i=0;i<times.Count;i++)
        {
            if(times[i]>=start&&times[i]<=end&&scores[i]>best)
            {
                peak=i;
                best=scores[i];
            }
        }
        return new StrikeBeat {time=times[peak],socket=sockets[peak]};
    }

    void UpdateStrikeBeats(float elapsed)
    {
        if(muted||(selected!=Punch2&&selected!=Kick1))return;
        var beats=strikeBeats[selected];
        while(strikeBeatCursor<beats.Count&&elapsed>=beats[strikeBeatCursor].time)
        {
            var beat=beats[strikeBeatCursor];
            bool kick=selected==Kick1;
            Vector3 point;
            Vector3 axis;
            if(kick)
            {
                point=BootContact(beat.socket);
                axis=(point-beat.socket.position+actor.transform.forward*.12f).normalized;
            }
            else
            {
                var fingers=anim.GetBoneTransform(beat.socket==rightHand?
                    HumanBodyBones.RightMiddleProximal:HumanBodyBones.LeftMiddleProximal);
                point=fingers?fingers.position:beat.socket.position;
                axis=StrikeAxis(beat.socket.position,actor.transform.forward);
            }
            bool final=strikeBeatCursor==beats.Count-1;
            string effect=EmitDistinctBeat(point,axis,kick,strikeBeatCursor);
            Debug.Log($"JUEYING_CHAIN_EMIT {Names[selected]} beat={strikeBeatCursor+1}/{beats.Count} time={elapsed:F3} socket={beat.socket.name} effect={effect}");
            strikeBeatCursor++;
            if(final)emitted=true;
        }
    }
}
