using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainApprovedDoorTimber
    {
        [Serializable] sealed class Audit { public Item[] items; }
        [Serializable] sealed class Item { public string name; public Channel[] channels; }
        [Serializable] sealed class Channel { public int index; public Vector2[] unique; }

        public static void Apply()
        {
            const string source = "D:/SoundSmuggler_Validation/ZH01DoorAudit/UnityDoorUVAssetAudit.json";
            const string chapter = "Assets/Scenes/ZhouChapter01.unity";
            const string timber = "Assets/Art/Environments/ZhouChapter01/SourceModels/HallInteriors/ApprovedDoorMaterial/ApprovedTimber.mat";
            var audit = JsonUtility.FromJson<Audit>(File.ReadAllText(source));
            if (audit?.items == null || audit.items.Length != 8 ||
                audit.items.Select(item => item.name).Distinct(StringComparer.Ordinal).Count() != 8)
                throw new InvalidOperationException("Expected eight distinct approved timber surfaces");
            var material = AssetDatabase.LoadAssetAtPath<Material>(timber);
            if (!material || material.shader.name != "SoundSmuggler/ZH01/Materials/ApprovedDoorTimber")
                throw new InvalidOperationException("Reviewed timber material or shader is missing");
            var scene = EditorSceneManager.OpenScene(chapter, OpenSceneMode.Single);
            var door = scene.GetRootGameObjects()
                .SelectMany(root => root.GetComponentsInChildren<ZH01HallDoor>(true))
                .Single(candidate => candidate.name == "ZH01_CentralDoors_Candidate");
            var renderers = door.GetComponentsInChildren<MeshRenderer>(true);
            var targets = audit.items.Select(item =>
            {
                var renderer = renderers.Single(part => part.enabled && part.name == item.name);
                var mesh = renderer.GetComponent<MeshFilter>().sharedMesh;
                var expected = item.channels.Single(channel => channel.index == 0).unique;
                var actual = mesh.uv.Distinct().OrderBy(uv => uv.x).ThenBy(uv => uv.y).ToArray();
                if (renderer.sharedMaterials.Length != 1 || actual.Length != expected.Length ||
                    actual.Where((uv, index) => Vector2.Distance(uv, expected[index]) > .00001f).Any())
                    throw new InvalidOperationException("Timber surface does not match the reviewed UV map: " + item.name);
                return renderer;
            }).ToArray();
            foreach (var renderer in targets) renderer.sharedMaterial = material;
            EditorSceneManager.MarkSceneDirty(scene);
            if (!EditorSceneManager.SaveScene(scene)) throw new IOException("Could not save main chapter timber material");
            Debug.Log("ZH01_MAIN_APPROVED_TIMBER_OK count=" + targets.Length);
        }
    }
}
