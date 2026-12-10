using UnityEngine;
using UnityEngine.UI;
namespace SoundSmuggler {
 public sealed class BroadcastMiniFrame:MonoBehaviour {
  Sprite sprite;
  void Awake(){
   var texture=Resources.Load<Texture2D>("ArchiveUI/V34_MapClean");if(!texture)return;
   var go=new GameObject("古铜地图边框",typeof(RectTransform),typeof(Image));go.transform.SetParent(transform,false);go.transform.SetAsFirstSibling();
   var r=go.GetComponent<RectTransform>();r.anchorMin=Vector2.zero;r.anchorMax=Vector2.one;r.offsetMin=new Vector2(-5,-5);r.offsetMax=new Vector2(5,5);
   sprite=Sprite.Create(texture,new Rect(1196,texture.height-632-190,440,190),new Vector2(.5f,.5f));var im=go.GetComponent<Image>();im.sprite=sprite;im.raycastTarget=false;
  }
  void OnDestroy(){if(sprite)Destroy(sprite);}
 }
}
