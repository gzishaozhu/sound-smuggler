using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainHallVisualFinishing
    {
        public static void Apply()
        {
            var issues = new List<string>();
            try { ZH01MainHallRemainingParts.Apply(); }
            catch (Exception failure) { issues.Add(failure.ToString()); }
            try { ZH01MainApprovedDoorTimber.Apply(); }
            catch (Exception failure) { issues.Add(failure.ToString()); }
            File.WriteAllLines("D:/SoundSmuggler_Validation/ZH01DoorAudit/jueying_hall_visual_finishing_issues.txt", issues);
            foreach (string issue in issues) Debug.LogWarning(issue);
            Debug.Log("ZH01_HALL_VISUAL_FINISHING_COMPLETE issues=" + issues.Count);
        }
    }
}
