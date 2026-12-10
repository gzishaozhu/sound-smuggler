using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainHallLocalReflection
    {
        const string Source = "Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/HallRadianceCandidate/ApprovedRoomRadiance.exr";
        const string Chapter = "Assets/Scenes/ZhouChapter01.unity";
        const string ProbeName = "Central hall approved-source reflection candidate";

        public static void Apply()
        {
            var cube = AssetDatabase.LoadAssetAtPath<Cubemap>(Source);
            if (!cube || cube.width != 512 || cube.mipmapCount != 10 || cube.format != TextureFormat.RGBAHalf)
                throw new InvalidOperationException("Expected the calibrated 512-pixel RGBAHalf HDR cubemap with 10 mip levels");
            var scene = EditorSceneManager.OpenScene(Chapter, OpenSceneMode.Single);
            var roots = scene.GetRootGameObjects();
            if (roots.Any(root => root.name == ProbeName))
                throw new InvalidOperationException("The chapter already has the local central-hall probe");
            var room = new Bounds(new Vector3(0,11.4094925f,119.81998f),
                new Vector3(78.284996f,11.281017f,21.726006f));
            var probeObject = new GameObject(ProbeName);
            probeObject.transform.position = new Vector3(0,11,125);
            var binding = probeObject.AddComponent<ZH01HallNativeReflectionCandidate>();
            binding.room = room;
            var probe = probeObject.AddComponent<ReflectionProbe>();
            probe.mode = ReflectionProbeMode.Custom;
            probe.customBakedTexture = cube;
            probe.resolution = 128;
            probe.hdr = true;
            probe.boxProjection = true;
            probe.size = room.size;
            probe.center = room.center - probeObject.transform.position;
            probe.importance = 1000;
            probe.blendDistance = .5f;
            probe.intensity = 1;
            probe.renderDynamicObjects = false;
            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene)) throw new IOException("Could not save the room reflection probe");
            Debug.Log("ZH01_MAIN_CENTRAL_ROOM_PROBE_READY");
        }
    }
}
