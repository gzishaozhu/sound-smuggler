using UnityEditor;
using UnityEngine;

public sealed class ZH01UIAssetImporter : AssetPostprocessor
{
    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith("Assets/Resources/ZH01UI/")) return;
        var texture = (TextureImporter)assetImporter;
        texture.textureType = TextureImporterType.Default;
        texture.mipmapEnabled = false;
        texture.alphaIsTransparency = true;
        texture.maxTextureSize = 2048;
        texture.textureCompression = TextureImporterCompression.Uncompressed;
        texture.wrapMode = TextureWrapMode.Clamp;
    }
}
