using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
namespace SoundSmuggler
{
    public sealed class ArchiveTextHover:MonoBehaviour,IPointerEnterHandler,IPointerExitHandler,ISelectHandler,IDeselectHandler
    {
        public Text label;public Color normal,active;
        public void OnPointerEnter(PointerEventData e){label.color=active;}
        public void OnPointerExit(PointerEventData e){label.color=normal;}
        public void OnSelect(BaseEventData e){label.color=active;}
        public void OnDeselect(BaseEventData e){label.color=normal;}
    }
}
