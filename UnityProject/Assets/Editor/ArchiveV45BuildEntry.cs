using UnityEditor;
using UnityEngine;

public static class ArchiveV45BuildEntry
{
    public static void Build()
    { BuildVersion("ArchiveV45"); }
    public static void BuildVersion(string version)
    {
        AssetDatabase.Refresh();
        foreach (var name in new[] { "Profile", "Lobby", "Pause", "Loading" })
        {
            foreach (var suffix in new[] { "", "Clean" })
            {
                var path = "Assets/Resources/ArchiveUI/V45_" + name + suffix + ".png";
                var importer = AssetImporter.GetAtPath(path) as TextureImporter;
                if (importer == null) throw new System.Exception("Missing V45 UI texture: " + path);
                importer.maxTextureSize = 2048;
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.mipmapEnabled = false;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.alphaIsTransparency = true;
                importer.SaveAndReimport();
            }
        }
        ArchiveV25Build.BuildTo(version);
    }
}
