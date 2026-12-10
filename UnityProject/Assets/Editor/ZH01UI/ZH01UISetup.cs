using System.IO;
using UnityEditor;
using UnityEngine;
using SoundSmuggler;

public static class ZH01UISetup
{
    [MenuItem("Sound Smuggler/ZH01/Create approved HUD prefab")]
    public static void CreatePrefab()
    {
        const string dir = "Assets/Prefabs/UI";
        Directory.CreateDirectory(dir);
        var go = new GameObject("ZH01 HUD v02");
        go.AddComponent<ZH01Hud>();
        PrefabUtility.SaveAsPrefabAsset(go, dir + "/ZH01HudV02.prefab");
        Object.DestroyImmediate(go);
        Debug.Log("ZH01_UI_PREFAB_READY");
    }
}
