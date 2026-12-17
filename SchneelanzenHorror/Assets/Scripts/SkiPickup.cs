using UnityEngine;

/// Verlorener Ski: Wer zu Fuß ist, hebt ihn auf und fährt weiter.
[RequireComponent(typeof(Collider))]
public class SkiPickup : MonoBehaviour
{
    void Reset() => GetComponent<Collider>().isTrigger = true;

    void OnTriggerEnter(Collider other)
    {
        var skier = other.GetComponentInParent<SkierController>();
        if (!skier || skier.CurrentState != SkierController.State.OnFoot) return;
        skier.RegainSkis();
        Destroy(gameObject);
    }
}
