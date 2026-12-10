using System;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SoundSmuggler
{
    public sealed partial class ArchiveFrontEnd
    {
        Action zhouPanelReturn;
        ZH01Hud zhouPanelHud;
        int zhouPreviousCanvasOrder;
        public void OpenZhouInventory(ZH01Hud hud)
        {
            if (loading || zhouPanelReturn != null || SceneManager.GetActiveScene().name != "ZhouChapter01") return;
            zhouPanelHud = hud; hud.OpenPause(); hud.ExternalInputBlocked = true;
            zhouPanelReturn = () => { if (hud) { hud.ExternalInputBlocked=false; hud.CloseModal(); } };
            zhouPreviousCanvasOrder=canvas.sortingOrder;canvas.sortingOrder=100;canvas.gameObject.SetActive(true);
            Pause(true);Show("inventory");
        }
        void CloseZhouPanel()
        {
            var callback=zhouPanelReturn;zhouPanelReturn=null;zhouPanelHud=null;
            canvas.gameObject.SetActive(false);canvas.sortingOrder=zhouPreviousCanvasOrder;Pause(false);
            if(callback!=null)callback();
        }
        void UpdateZhouPanel()
        {
            if(zhouPanelReturn==null)return;
            if(ApprovedModalOpen){if(Input.GetKeyDown(KeyCode.Escape))CancelApprovedDialog();return;}
            CraftKeyboard();UpdateCraftSettings();
            if(Input.GetKeyDown(KeyCode.Escape)||Page=="pause")CloseZhouPanel();
        }
    }
}
