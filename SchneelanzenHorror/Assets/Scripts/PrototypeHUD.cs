using UnityEngine;

/// Schlichtes Prototyp-HUD ohne Canvas. Wird später ersetzt.
public class PrototypeHUD : MonoBehaviour
{
    SkierController player;
    LanzerAI[] lanzers;
    GUIStyle big;

    void Start()
    {
        player = FindFirstObjectByType<SkierController>();
        lanzers = FindObjectsByType<LanzerAI>(FindObjectsSortMode.None);
    }

    void OnGUI()
    {
        if (!player) return;
        big ??= new GUIStyle(GUI.skin.label) { fontSize = 28, alignment = TextAnchor.MiddleCenter };

        float w = Screen.width, h = Screen.height;

        if (player.CurrentState == SkierController.State.Fallen)
        {
            GUI.Label(new Rect(0, h * 0.55f, w, 40), "LEERTASTE! STEH AUF!", big);
            DrawBar(new Rect(w * 0.3f, h * 0.62f, w * 0.4f, 18), player.RecoveryProgress, Color.white);

            float rip = 0f;
            foreach (var l in lanzers)
                if (l && l.CurrentState == LanzerAI.State.RippingOut) rip = Mathf.Max(rip, l.RipProgress);
            if (rip > 0f) DrawBar(new Rect(w * 0.3f, h * 0.66f, w * 0.4f, 10), rip, new Color(1f, 0.75f, 0f));
        }
        else if (player.CurrentState == SkierController.State.OnFoot)
        {
            GUI.Label(new Rect(0, h * 0.08f, w, 40), "Finde deinen Ski", big);
        }

        GUI.Label(new Rect(10, h - 30, 200, 24), $"{player.Speed * 3.6f:0} km/h");
    }

    static void DrawBar(Rect r, float v, Color c)
    {
        GUI.color = new Color(0, 0, 0, 0.6f);
        GUI.DrawTexture(r, Texture2D.whiteTexture);
        GUI.color = c;
        GUI.DrawTexture(new Rect(r.x, r.y, r.width * Mathf.Clamp01(v), r.height), Texture2D.whiteTexture);
        GUI.color = Color.white;
    }
}
