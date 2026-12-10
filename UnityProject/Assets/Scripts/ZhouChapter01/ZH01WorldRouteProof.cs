using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using SoundSmuggler.EnvironmentArt;
using UnityEngine;

namespace SoundSmuggler
{
    public sealed partial class ZH01InitializationProof
    {
        static bool WorldRouteRequested => Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01WorldRoute") >= 0;
        [Serializable] sealed class WorldRouteFile { public WorldRoute[] routes; }
        [Serializable] sealed class WorldRoute { public string name; public WorldRoutePoint[] positions; }
        [Serializable] sealed class WorldRoutePoint { public float[] v; }

        IEnumerator WorldRouteEvidence(ZH01ChapterSession session)
        {
            var source = Resources.Load<TextAsset>("ZH01ValidationRoutes");
            if (!Check(source, "authored world traversal routes available")) yield break;
            var routes = JsonUtility.FromJson<WorldRouteFile>(source.text);
            if (!Check(routes?.routes != null && routes.routes.Length > 0, "authored world routes decode")) yield break;
            var motor = session.player.GetComponent<ZH01PlayerMotor>();
            var mode = session.GetComponent<ZH01PerformanceMode>();
            if (!Check(motor && motor.fullBodyVisual &&
                motor.fullBodyVisual.name.StartsWith("JueyingV02", StringComparison.Ordinal) &&
                motor.fullBodyVisual.GetComponent<ZH01JueyingActions>(),
                "fixed routes use the current Jueying V02 actor with effects")) yield break;
            session.hud.autoPauseOnFocusLost = false;
            session.hud.CloseModal();
            session.suppressPhysicalInput = true;
            motor.suppressPhysicalInput = true;
            Application.runInBackground = true;
            Screen.SetResolution(1600, 900, FullScreenMode.Windowed);
            float resolutionDeadline = Time.realtimeSinceStartup + 12;
            while ((Screen.width != 1600 || Screen.height != 900) &&
                Time.realtimeSinceStartup < resolutionDeadline) yield return null;
            yield return new WaitForSecondsRealtime(1);
            if (!Check(Screen.width == 1600 && Screen.height == 900 &&
                session.playerCamera.pixelWidth == 1600 && session.playerCamera.pixelHeight == 900,
                "fixed routes require 1600x900 actual output and camera")) yield break;
            if (!Check(motor && mode, "physical movement and quality selector available")) yield break;
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01GateSupportProbe") >= 0)
            {
                WriteGateSupportProbe(session, routes.routes[0]);
                yield break;
            }
            // Geometry checks can be run separately from the normal gameplay benchmark.
            bool geometryOnly = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01GeometryOnly") >= 0;
            bool guardBypass = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01RouteGuardBypass") >= 0;
            string scope = geometryOnly ? "geometry_only" : guardBypass ? "guard_bypass_gameplay" : "normal_gameplay";
            if (geometryOnly)
                foreach (var guard in FindObjectsOfType<ZH01GuardAgent>())
                    guard.gameObject.SetActive(false);
            bool measureSubmission = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01MeasureSubmission") >= 0;
            var environmentRenderer = session.environment.GetComponent<ZH01InstancedEnvironment>();
            if (environmentRenderer && Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01LegacyShadowSubmission") >= 0)
                environmentRenderer.proofLegacyOffscreenShadows = true;
            var propertiesPass = session.playerCamera.GetComponent<ZH01SourcePropertiesPass>();
            bool separateVisibility = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01WorldSeparateMirrorVisibility") >= 0;
            if (separateVisibility && environmentRenderer)
                environmentRenderer.separateMirrorVisibility = true;
            bool clipMirror = Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01WorldMirrorClip") >= 0;
            var mirror = session.playerCamera.GetComponent<ZH01PlanarWaterReflection>();
            if (clipMirror && mirror) mirror.clipCullCandidate = true;
            Debug.Log($"ZH01_WORLD_REFLECTION clip_cull={clipMirror && mirror}");
            if (environmentRenderer && Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01WorldBatching") >= 0)
            {
                environmentRenderer.instanceBatchingEnabled = true;
                environmentRenderer.experimentalOpaqueBatching = true;
                environmentRenderer.experimentalInsideBatchShortcut = true;
                Debug.Log("ZH01_WORLD_OPAQUE_BATCHING enabled");
            }
            if (measureSubmission && environmentRenderer) environmentRenderer.recordCpuTimings = true;
            if (measureSubmission && propertiesPass) propertiesPass.recordCpuTimings = true;
            var frameTiming = measureSubmission ? new FrameTiming[1] : null;
            Debug.Log($"ZH01_WORLD_ROUTE scope={scope} resolution={Screen.width}x{Screen.height} separate_mirror_visibility={separateVisibility}");
            using var frames = new StreamWriter(Path.Combine(folder, "world_route_frames.csv"));
            frames.WriteLine("quality,route,target_index,x,y,z,frame_ms,grounded,result,main_submit_ms,mirror_submit_ms,properties_build_ms,main_batch_count,mirror_rendered,mirror_wall_ms,mirror_properties_ms,latest_cpu_ms,latest_gpu_ms");
            frames.Flush();
            var summary = new List<string> { "quality,route,frames,average_fps,p95_frame_ms,completed_points,total_points,result,lowest_one_second_fps,below_target_windows,fps_target,scope" };
            // Allow an interrupted sweep to be reproduced one complete authored route at a time.
            var arguments = Environment.GetCommandLineArgs();
            int routeOption = Array.IndexOf(arguments, "-zh01RouteIndex");
            int firstRoute = 0, endRoute = routes.routes.Length;
            if (routeOption >= 0)
            {
                if (!Check(routeOption + 1 < arguments.Length &&
                    int.TryParse(arguments[routeOption + 1], out firstRoute) &&
                    firstRoute >= 0 && firstRoute < endRoute, "valid requested route index")) yield break;
                endRoute = firstRoute + 1;
            }
            if (guardBypass && !Check(!geometryOnly && routeOption >= 0 && (firstRoute == 0 || firstRoute == 10),
                "guard-bypass replay requires the main court or west instrument route with gameplay active")) yield break;
            var qualities = new[] { false, true };
            int qualityOption = Array.IndexOf(arguments, "-zh01RouteQuality");
            if (qualityOption >= 0)
            {
                if (!Check(qualityOption + 1 < arguments.Length &&
                    (arguments[qualityOption + 1] == "original" || arguments[qualityOption + 1] == "low"),
                    "valid requested route quality")) yield break;
                qualities = new[] { arguments[qualityOption + 1] == "low" };
            }
            foreach (var door in session.environment.GetComponentsInChildren<EnvironmentArt.ZH01HallDoor>())
                if (door.FullyClosed) door.Toggle();
            yield return new WaitForSecondsRealtime(3);
            if (firstRoute == 0 && endRoute == routes.routes.Length)
            {
                Physics.SyncTransforms();
                WriteWorldFloorSurvey(session.environment.transform, routes.routes);
                yield return new WaitForSecondsRealtime(1);
            }
            foreach (bool low in qualities)
            {
                mode.SetActive(low);
                yield return new WaitForSecondsRealtime(3);
                for (int routeIndex = firstRoute; routeIndex < endRoute; routeIndex++)
                {
                    if (!Check(Screen.width == 1600 && Screen.height == 900 &&
                        session.playerCamera.pixelWidth == 1600 && session.playerCamera.pixelHeight == 900,
                        "fixed route output dimensions remain stable")) yield break;
                    var route = routes.routes[routeIndex];
                    Debug.Log($"ZH01_WORLD_ROUTE_BEGIN index={routeIndex} name={route.name} points={route.positions.Length}");
                    string quality = low ? "low" : "original";
                    int targetFps = low ? 20 : 12;
                    Vector3 Position(int index)
                    {
                        var v = route.positions[index].v;
                        // Rehearse a player sidestep around each observed search corridor.
                        // The west route starts beside the guard spawn in a fresh player.
                        if (!guardBypass) return new Vector3(v[0], v[1], v[2]);
                        float entry = routeIndex == 0 ? 47f : 17f;
                        float exit = routeIndex == 0 ? 71f : 30f;
                        float transition = routeIndex == 0 ? 3f : 2f;
                        float sidestep = 1.35f * Mathf.Clamp01(Mathf.Min(v[2] - entry, exit - v[2]) / transition);
                        return new Vector3(v[0] + sidestep, v[1], v[2]);
                    }
                    var start = Position(0);
                    if (!Physics.Raycast(start + Vector3.up * .4f, Vector3.down, out var floor, .9f,
                        ~0, QueryTriggerInteraction.Ignore))
                    {
                        Check(false, quality + " route start lacks support " + route.name);
                        summary.Add(FormattableString.Invariant($"{quality},\"{route.name}\",0,0,0,0,{route.positions.Length},start_unsupported,0,0,{targetFps},{scope}"));
                        File.WriteAllLines(Path.Combine(folder, "world_route_summary.csv"), summary);
                        continue;
                    }
                    // Each benchmark is an independent walking attempt. Retain live
                    // guards and damage during the route, but clear health carry-over.
                    session.Rules.Interrupt();
                    session.Rules.Data.health = 100f;
                    motor.RestoreCheckpoint(floor.point + Vector3.up * .015f);
                    yield return null;
                    var frameTimes = new List<float>();
                    int completed = 0;
                    string result = "complete";
                    for (int point = 0; point < route.positions.Length; point++)
                    {
                        if (point % 100 == 0)
                        {
                            frames.Flush();
                            Debug.Log($"ZH01_WORLD_ROUTE_PROGRESS quality={quality} index={routeIndex} point={point}/{route.positions.Length}");
                            using var process = System.Diagnostics.Process.GetCurrentProcess();
                            process.Refresh();
                            long privateBytes = process.PrivateMemorySize64;
                            string privateMemory = privateBytes > 0 ? privateBytes.ToString(CultureInfo.InvariantCulture) : "unavailable";
                            var memory = FormattableString.Invariant($"{quality},{routeIndex},{point},{UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong()},{UnityEngine.Profiling.Profiler.GetTotalReservedMemoryLong()},{GC.GetTotalMemory(false)},{privateMemory}");
                            string memoryPath = Path.Combine(folder, "world_route_memory.csv");
                            if (!File.Exists(memoryPath)) File.WriteAllText(memoryPath,
                                "quality,route,point,unity_allocated_bytes,unity_reserved_bytes,managed_bytes,process_private_bytes\n");
                            File.AppendAllText(memoryPath, memory + "\n");
                        }
                        var target = Position(point);
                        float deadline = Time.realtimeSinceStartup + 5f;
                        while (Vector2.Distance(new Vector2(target.x, target.z),
                            new Vector2(motor.transform.position.x, motor.transform.position.z)) > .16f)
                        {
                            var delta = target - motor.transform.position;
                            int lookIndex = point;
                            while (lookIndex + 1 < route.positions.Length &&
                                Vector2.Distance(new Vector2(Position(lookIndex).x, Position(lookIndex).z),
                                    new Vector2(motor.transform.position.x, motor.transform.position.z)) < 6f)
                                lookIndex++;
                            var lookTarget = Position(lookIndex);
                            var horizontal = lookTarget - motor.transform.position;
                            horizontal.y = 0;
                            if (horizontal.sqrMagnitude < 1f && delta.sqrMagnitude > .001f)
                                lookTarget = motor.transform.position + new Vector3(delta.x, 0, delta.z).normalized * 6f;
                            motor.AimAt(lookTarget + Vector3.up * 1.65f);
                            motor.Drive(delta, 3.5f, false, Time.deltaTime);
                            int reflectionFramesBefore = measureSubmission && mirror ? mirror.RenderedFrames : 0;
                            if (measureSubmission) FrameTimingManager.CaptureFrameTimings();
                            yield return null;
                            bool mirrorRendered = measureSubmission && !low && mirror && mirror.RenderedFrames > reflectionFramesBefore;
                            // Unity reports the latest completed timing, which can lag the sampled movement frame.
                            bool hasFrameTiming = measureSubmission && FrameTimingManager.GetLatestTimings(1, frameTiming) > 0;
                            frameTimes.Add(Time.unscaledDeltaTime * 1000f);
                            var actual = motor.transform.position;
                            bool fallen = actual.y < target.y - .65f;
                            bool incapacitated = !session.Rules.Alive;
                            bool timeout = Time.realtimeSinceStartup > deadline;
                            string sampleResult = fallen ? "fell_below_authored_floor" : incapacitated ?
                                "incapacitated" : session.hud.Paused ? "paused" : timeout ? "blocked_or_unreachable" : "moving";
                            frames.WriteLine(string.Format(CultureInfo.InvariantCulture,
                                "{0},\"{1}\",{2},{3:R},{4:R},{5:R},{6:R},{7},{8},{9:R},{10:R},{11:R},{12},{13},{14:R},{15:R},{16:R},{17:R}",
                                quality, route.name, point, actual.x, actual.y, actual.z,
                                Time.unscaledDeltaTime * 1000f, motor.Controller.isGrounded,
                                sampleResult, measureSubmission && environmentRenderer ? environmentRenderer.MainColorSubmissionMs : 0,
                                mirrorRendered && environmentRenderer ? environmentRenderer.MirrorColorSubmissionMs : 0,
                                measureSubmission && propertiesPass ? propertiesPass.LastCommandBuildMs : 0,
                                environmentRenderer ? environmentRenderer.submittedBatches : 0,
                                mirrorRendered, mirrorRendered ? mirror.MirrorRenderWallMs : 0,
                                mirrorRendered ? mirror.MirrorPropertiesSubmissionMs : 0,
                                hasFrameTiming ? frameTiming[0].cpuFrameTime : 0,
                                hasFrameTiming ? frameTiming[0].gpuFrameTime : 0));
                            if (sampleResult == "moving") continue;
                            WriteWorldRouteFailure(session, motor, quality, routeIndex, point, target, sampleResult);
                            result = sampleResult;
                            break;
                        }
                        if (result != "complete") break;
                        completed++;
                        if (point == route.positions.Length / 2)
                            yield return Capture($"world_route_{quality}_{routeIndex:00}_middle");
                    }
                    if (result != "complete") yield return Capture($"world_route_{quality}_{routeIndex:00}_failure");
                    else yield return Capture($"world_route_{quality}_{routeIndex:00}_end");
                    float elapsed = frameTimes.Sum();
                    var sorted = frameTimes.OrderBy(v => v).ToArray();
                    float p95 = sorted.Length > 0 ? sorted[Mathf.Min(sorted.Length - 1, Mathf.FloorToInt(sorted.Length * .95f))] : 0;
                    float lowestFps = elapsed > 0 ? frameTimes.Count * 1000f / elapsed : 0;
                    float windowMs = 0;
                    int windowStart = 0, belowTarget = 0, measuredWindows = 0;
                    for (int frame = 0; frame < frameTimes.Count; frame++)
                    {
                        windowMs += frameTimes[frame];
                        while (windowStart < frame && windowMs - frameTimes[windowStart] >= 1000)
                            windowMs -= frameTimes[windowStart++];
                        if (windowMs < 1000) continue;
                        float windowFps = (frame - windowStart + 1) * 1000f / windowMs;
                        lowestFps = Mathf.Min(lowestFps, windowFps);
                        measuredWindows++;
                        if (windowFps < targetFps) belowTarget++;
                    }
                    summary.Add(FormattableString.Invariant($"{quality},\"{route.name}\",{frameTimes.Count},{(elapsed > 0 ? frameTimes.Count * 1000f / elapsed : 0):F2},{p95:F2},{completed},{route.positions.Length},{result},{lowestFps:F2},{belowTarget},{targetFps},{scope}"));
                    Check(result == "complete", quality + " actual CharacterController traversal " + route.name + " " + result);
                    if (!geometryOnly && !guardBypass)
                        Check(result == "complete" && measuredWindows > 0 && belowTarget == 0,
                            quality + " route FPS target " + route.name + " minimum_one_second=" + lowestFps.ToString("F2", CultureInfo.InvariantCulture));
                    frames.Flush();
                    File.WriteAllLines(Path.Combine(folder, "world_route_summary.csv"), summary);
                }
            }
            Check(summary.Count == 1 + qualities.Length * (endRoute - firstRoute), "requested world routes reported in all requested quality modes");
        }

        // Report surfaces under authored routes for inspection. The controller
        // walk remains the acceptance test for ramps, edges and moving parts.
        void WriteWorldFloorSurvey(Transform environment, WorldRoute[] routes)
        {
            var hits = new RaycastHit[32];
            var offsets = new[] { Vector3.zero, Vector3.right * .24f, Vector3.left * .24f,
                Vector3.forward * .24f, Vector3.back * .24f };
            using var output = new StreamWriter(Path.Combine(folder, "world_route_floor_survey.csv"));
            output.WriteLine("route_index,point,offset_x,offset_z,x,authored_y,z,support_y,support_normal_y,collider,result");
            int flagged = 0, sampled = 0;
            for (int routeIndex = 0; routeIndex < routes.Length; routeIndex++)
            {
                var points = routes[routeIndex].positions;
                for (int point = 0; point < points.Length; point++)
                {
                    var coordinates = points[point].v;
                    foreach (var offset in offsets)
                    {
                        Vector3 target = new Vector3(coordinates[0],coordinates[1],coordinates[2]) + offset;
                        int count = Physics.RaycastNonAlloc(target + Vector3.up * .45f, Vector3.down,
                            hits, 1.5f, ~0, QueryTriggerInteraction.Ignore);
                        int nearest = -1;
                        if (count != hits.Length)
                        {
                            for (int index = 0; index < count; index++)
                            {
                                var hit = hits[index];
                                if (hit.normal.y < .55f || !hit.collider ||
                                    !hit.collider.transform.IsChildOf(environment) ||
                                    hit.collider.GetComponentInParent<ZH01HallDoor>()) continue;
                                if (nearest < 0 ||
                                    Mathf.Abs(hit.point.y - target.y) < Mathf.Abs(hits[nearest].point.y - target.y))
                                    nearest = index;
                            }
                        }

                        string status = count == hits.Length ? "probe_overflow" : nearest < 0 ? "no_static_support" :
                            Mathf.Abs(hits[nearest].point.y - target.y) > .35f ? "support_height_difference" : "support_found";
                        var prefix = FormattableString.Invariant(
                            $"{routeIndex},{point},{offset.x:R},{offset.z:R},{target.x:R},{target.y:R},{target.z:R}");
                        if (nearest >= 0)
                        {
                            var hit = hits[nearest];
                            string collider = hit.collider.name.Replace("\"", "\"\"");
                            output.WriteLine(FormattableString.Invariant(
                                $"{prefix},{hit.point.y:R},{hit.normal.y:R},\"{collider}\",{status}"));
                        }
                        else output.WriteLine($"{prefix},,,,{status}");
                        sampled++;
                        if (status != "support_found") flagged++;
                    }
                }
            }
            Debug.Log($"ZH01_WORLD_FLOOR_SURVEY samples={sampled} flags={flagged}");
        }

        void WriteGateSupportProbe(ZH01ChapterSession session, WorldRoute gate)
        {
            var collisionRoot = session.environment.transform.Find("ZH01_StaticCollisions");
            if (!Check(collisionRoot, "gate diagnostic uses actual static chapter colliders")) return;
            var grade = gate.positions.Select(point => point.v).Where(p => p[2] >= -25.6f && p[2] <= -20.1f).ToArray();
            if (!Check(grade.Length >= 2 && grade[0][2] <= -25f && grade[grade.Length - 1][2] >= -20.5f &&
                grade.Zip(grade.Skip(1), (a, b) => a[2] < b[2]).All(increasing => increasing),
                "authored gate descent grade covers the support grid")) return;
            const float maximumGradeError = .30f;
            var samples = new List<string> { "x,z,expected_y,floor_y,height_error,normal_y,collider,result" };
            var hits = new RaycastHit[32];
            int unsupported = 0;
            int truncated = 0;
            // The two v58 traversals show a short loss of grounding on this descent.
            // Sample its width at finer intervals than a player capsule's radius.
            for (int xIndex = -8; xIndex <= 8; xIndex++)
            {
                for (int zIndex = -250; zIndex <= -205; zIndex++)
                {
                    float x = xIndex * .1f;
                    float z = zIndex * .1f;
                    int upper = Array.FindIndex(grade, point => point[2] >= z);
                    upper = Mathf.Clamp(upper, 1, grade.Length - 1);
                    var low = grade[upper - 1];
                    var high = grade[upper];
                    float expected = Mathf.Lerp(low[1], high[1], Mathf.InverseLerp(low[2], high[2], z));
                    var position = new Vector3(x, expected + .55f, z);
                    int count = Physics.RaycastNonAlloc(position, Vector3.down, hits, 1.8f,
                        ~0, QueryTriggerInteraction.Ignore);
                    if (count == hits.Length)
                    {
                        truncated++;
                        samples.Add(FormattableString.Invariant($"{x:F2},{z:F2},{expected:F3},,,,,probe_overflow"));
                        continue;
                    }
                    int best = -1;
                    for (int i = 0; i < count; i++)
                    {
                        if (!hits[i].collider.transform.IsChildOf(collisionRoot) || hits[i].normal.y < .6f)
                            continue;
                        if (best < 0 || hits[i].distance < hits[best].distance) best = i;
                    }
                    if (best < 0)
                    {
                        unsupported++;
                        samples.Add(FormattableString.Invariant($"{x:F2},{z:F2},{expected:F3},,,,,no_walkable_support"));
                        continue;
                    }
                    var support = hits[best];
                    float error = support.point.y - expected;
                    bool supported = Mathf.Abs(error) <= maximumGradeError;
                    if (!supported) unsupported++;
                    string result = supported ? "supported" : "support_outside_authored_grade";
                    samples.Add(FormattableString.Invariant($"{x:F2},{z:F2},{expected:F3},{support.point.y:R},{error:R},{support.normal.y:R},{support.collider.name},{result}"));
                }
            }
            File.WriteAllLines(Path.Combine(folder, "gate_descent_support_grid.csv"), samples);
            Check(truncated == 0, "gate floor probes did not overflow");
            Check(unsupported == 0, $"gate descent has static support within {maximumGradeError:R}m of grade at all {samples.Count - 1} sampled points (failed {unsupported})");
        }

        void WriteWorldRouteFailure(ZH01ChapterSession session, ZH01PlayerMotor motor,
            string quality, int routeIndex, int point, Vector3 target, string result)
        {
            var lines = new List<string>();
            var controller = motor.Controller;
            var position = motor.transform.position;
            lines.Add(FormattableString.Invariant($"result={result} route={routeIndex} point={point} quality={quality}"));
            lines.Add(FormattableString.Invariant($"position={position:R} target={target:R} grounded={controller.isGrounded} vertical_speed={motor.VerticalSpeed:R}"));
            lines.Add($"alive={session.Rules.Alive} frozen={session.Rules.Frozen} paused={session.hud.Paused}");
            string Describe(Collider collider)
            {
                var names = new List<string>();
                for (var node = collider.transform; node; node = node.parent) names.Add(node.name);
                names.Reverse();
                return string.Join("/", names) + " type=" + collider.GetType().Name +
                    " layer=" + collider.gameObject.layer + " bounds=" + collider.bounds;
            }
            var center = motor.transform.TransformPoint(controller.center);
            float half = Mathf.Max(0, controller.height * .5f - controller.radius);
            var bottom = center - Vector3.up * half;
            var top = center + Vector3.up * half;
            foreach (var collider in Physics.OverlapCapsule(bottom, top, controller.radius + .08f,
                ~0, QueryTriggerInteraction.Ignore))
                if (collider != controller && !collider.transform.IsChildOf(motor.transform))
                    lines.Add("contact " + Describe(collider));
            var direction = target - position;
            direction.y = 0;
            if (direction.sqrMagnitude > .0001f)
                foreach (var hit in Physics.CapsuleCastAll(bottom, top, controller.radius,
                    direction.normalized, 1.5f, ~0, QueryTriggerInteraction.Ignore))
                    if (hit.collider != controller && !hit.collider.transform.IsChildOf(motor.transform))
                        lines.Add(FormattableString.Invariant($"ahead distance={hit.distance:R} normal={hit.normal:R} ") + Describe(hit.collider));
            foreach (var hit in Physics.RaycastAll(position + Vector3.up * .3f, Vector3.down, 3f,
                ~0, QueryTriggerInteraction.Ignore))
                if (hit.collider != controller && !hit.collider.transform.IsChildOf(motor.transform))
                    lines.Add(FormattableString.Invariant($"support distance={hit.distance:R} normal={hit.normal:R} ") + Describe(hit.collider));
            foreach (var guard in FindObjectsOfType<ZH01GuardAgent>())
                if (Vector3.Distance(guard.transform.position, position) < 8f)
                    lines.Add(FormattableString.Invariant($"guard={guard.actorId} state={guard.Brain.State} position={guard.transform.position:R}"));
            File.WriteAllLines(Path.Combine(folder, $"world_route_{quality}_{routeIndex:00}_failure_contacts.txt"), lines);
        }
    }
}
