using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using SoundSmuggler.EnvironmentArt;
using UnityEngine;

namespace SoundSmuggler
{
    public sealed partial class ZH01InitializationProof
    {
        static bool HallDoorRouteRequested => Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01HallDoorRoute") >= 0;

        IEnumerator HallDoorRouteEvidence(ZH01ChapterSession session)
        {
            var doors = session.environment.GetComponentsInChildren<ZH01HallDoor>();
            if (!Check(doors.Length == 2, "two hall door groups present in the actual chapter")) yield break;
            bool captureInteriors = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01CaptureHallInterior") >= 0 ||
                session.environment.transform.Find("ZH01 Central Hall Interior") != null ||
                session.environment.transform.Find("ZH01 Waterside Hall Interior") != null;
            if (captureInteriors)
            {
                foreach (var hall in new[] { (name: "Central", count: 373), (name: "Waterside", count: 254) })
                {
                    var room = session.environment.transform.Find("ZH01 " + hall.name + " Hall Interior");
                    int count = room ? room.GetComponentsInChildren<MeshRenderer>()
                        .Count(renderer => renderer.enabled && renderer.GetComponent<MeshFilter>()?.sharedMesh != null) : 0;
                    if (!Check(count == hall.count, $"{hall.name} actual chapter interior renders {count}/{hall.count} parts"))
                        yield break;
                }
            }
            var motor = session.player.GetComponent<ZH01PlayerMotor>();
            var mode = session.GetComponent<ZH01PerformanceMode>();
            if (!Check(motor && motor.fullBodyVisual &&
                motor.fullBodyVisual.name.StartsWith("JueyingV02", StringComparison.Ordinal) &&
                motor.fullBodyVisual.GetComponent<ZH01JueyingActions>(),
                "door route uses Jueying V02 with effects")) yield break;
            session.hud.autoPauseOnFocusLost = false;
            session.hud.CloseModal();
            motor.suppressPhysicalInput = true;
            Application.runInBackground = true;
            Screen.SetResolution(1600, 900, FullScreenMode.Windowed);
            float timeout = Time.realtimeSinceStartup + 12f;
            while ((Screen.width != 1600 || Screen.height != 900) &&
                   Time.realtimeSinceStartup < timeout) yield return null;
            yield return new WaitForSecondsRealtime(1f);
            if (!Check(Screen.width == 1600 && Screen.height == 900 &&
                session.playerCamera.pixelWidth == 1600 && session.playerCamera.pixelHeight == 900,
                "door route output is 1600x900")) yield break;
            if (!Check(motor && mode, "player motor and quality selector present")) yield break;
            var rows = new List<string> { "hall,quality,direction,frames,average_fps,worst_frame_ms,arrived" };
            foreach (bool low in new[] { false, true })
            {
                mode.SetActive(low);
                yield return new WaitForSecondsRealtime(2f);
                foreach (var hall in new[] { (name: "central", x: -4f, y: 6.25f, z: 110f),
                    (name: "waterside", x: 2.88f, y: 14.18f, z: 462.24f) })
                {
                    var door = doors.Single(d => d.name.IndexOf(hall.name, StringComparison.OrdinalIgnoreCase) >= 0);
                    string label = hall.name + (low ? "_low" : "_original");
                    foreach (int direction in new[] { 1, -1 })
                    {
                        var origin = new Vector3(hall.x, hall.y, hall.z - 1.65f * direction);
                        var end = new Vector3(hall.x, hall.y, hall.z + 1.65f * direction);
                        if (!Check(Physics.Raycast(origin + Vector3.up * .4f, Vector3.down, out var support, .9f,
                            ~0, QueryTriggerInteraction.Ignore), label + " route origin has physical support")) continue;
                        motor.RestoreCheckpoint(support.point + Vector3.up * .015f);
                        motor.AimAt(new Vector3(hall.x, hall.y + 1.4f, hall.z));
                        yield return null;
                        if (door.FullyClosed)
                        {
                            if (!Check(session.TryInteractFocused() && door.OpeningRequested, label + " normal interaction opens door")) continue;
                            float deadline = Time.realtimeSinceStartup + 12f;
                            while (!door.FullyOpen && Time.realtimeSinceStartup < deadline) yield return null;
                            if (!Check(door.FullyOpen, label + " animated door reaches open stop")) continue;
                            yield return Capture("door_" + label + "_opened");
                        }
                        var durations = new List<float>();
                        float start = Time.realtimeSinceStartup;
                        while ((end.z - motor.transform.position.z) * direction > .12f &&
                            Time.realtimeSinceStartup - start < 12f)
                        {
                            motor.Drive(Vector3.forward * direction, 2.4f, false, Time.deltaTime);
                            yield return null;
                            durations.Add(Time.unscaledDeltaTime);
                            if (motor.transform.position.y < hall.y - .55f) break;
                        }
                        bool arrived = (end.z - motor.transform.position.z) * direction <= .12f &&
                            motor.transform.position.y >= hall.y - .55f;
                        float elapsed = durations.Sum();
                        float fps = elapsed > 0 ? durations.Count / elapsed : 0;
                        float worst = durations.Count > 0 ? durations.Max() * 1000 : 0;
                        rows.Add(FormattableString.Invariant($"{hall.name},{(low ? "low" : "original")},{direction},{durations.Count},{fps:F2},{worst:F2},{arrived}"));
                        Check(arrived, label + " physical walk direction " + direction);
                        if (arrived && direction == 1 && captureInteriors)
                        {
                            motor.AimAt(new Vector3(hall.x, hall.y + 1.65f, hall.z + 12f));
                            yield return Capture("interior_" + label + "_from_threshold");
                            float stopZ = hall.z + 4.5f;
                            float interiorDeadline = Time.realtimeSinceStartup + 10f;
                            while (motor.transform.position.z < stopZ - .12f &&
                                motor.transform.position.y >= hall.y - .55f &&
                                Time.realtimeSinceStartup < interiorDeadline)
                            {
                                motor.Drive(Vector3.forward, 2.4f, false, Time.deltaTime);
                                yield return null;
                            }
                            bool reachedInterior = motor.transform.position.z >= stopZ - .12f &&
                                motor.transform.position.y >= hall.y - .55f;
                            Check(reachedInterior, label + " walks 4.5 metres beyond the front door");
                            if (reachedInterior)
                                yield return Capture("interior_" + label + "_from_inside");
                        }
                    }
                    motor.AimAt(new Vector3(hall.x, hall.y + 1.4f, hall.z));
                    yield return null;
                    if (door.FullyOpen && Check(session.TryInteractFocused() && !door.OpeningRequested, label + " normal interaction closes door"))
                    {
                        float deadline = Time.realtimeSinceStartup + 12f;
                        while (!door.FullyClosed && Time.realtimeSinceStartup < deadline) yield return null;
                        Check(door.FullyClosed, label + " animated door reaches closed stop");
                        yield return Capture("door_" + label + "_closed");
                        if (door.FullyClosed)
                        {
                            var closedOrigin = motor.transform.position;
                            float attemptedDistance = 0;
                            float blockDeadline = Time.realtimeSinceStartup + 4f;
                            while (attemptedDistance < 3f && Time.realtimeSinceStartup < blockDeadline)
                            {
                                float dt = Mathf.Min(Time.deltaTime, 1f / 3f);
                                motor.Drive(Vector3.forward, 2.4f, false, dt);
                                attemptedDistance += 2.4f * dt;
                                yield return null;
                            }
                            var controller = motor.Controller;
                            var center = motor.transform.TransformPoint(controller.center);
                            float half = Mathf.Max(0, controller.height * .5f - controller.radius);
                            bool doorContact = Physics.CapsuleCastAll(center - Vector3.up * half,
                                center + Vector3.up * half, controller.radius, Vector3.forward,
                                1f, ~0, QueryTriggerInteraction.Ignore)
                                .Any(hit => hit.collider && hit.collider.transform.IsChildOf(door.transform));
                            Check(attemptedDistance >= 2.5f && session.Rules.Alive && !session.Rules.Frozen &&
                                motor.transform.position.z > closedOrigin.z + .3f &&
                                motor.transform.position.z < hall.z + .15f && doorContact,
                                label + " actual closed door blocks a physical walking attempt");
                            yield return Capture("door_" + label + "_closed_walk_blocked");
                            motor.RestoreCheckpoint(closedOrigin);
                            motor.AimAt(new Vector3(hall.x, hall.y + 1.4f, hall.z));
                            yield return null;
                        }
                        var occlusion = session.environment.GetComponent<ZH01ClosedDoorOcclusion>();
                        if (Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01DoorOcclusionCompare") >= 0)
                        {
                            if (!Check(occlusion && occlusion.AuthoredOpaqueTriangles > 0,
                                label + " uses actual opaque door geometry for culling")) continue;
                            bool benchmarkOcclusion = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01DoorOcclusionBenchmark") >= 0;
                            if (benchmarkOcclusion)
                            {
                                occlusion.enabledForValidation = false;
                                yield return IdlePerformanceEvidence("door_" + label + "_closed_A_baseline.txt", 90);
                                yield return Capture("door_" + label + "_closed_A_baseline_warmed");
                            }
                            occlusion.enabledForValidation = true;
                            yield return new WaitForSecondsRealtime(2f);
                            if (benchmarkOcclusion)
                                yield return IdlePerformanceEvidence("door_" + label + "_closed_B_actual_triangles.txt", 90);
                            yield return Capture("door_" + label + "_closed_occlusion_candidate");
                            var rooms = session.environment.GetComponentsInChildren<ZH01HallInteriorVisibility>();
                            int hiddenInteriors = rooms.Sum(room => room.LastMainCameraHiddenCount);
                            int inFrustum = rooms.Sum(room => room.LastMainCameraFrustumCount);
                            Debug.Log("ZH01_DOOR_OCCLUSION_CANDIDATE " + label + " rejected=" + occlusion.RejectedBounds +
                                " hidden_interior_renderers=" + hiddenInteriors + " interior_in_frustum=" + inFrustum +
                                " active_leaf_cones=" + occlusion.ActiveLeafCones);
                            Check(hiddenInteriors > 0 && occlusion.ActiveLeafCones > 0,
                                label + " closed leaf hides fully covered geometry");
                            Debug.Log("ZH01_DOOR_OCCLUSION_CACHE " + label + " hits=" + occlusion.CachedBoundsHits +
                                " instanced_geometry=" + occlusion.occludeInstancedGeometry + " shadow_preserving_interiors=true");
                            if (benchmarkOcclusion)
                            {
                                occlusion.enabledForValidation = false;
                                yield return IdlePerformanceEvidence("door_" + label + "_closed_A_restored.txt", 90);
                                yield return Capture("door_" + label + "_closed_A_restored_warmed");
                                occlusion.enabledForValidation = true;
                            }
                            if (captureInteriors && door.FullyClosed &&
                                Check(session.TryInteractFocused() && door.OpeningRequested, label + " reopens with occlusion enabled"))
                            {
                                float openDeadline = Time.realtimeSinceStartup + 12f;
                                while (!door.FullyOpen && Time.realtimeSinceStartup < openDeadline) yield return null;
                                var room = session.environment.transform.Find("ZH01 " +
                                    (hall.name == "central" ? "Central" : "Waterside") + " Hall Interior");
                                yield return Capture("door_" + label + "_reopened_occlusion_candidate");
                                var visibility = room.GetComponent<ZH01HallInteriorVisibility>();
                                Check(door.FullyOpen && visibility && visibility.LastMainCameraHiddenCount == 0,
                                    label + " reopened hall has no suppressed interior renderers");
                                if (door.FullyOpen && Check(session.TryInteractFocused() && !door.OpeningRequested,
                                    label + " closes again after occlusion check"))
                                {
                                    float closeDeadline = Time.realtimeSinceStartup + 12f;
                                    while (!door.FullyClosed && Time.realtimeSinceStartup < closeDeadline) yield return null;
                                    Check(door.FullyClosed, label + " closed after occlusion check");
                                }
                            }
                            occlusion.enabledForValidation = false;
                        }
                    }
                }
            }
            File.WriteAllLines(Path.Combine(folder, "hall_door_route_frames.csv"), rows);
        }
    }
}
