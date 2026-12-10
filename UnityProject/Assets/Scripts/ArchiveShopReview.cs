using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SoundSmuggler {
public sealed class ArchiveShopReview:MonoBehaviour {
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]static void Boot(){if(Environment.GetCommandLineArgs().Contains("-shopreview")){var go=new GameObject("商城三页验收");DontDestroyOnLoad(go);go.AddComponent<ArchiveShopReview>();}}
 bool Click(string id){
  var button=FindObjectsOfType<Button>().FirstOrDefault(b=>b.name==id&&b.interactable);if(!button)return false;
  Canvas.ForceUpdateCanvases();var rect=(RectTransform)button.transform;var data=new PointerEventData(EventSystem.current){position=RectTransformUtility.WorldToScreenPoint(null,rect.TransformPoint(rect.rect.center)),button=PointerEventData.InputButton.Left};
  var hits=new List<RaycastResult>();EventSystem.current.RaycastAll(data,hits);
  if(hits.Count==0||ExecuteEvents.GetEventHandler<IPointerClickHandler>(hits[0].gameObject)!=button.gameObject){Debug.LogError("SHOP_HIT_FAIL "+id+" top="+(hits.Count==0?"none":hits[0].gameObject.name));return false;}
  return ExecuteEvents.Execute(button.gameObject,data,ExecuteEvents.pointerClickHandler);
 }
 void Fail(string error){Debug.LogError("SHOP_REVIEW_FAIL "+error);Application.Quit(2);}
 IEnumerator Start(){
  yield return new WaitForSecondsRealtime(3);Screen.SetResolution(1600,900,FullScreenMode.Windowed);yield return new WaitForSecondsRealtime(1);
  var front=ArchiveFrontEnd.Instance;if(!front||!ArchiveProfiles.IsTest){Fail("not isolated");yield break;}
  string output=Path.Combine(Application.dataPath,"../ShopReview-1600x900");Directory.CreateDirectory(output);
  front.Show("lobby");yield return new WaitForEndOfFrame();yield return null;
  if(!Click("商城")){Fail("lobby route");yield break;}yield return new WaitForEndOfFrame();yield return null;
  int[] counts={24,96,52};string[] names={"roles","skills","weapons"};
  for(int tab=0;tab<3;tab++){
   if(!Click("商城类别"+tab)){Fail("tab "+tab);yield break;}yield return new WaitForEndOfFrame();yield return null;
   if(front.FaithfulItemCount!=counts[tab]){Fail("count "+tab+"="+front.FaithfulItemCount);yield break;}
   var cards=FindObjectsOfType<Button>().Where(b=>b.name.StartsWith("条目",StringComparison.Ordinal)).Select(b=>(RectTransform)b.transform).ToArray();
   if(cards.Length!=front.ShopReviewPageSize||
      (tab==0&&cards.Any(c=>c.rect.size!=cards[0].rect.size))||
      (tab==2&&cards.Any(c=>c.anchoredPosition.x+c.rect.width>1000))){
    Fail("card geometry "+tab);yield break;
   }
   if(!GameObject.Find("商城商品售价图标")||!GameObject.Find("商城余额图标")||
      !GameObject.Find("商城"+new[]{"角色","技能","武器"}[tab]+"价格图标")){
    Fail("coin art "+tab);yield break;
   }
   ScreenCapture.CaptureScreenshot(Path.Combine(output,names[tab]+".png"));yield return null;
   int coins=front.ShopReviewLedger.Coins;
   if(GameObject.Find("购买商品").GetComponent<Button>().interactable){Fail("preview purchase enabled");yield break;}
   string first=front.FaithfulSelection;
   if(!Click("条目1")){Fail("card "+tab);yield break;}yield return new WaitForEndOfFrame();yield return null;
   if(front.FaithfulSelection==first||front.ShopReviewLedger.Coins!=coins){Fail("selection or coins");yield break;}
   ScreenCapture.CaptureScreenshot(Path.Combine(output,names[tab]+"-selected.png"));yield return null;
   if(!Click("下一页")){Fail("pagination "+tab);yield break;}yield return new WaitForEndOfFrame();yield return null;
   if(front.FaithfulPageIndex!=1){Fail("next index");yield break;}
   if(!Click("上一页")){Fail("previous hit");yield break;}yield return new WaitForEndOfFrame();yield return null;
   var search=GameObject.Find("目录搜索").GetComponent<InputField>();search.onEndEdit.Invoke("__none__");yield return new WaitForEndOfFrame();yield return null;
   if(front.FaithfulItemCount!=0){Fail("empty search");yield break;}
   GameObject.Find("目录搜索").GetComponent<InputField>().onEndEdit.Invoke("");yield return new WaitForEndOfFrame();yield return null;
   if(front.FaithfulItemCount!=counts[tab]){Fail("search restore");yield break;}
   if(tab==1){
    if(!Click("商城技能筛选2")){Fail("passive filter");yield break;}yield return new WaitForEndOfFrame();yield return null;
    if(front.FaithfulItemCount!=48){Fail("passive count");yield break;}
    ScreenCapture.CaptureScreenshot(Path.Combine(output,"skills-passive.png"));yield return null;
    if(!Click("商城技能筛选0")){Fail("filter restore");yield break;}yield return new WaitForEndOfFrame();yield return null;
   }
  }
  // The four actual supplies remain purchasable; preview assets never spend coins.
  GameObject.Find("目录搜索").GetComponent<InputField>().onEndEdit.Invoke("医疗包");yield return new WaitForEndOfFrame();yield return null;
  if(front.FaithfulItemCount!=1||!Click("购买商品")){Fail("live purchase");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(!Click("确认操作")){Fail("confirm insufficient");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(front.ShopReviewLedger.Coins!=0||front.ShopReviewLedger.Medkits!=0){Fail("insufficient modified inventory");yield break;}
  if(!Click("关闭详情")){Fail("close result");yield break;}yield return new WaitForEndOfFrame();yield return null;
  front.ShopReviewLedger.CompleteRun("shop-review-seed","MOD-LEGACY-01",null,null,1);front.Show("shop");yield return new WaitForEndOfFrame();yield return null;
  if(!Click("购买商品")){Fail("open cancel");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(!Click("关闭详情")){Fail("cancel purchase");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(front.ShopReviewLedger.Coins!=100||front.ShopReviewLedger.Medkits!=0){Fail("cancel charged");yield break;}
  if(!Click("购买商品")){Fail("open buy");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(!Click("确认操作")){Fail("confirm buy");yield break;}yield return new WaitForEndOfFrame();yield return null;
  if(front.ShopReviewLedger.Coins!=70||front.ShopReviewLedger.Medkits!=1){Fail("transaction result");yield break;}
  if(!Click("关闭详情")){Fail("close buy");yield break;}yield return new WaitForEndOfFrame();yield return null;
  ScreenCapture.CaptureScreenshot(Path.Combine(output,"supplies-after-purchase.png"));yield return null;
  if(!Click("返回大厅")){Fail("return");yield break;}yield return null;
  if(front.Page!="lobby"){Fail("return route");yield break;}
  Debug.Log("SHOP_REVIEW_PASS 24 roles,96 skills,48 weapons+4 supplies; hit-test tabs/cards/pagers,filters,search; preview purchase disabled; live insufficient/cancel/commit");Application.Quit();
 }
}
}
