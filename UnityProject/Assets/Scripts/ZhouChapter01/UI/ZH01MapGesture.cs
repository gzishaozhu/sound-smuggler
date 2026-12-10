using UnityEngine;
using UnityEngine.EventSystems;

namespace SoundSmuggler
{
    public sealed class ZH01MapGesture : MonoBehaviour, IScrollHandler, IBeginDragHandler, IDragHandler
    {
        public RectTransform content;
        public RectTransform viewport;
        public float Zoom { get; private set; } = 1;
        Vector2 previous;

        public void ResetView() { Zoom = 1; content.localScale = Vector3.one; content.anchoredPosition = Vector2.zero; }
        public void OnScroll(PointerEventData e)
        {
            if (!content || !viewport) return;
            Vector2 p;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(viewport, e.position, e.pressEventCamera, out p);
            float before = Zoom;
            Zoom = Mathf.Clamp(Zoom * Mathf.Pow(1.16f, e.scrollDelta.y), 1, 3);
            content.anchoredPosition = p - (p - content.anchoredPosition) * (Zoom / before);
            content.localScale = Vector3.one * Zoom;
            Clamp();
        }
        public void OnBeginDrag(PointerEventData e) { RectTransformUtility.ScreenPointToLocalPointInRectangle(viewport, e.position, e.pressEventCamera, out previous); }
        public void OnDrag(PointerEventData e)
        {
            Vector2 p;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(viewport, e.position, e.pressEventCamera, out p);
            content.anchoredPosition += p - previous; previous = p; Clamp();
        }
        void Clamp()
        {
            Vector2 limit = viewport.rect.size * (Zoom - 1) * .5f;
            var p = content.anchoredPosition;
            content.anchoredPosition = new Vector2(Mathf.Clamp(p.x, -limit.x, limit.x), Mathf.Clamp(p.y, -limit.y, limit.y));
        }
    }
}
