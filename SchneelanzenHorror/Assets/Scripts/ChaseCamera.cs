using UnityEngine;

/// Third-Person-Kamera, wackelt stärker, je näher ein jagender Lanzer ist.
public class ChaseCamera : MonoBehaviour
{
    public Transform target;
    public Vector3 offset = new Vector3(0f, 3f, -7f);
    public float followSharpness = 6f;
    public float maxShake = 0.25f;
    public float shakeRadius = 15f;

    LanzerAI[] lanzers;

    void Start() => lanzers = FindObjectsByType<LanzerAI>(FindObjectsSortMode.None);

    void LateUpdate()
    {
        if (!target) return;
        Quaternion yawOnly = Quaternion.Euler(0f, target.eulerAngles.y, 0f);
        Vector3 desired = target.position + yawOnly * offset;
        transform.position = Vector3.Lerp(transform.position, desired, followSharpness * Time.deltaTime);
        transform.LookAt(target.position + Vector3.up * 1.2f);

        float closest = float.MaxValue;
        foreach (var l in lanzers)
            if (l && l.CurrentState is LanzerAI.State.Hunting or LanzerAI.State.RippingOut)
                closest = Mathf.Min(closest, Vector3.Distance(l.transform.position, target.position));

        if (closest < shakeRadius)
            transform.position += Random.insideUnitSphere * maxShake * (1f - closest / shakeRadius);
    }
}
