using System;
using UnityEngine;

namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01MainWorldCaptureBuild
    {
        public static void Build()
        {
            ZH01MainHallLocalReflection.Apply();
            global::ZH01JueyingTimingBuild.Build();
        }
    }
}
