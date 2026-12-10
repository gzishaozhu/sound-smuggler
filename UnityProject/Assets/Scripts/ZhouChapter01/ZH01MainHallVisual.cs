using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering.PostProcessing;
using SoundSmuggler.EnvironmentArt;

namespace SoundSmuggler
{
    public sealed partial class ZH01InitializationProof
    {
        static bool MainHallVisualRequested => Array.IndexOf(Environment.GetCommandLineArgs(), "-zh01MainHallVisual") >= 0;

        [Serializable]
        sealed class MainHallReviewCamera
        {
            public string source;
            public float[] position, forward, up;
            public int width, height;
            public float vertical_fov;
        }

        IEnumerator CaptureMainHallVisual(ZH01ChapterSession session)
        {
            var camera = session.playerCamera;
            var motor = session.player.GetComponent<ZH01PlayerMotor>();
            if (!Check(camera && motor && motor.fullBodyVisual &&
                motor.fullBodyVisual.name.StartsWith("JueyingV02", StringComparison.Ordinal),
                "main hall visual review runs in the latest Jueying chapter")) yield break;

            session.hud.autoPauseOnFocusLost = false;
            session.hud.CloseModal();
            motor.suppressPhysicalInput = true;
            var doors = session.environment.GetComponentsInChildren<ZH01HallDoor>();
            if (!Check(doors.Length == 2, "two hall doors exist")) yield break;
            foreach (var door in doors)
                if (door.FullyClosed) door.Toggle();
            float deadline = Time.realtimeSinceStartup + 18f;
            while (!doors.All(door => door.FullyOpen) && Time.realtimeSinceStartup < deadline)
                yield return null;
            if (!Check(doors.All(door => door.FullyOpen), "both hall doors open to their normal stops"))
                yield break;

            var canvases = FindObjectsOfType<Canvas>();
            var canvasStates = canvases.Select(canvas => canvas.enabled).ToArray();
            var pose = camera.transform.position;
            var rotation = camera.transform.rotation;
            var field = camera.fieldOfView;
            var previousSize = new Vector2Int(Screen.width, Screen.height);
            var mode = Screen.fullScreenMode;
            bool wasEnabled = motor.enabled;
            bool wasVisible = motor.fullBodyVisual.activeSelf;
            motor.enabled = false;
            motor.fullBodyVisual.SetActive(false);
            for (int i = 0; i < canvases.Length; i++) canvases[i].enabled = false;
            try
            {
                foreach (string hall in new[] { "Central", "Waterside" })
                {
                    var asset = Resources.Load<TextAsset>("ZH01ReviewCamera" + hall);
                    if (!Check(asset, hall + " calibrated Blender camera asset loaded")) continue;
                    var review = JsonUtility.FromJson<MainHallReviewCamera>(asset.text);
                    var position = ReviewVector(review.position);
                    var direction = Quaternion.LookRotation(ReviewVector(review.forward), ReviewVector(review.up));
                    Screen.SetResolution(review.width, review.height, FullScreenMode.Windowed);
                    camera.fieldOfView = review.vertical_fov;
                    camera.transform.SetPositionAndRotation(position, direction);
                    if (camera.TryGetComponent<PostProcessLayer>(out var post)) post.ResetHistory();
                    deadline = Time.realtimeSinceStartup + 12f;
                    while ((Screen.width != review.width || Screen.height != review.height) &&
                           Time.realtimeSinceStartup < deadline) yield return null;
                    yield return new WaitForSecondsRealtime(2f);
                    if (!Check(Screen.width == review.width && Screen.height == review.height &&
                          Vector3.Distance(camera.transform.position, position) < .002f &&
                          Quaternion.Angle(camera.transform.rotation, direction) < .05f &&
                          Mathf.Abs(camera.fieldOfView - review.vertical_fov) < .01f,
                          hall + " matches the Blender review camera and actual render size")) continue;
                    Debug.Log($"ZH01_MAIN_HALL_VISUAL hall={hall} width={Screen.width} height={Screen.height} reference={review.source}");
                    yield return Capture("main_hall_review_" + hall.ToLowerInvariant());
                    yield return CaptureWithoutChapterSun(session, hall, post);
                }
            }
            finally
            {
                for (int i = 0; i < canvases.Length; i++)
                    if (canvases[i]) canvases[i].enabled = canvasStates[i];
                motor.fullBodyVisual.SetActive(wasVisible);
                motor.enabled = wasEnabled;
                camera.fieldOfView = field;
                camera.transform.SetPositionAndRotation(pose, rotation);
                Screen.SetResolution(previousSize.x, previousSize.y, mode);
            }
        }

        IEnumerator CaptureWithoutChapterSun(ZH01ChapterSession session, string hall, PostProcessLayer post)
        {
            var room = session.environment.transform.Find("ZH01 " + hall + " Hall Interior");
            var binding = room ? room.GetComponent<ZH01DynamicEnvironmentBinding>() : null;
            if (!Check(binding && binding.enabled, hall + " has a live room receiver binding")) yield break;
            bool before = binding.excludeChapterSun;
            try
            {
                binding.enabled = false;
                binding.excludeChapterSun = true;
                binding.enabled = true;
                if (post) post.ResetHistory();
                yield return new WaitForSecondsRealtime(2f);
                Debug.Log($"ZH01_MAIN_HALL_SUN_ISOLATION hall={hall} baselineExcluded={before}");
                yield return Capture("main_hall_no_chapter_sun_" + hall.ToLowerInvariant());
            }
            finally
            {
                binding.enabled = false;
                binding.excludeChapterSun = before;
                binding.enabled = true;
                if (post) post.ResetHistory();
            }
            yield return new WaitForSecondsRealtime(2f);
            yield return Capture("main_hall_sun_restored_" + hall.ToLowerInvariant());
        }

        static Vector3 ReviewVector(float[] values) => new Vector3(values[0], values[1], values[2]);
    }
}
