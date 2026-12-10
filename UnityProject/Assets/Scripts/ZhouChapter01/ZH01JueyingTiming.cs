using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    public sealed partial class ZH01InitializationProof
    {
        static bool JueyingTimingRequested => Array.IndexOf(Environment.GetCommandLineArgs(), "-jueyingVfxTiming") >= 0;

        IEnumerator JueyingTiming(ZH01ChapterSession session)
        {
            var motor = session.player.GetComponent<ZH01PlayerMotor>();
            var actions = motor.fullBodyVisual.GetComponent<ZH01JueyingActions>();
            if (!Check(actions && motor.fullBodyVisual.name.StartsWith("JueyingV02", StringComparison.Ordinal),
                "actual chapter spawns JueyingV02 with gameplay effect driver")) yield break;
            session.hud.autoPauseOnFocusLost = false;
            session.hud.CloseModal();
            motor.suppressPhysicalInput = true;
            Screen.SetResolution(1600, 900, FullScreenMode.Windowed);
            yield return new WaitForSecondsRealtime(3);
            var camera = session.playerCamera;
            var cameraPosition = camera.transform.position;
            var cameraRotation = camera.transform.rotation;
            bool motorEnabled = motor.enabled;
            motor.enabled = false;
            var timings = new FrameTiming[1];
            var rows = new List<string> { "pass,effects,slot,elapsed_s,frame_ms,cpu_ms,gpu_ms,active_effects,focused" };
            int effectFrames = 0;
            yield return VerifyMovingDoorParts(session, camera);
            camera.transform.SetPositionAndRotation(cameraPosition, cameraRotation);
            Screen.SetResolution(1600, 900, FullScreenMode.Windowed);
            float resolutionDeadline = Time.realtimeSinceStartup + 10f;
            while ((Screen.width != 1600 || Screen.height != 900) && Time.realtimeSinceStartup < resolutionDeadline)
                yield return null;
            yield return new WaitForSecondsRealtime(1f);
            Debug.Log($"ZH01_JUEYING_WINDOW actual={Screen.width}x{Screen.height} camera={camera.pixelWidth}x{camera.pixelHeight} mode={Screen.fullScreenMode}");
            if (!Check(Screen.width == 1600 && Screen.height == 900, "Jueying actual output starts at 1600x900"))
            {
                motor.enabled = motorEnabled;
                yield break;
            }
            bool wasRunningInBackground = Application.runInBackground;
            Application.runInBackground = true;
            try
            {
                // Warm all selected effects before collecting ON/OFF/ON samples.
                for (int pass = -1; pass < 3; pass++)
                {
                    bool effects = pass != 1;
                    actions.SuppressEffectsForTiming = !effects;
                    foreach (int slot in new[] { 5, 9, 12 })
                    {
                        if (!Check(actions.TryAttack(slot, out var duration, out _, out _),
                            $"Jueying timing action {slot} starts in pass {pass}")) yield break;
                        float start = Time.time;
                        double actionDeadline = Time.realtimeSinceStartupAsDouble + Math.Max(12.0, duration * 4.0);
                        bool captured = false;
                        int samples = 0;
                        while (Time.time - start < duration)
                        {
                            if (Time.realtimeSinceStartupAsDouble >= actionDeadline)
                            {
                                Check(false, $"timing action {slot} pass {pass} stalled (scale={Time.timeScale:R}, focused={Application.isFocused})");
                                yield break;
                            }
                            FrameTimingManager.CaptureFrameTimings();
                            yield return null;
                            int count = actions.ActiveEffectsForTiming;
                            samples++;
                            float elapsed = Time.time - start;
                            if (elapsed > duration) break;
                            bool available = FrameTimingManager.GetLatestTimings(1, timings) != 0;
                            if (pass >= 0)
                            {
                                rows.Add(FormattableString.Invariant($"{pass},{effects},{slot},{elapsed:R},{Time.unscaledDeltaTime*1000f:R},{(available ? timings[0].cpuFrameTime : 0):R},{(available ? timings[0].gpuFrameTime : 0):R},{count},{Application.isFocused}"));
                                if (effects && count > 0) effectFrames++;
                            }
                            if (pass == 0 && !captured && count > 0)
                            {
                                ScreenCapture.CaptureScreenshot(Path.Combine(folder, $"jueying_vfx_slot_{slot}.png"));
                                captured = true;
                            }
                        }
                        Debug.Log($"ZH01_JUEYING_ACTION pass={pass} slot={slot} samples={samples} scale={Time.timeScale:R}");
                        if (pass >= 0) File.WriteAllLines(Path.Combine(folder, "jueying_vfx_frame_times.csv"), rows);
                        yield return new WaitForSecondsRealtime(.6f);
                    }
                }
                Check(Screen.width == 1600 && Screen.height == 900, "Jueying actual output ends at 1600x900");
                float move = Vector3.Distance(camera.transform.position, cameraPosition);
                float turn = Quaternion.Angle(camera.transform.rotation, cameraRotation);
                Debug.Log($"ZH01_JUEYING_CAMERA drift={move:R} turn={turn:R}");
                Check(move < .02f && turn < .1f, "Jueying timing camera held fixed");
                Check(effectFrames > 0, "Jueying effects were active during measured frames");
            }
            finally
            {
                Application.runInBackground = wasRunningInBackground;
                actions.SuppressEffectsForTiming = false;
                motor.enabled = motorEnabled;
                File.WriteAllLines(Path.Combine(folder, "jueying_vfx_frame_times.csv"), rows);
                Debug.Log($"ZH01_JUEYING_TIMING folder={folder} effectFrames={effectFrames}");
            }
        }

        IEnumerator VerifyMovingDoorParts(ZH01ChapterSession session, Camera camera)
        {
            var doors = session.environment.GetComponentsInChildren<ZH01HallDoor>();
            if (!Check(doors.Length == 2, "two halls present in the current Jueying chapter")) yield break;
            var rows = new List<string> { "door,part,closed_x,closed_y,closed_z,open_x,open_y,open_z,rotation_degrees" };
            foreach (var door in doors)
            {
                var parts = Array.FindAll(door.GetComponentsInChildren<MeshRenderer>(true),
                    part => part.name.StartsWith("ZH01_MOVING_", StringComparison.Ordinal) &&
                            part.enabled && !part.forceRenderingOff && part.gameObject.activeInHierarchy);
                if (!Check(door.FullyClosed && parts.Length > 0, door.name + " starts closed with named moving parts"))
                    continue;
                var start = Array.ConvertAll(parts, part => (part.bounds.center, part.transform.rotation));
                Vector3 point = door.InteractionPoint(1);
                camera.transform.position = point + new Vector3(0, 1.4f, -7f);
                camera.transform.LookAt(point);
                yield return Capture(door.name + "_parts_closed");
                if (!Check(door.Toggle(), door.name + " accepts toggle")) continue;
                float deadline = Time.realtimeSinceStartup + 10;
                while (!door.FullyOpen && Time.realtimeSinceStartup < deadline) yield return null;
                Check(door.FullyOpen, door.name + " reaches open stop");
                for (int i = 0; i < parts.Length; i++)
                {
                    Vector3 before = start[i].center;
                    Vector3 after = parts[i].bounds.center;
                    float rotation = Quaternion.Angle(start[i].rotation, parts[i].transform.rotation);
                    rows.Add(FormattableString.Invariant($"{door.name},{parts[i].name},{before.x:R},{before.y:R},{before.z:R},{after.x:R},{after.y:R},{after.z:R},{rotation:R}"));
                    Check(rotation > 1f, "door hardware rotates with the leaf: " + parts[i].name);
                }
                yield return Capture(door.name + "_parts_open");
                door.Toggle();
                deadline = Time.realtimeSinceStartup + 10;
                while (!door.FullyClosed && Time.realtimeSinceStartup < deadline) yield return null;
                Check(door.FullyClosed, door.name + " recloses");
            }
            File.WriteAllLines(Path.Combine(folder, "jueying_current_door_part_motion.csv"), rows);
        }
    }
}
