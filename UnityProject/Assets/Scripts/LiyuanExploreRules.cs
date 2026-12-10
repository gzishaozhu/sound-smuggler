namespace SoundSmuggler {
 public static class LiyuanExploreRules {
  public static bool AcceptChannel(bool listened,int channel){return listened&&channel==2;}
  public static bool CanRecord(bool located,bool calibrated,bool completed,int segments,bool inRange,bool held){return located&&calibrated&&!completed&&segments<2&&inRange&&held;}
 }
}
