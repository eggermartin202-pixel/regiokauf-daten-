using UnityEngine;

/// Verlorener Ski: Wer zu Fuß ist, hebt ihn auf und fährt weiter.
[RequireComponent(typeof(Collider))]
public class SkiPickup : MonoBehaviour
{
    void Reset() => GetComponent<Collider>().isTrigger = true;

    void Start()
    {
        // Auf den Boden legen (Trigger fallen sonst durch den Hang)
        if (Physics.Raycast(transform.position + Vector3.up * 5f, Vector3.down, out RaycastHit hit, 20f,
                ~(1 << 2), QueryTriggerInteraction.Ignore))
        {
            transform.position = hit.point + hit.normal * 0.05f;
            transform.rotation = Quaternion.FromToRotation(Vector3.up, hit.normal) *
                                 Quaternion.Euler(0f, transform.eulerAngles.y, 0f);
        }
    }

    void OnTriggerEnter(Collider other)
    {
        var skier = other.GetComponentInParent<SkierController>();
        if (!skier || skier.CurrentState != SkierController.State.OnFoot) return;
        skier.RegainSkis();
        Destroy(gameObject);
    }
}
