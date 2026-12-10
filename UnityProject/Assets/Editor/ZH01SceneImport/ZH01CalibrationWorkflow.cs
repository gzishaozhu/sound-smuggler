namespace SoundSmuggler.EnvironmentArt.Editor
{
    public static class ZH01CalibrationWorkflow
    {
        public static void ImportAndCapture()
        {
            ZH01EnvironmentImporter.BuildEnvironment();ZH01SmallPartOptimizer.Optimize();ZH01CollisionTriangleRepair.Repair();ZH01NativeVisualCapture.Run();
        }
    }
}
