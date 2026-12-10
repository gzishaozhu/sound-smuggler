using UnityEngine;
namespace SoundSmuggler {
public sealed partial class ArchiveFrontEnd {
 static readonly string[][] GuardAbilityIds={
  new[]{"ListenerWatch","ListenerPressure","ListenerCall"},
  new[]{"HoundTrack","HoundPounce","HoundInvestigate"},
  new[]{"CalibratorHeal","CalibratorSample","CalibratorCooldown"}
 };
 static readonly string[][] GuardAbilityNames={
  new[]{"视觉巡查","声压攻击","呼援扫描"},
  new[]{"声学追踪","蓄力扑击","声源调查"},
  new[]{"恢复生命","采样前置","支援冷却"}
 };
 static readonly string[][] GuardAbilityRules={
  new[]{
   "通过视线和声音线索调查。\n丢失目标后搜索最后已知位置。\n\n反制\n利用掩体、安静移动或投放诱饵。\n遮挡有效，不是透视追踪。",
   "近身蓄力后发动攻击。\n完整远程声波招式仍待制作。\n\n反制\n及时退开、格挡或脉冲打断。\n脉冲需先取得采样，检查距离及遮挡。",
   "协同呼援与扫描尚未实装。\n本图仅展示后续技能设计。\n\n当前状态\n不会触发增援，也不是已开放招式。"
  },
  new[]{
   "移动噪声可引起附近猎犬调查。\n高噪声近距离移动尤其危险。\n\n反制\n静步、隔振靴和降低移动噪声。\n利用墙体阻断近身攻击视线。",
   "近身蓄力 0.8 秒后判定攻击。\n造成15伤害，攻击冷却4秒。\n\n反制\n退到攻击范围外、格挡或脉冲中断。\n图中的跃起表现是招式概念，\n当前完整扑跃动画仍需完善。",
   "收到附近可听声源后调查8秒。\n普通声源需在22米内、相近楼层。\n\n反制\n用诱饵或回声分身转移调查位置。\n不是无条件知道玩家的位置。"
  },
  new[]{
   "靠近校音员，按 E 请求支援。\n恢复25生命，最多恢复到100。\n\n限制\n先取得现场采样，保持存活、受伤。\n校音员是中立单位，不是击杀目标。",
   "需先取得至少一段现场声音采样。\n这是恢复生命的前置条件，\n不是额外攻击技能或永久奖励。\n\n资源\n不消耗永久歌曲、金币或收藏片段。",
   "每次支援后冷却60秒。\n靠近时可查看剩余恢复时间。\n\n限制\n暂停、倒地、满生命、距离过远\n或无采样时不能请求支援。"
  }
 };
 void CatalogGuardAbilityDetails(int n){
  n=Mathf.Clamp(n,0,2);int selected=n;
  if(craftModal)Destroy(craftModal.gameObject);
  var shade=Panel(craftRoot,0,0,1672,941,new Color(0,0,0,.8f));craftModal=shade.transform;shade.name="设计图大图遮罩";
  ChoicePaper(craftModal,"能力详情铜框",CR(204,80,1264,781));
  CraftText(craftModal,new[]{"巡听者","静默猎犬","校音员"}[catalogGuard]+" · "+GuardAbilityNames[catalogGuard][n],246,115,1150,58,32);
  Panel(craftModal,246,211,733,505,new Color(.16f,.10f,.065f)).raycastTarget=false;
  ConceptIllustration(craftModal,"守卫技能大图",GuardAbilityIds[catalogGuard][n],CR(258,220,709,482));
  CraftText(craftModal,catalogGuard==0&&n==2?"规划中 · 尚未实装":catalogGuard==2?"中立支援规则":"行为与反制",1010,210,398,54,26);
  CraftText(craftModal,GuardAbilityRules[catalogGuard][n],1010,289,398,423,22);
  CraftControl(craftModal,"上一能力","上一项",CR(246,768,204,49),()=>CatalogGuardAbilityDetails((selected+2)%3));
  CraftControl(craftModal,"下一能力","下一项",CR(474,768,204,49),()=>CatalogGuardAbilityDetails((selected+1)%3));
  CraftControl(craftModal,"关闭详情","关闭 · Esc",CR(1122,768,282,49),()=>{Destroy(craftModal.gameObject);craftModal=null;});
 }
}
}
