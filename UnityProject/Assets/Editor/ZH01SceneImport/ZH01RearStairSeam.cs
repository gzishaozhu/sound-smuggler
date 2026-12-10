using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01RearStairSeam
    {
        const string Chapter = "Assets/Scenes/ZhouChapter01.unity";
        const string Audit = "D:/SoundSmuggler_Validation/ZH01DoorAudit/";
        const float Top = 6.123748f;
        const float Tread = 5.875444f;

        public static void Inspect()
        {
            var scene = EditorSceneManager.OpenScene(Chapter, OpenSceneMode.Single);
            var environment = scene.GetRootGameObjects().Single(root => root.name == "ZH01_Environment").transform;
            if (!environment.Find("ZH01_StaticCollisions"))
                throw new InvalidOperationException("Chapter collision root not loaded");
            Physics.SyncTransforms();
            var samples = new List<string> { "x,z,height,normal_y,collider" };
            var buffer = new RaycastHit[64];
            for (int across = -400; across <= 400; across += 5)
            for (int depth = 13145; depth <= 13185; depth += 2)
            {
                float x = across / 100f, z = depth / 100f;
                var hit = Support(environment, x, z, buffer);
                samples.Add(FormattableString.Invariant(
                    $"{x:F2},{z:F2},{(hit.collider ? hit.point.y.ToString("R",CultureInfo.InvariantCulture) : "")},{(hit.collider ? hit.normal.y.ToString("R",CultureInfo.InvariantCulture) : "")},{(hit.collider ? hit.collider.name : "")}"));
            }
            File.WriteAllLines(Audit + "jueying_central_rear_seam_grid.csv", samples);
            Debug.Log("ZH01_CENTRAL_REAR_SEAM_MEASURED samples=" + (samples.Count-1));
            var followup = new List<string> { "route_index,point,x,authored_y,z,after_support_y,after_collider,result" };
            int restored = 0;
            foreach (var line in File.ReadLines(Audit + "jueying_central_rear_seam_before_flags.csv").Skip(1))
            {
                var values = line.Split(',').Select(value => value.Trim('"')).ToArray();
                float x = float.Parse(values[2], CultureInfo.InvariantCulture);
                float authoredY = float.Parse(values[3], CultureInfo.InvariantCulture);
                float z = float.Parse(values[4], CultureInfo.InvariantCulture);
                var hit = Support(environment, x, z, buffer);
                bool found = hit.collider && Mathf.Abs(hit.point.y-authoredY) <= .35f;
                if (found) restored++;
                string suffix = hit.collider ? FormattableString.Invariant($"{hit.point.y:R},{hit.collider.name}") : ",";
                followup.Add(string.Join(",",values.Take(5)) + "," + suffix + "," + (found ? "restored" : "still_missing"));
            }
            File.WriteAllLines(Audit + "jueying_central_rear_seam_followup.csv", followup);
            if (followup.Count != 12) throw new InvalidOperationException("Original probe list changed");
            Debug.Log($"ZH01_CENTRAL_REAR_SEAM_FOLLOWUP restored={restored}/11");
        }

        static RaycastHit Support(Transform root, float x, float z, RaycastHit[] buffer)
        {
            int count = Physics.RaycastNonAlloc(new Vector3(x, Top + .40f, z), Vector3.down, buffer, 1.25f,
                ~0, QueryTriggerInteraction.Ignore);
            if (count == buffer.Length) throw new InvalidOperationException("Rear stair contact buffer overflow");
            RaycastHit nearest = default;
            for (int i = 0; i < count; i++)
            {
                var hit = buffer[i];
                if (!hit.collider || !hit.collider.transform.IsChildOf(root) ||
                    hit.normal.y < .55f || hit.point.y < Tread - .15f || hit.collider.GetComponentInParent<ZH01HallDoor>()) continue;
                if (!nearest.collider || hit.distance < nearest.distance) nearest = hit;
            }
            return nearest;
        }
    }
}
