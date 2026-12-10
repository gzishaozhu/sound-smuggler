using UnityEngine;

namespace SoundSmuggler
{
    /// <summary>Developer-facing tour point for the imported Marble chunk preview.</summary>
    public sealed class Modern09MarbleTour : MonoBehaviour
    {
        bool touring;
        Vector3 returnPosition;
        Quaternion returnRotation;

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.F9)) ToggleTour();
            if (Input.GetKeyDown(KeyCode.F10) && touring) ToggleTour();
        }

        void ToggleTour()
        {
            var game = SoundSmugglerBootstrap.Instance;
            if (game == null || game.player == null) return;
            var player = game.player;
            if (!touring)
            {
                returnPosition = player.transform.position;
                returnRotation = player.transform.rotation;
                player.transform.position = new Vector3(0f, 8f, 24f);
                if (player.view != null)
                    player.view.transform.rotation = Quaternion.LookRotation(new Vector3(0f, 18f, 62f) - player.view.transform.position);
                touring = true;
                Debug.Log("MOD09_MARBLE_TOUR_ENTERED press F10 to return");
            }
            else
            {
                player.transform.position = returnPosition;
                player.transform.rotation = returnRotation;
                touring = false;
                Debug.Log("MOD09_MARBLE_TOUR_EXITED");
            }
        }
    }
}
