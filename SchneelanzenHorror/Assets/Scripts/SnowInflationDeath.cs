using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

/// Tod: Der Spieler wird mit Kunstschnee vollgepumpt, bis er platzt.
public class SnowInflationDeath : MonoBehaviour
{
    public Transform body;                 // sichtbares Mesh des Spielers
    public float inflateDuration = 4f;
    public float maxScale = 2.6f;
    public AnimationCurve inflateCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);

    [Header("Effekte (optional)")]
    public ParticleSystem frostCrackParticles;  // während des Aufblähens
    public ParticleSystem burstPrefab;          // Schnee- und Blut-Explosion
    public GameObject craterDecalPrefab;        // weißer Krater mit roten Flecken
    public AudioSource audioSource;
    public AudioClip creakClip;
    public AudioClip burstClip;

    public float restartDelay = 3f;

    Vector3 baseScale;
    Renderer bodyRenderer;

    void Awake()
    {
        if (!body) body = transform;
        baseScale = body.localScale;
        bodyRenderer = body.GetComponentInChildren<Renderer>();
    }

    public IEnumerator Inflate(LanzerAI killer)
    {
        if (frostCrackParticles) frostCrackParticles.Play();
        if (audioSource && creakClip) { audioSource.clip = creakClip; audioSource.loop = true; audioSource.Play(); }

        Color startColor = bodyRenderer ? bodyRenderer.material.color : Color.white;
        Color frozen = new Color(0.85f, 0.92f, 1f);

        for (float t = 0; t < 1f; t += Time.deltaTime / inflateDuration)
        {
            float k = inflateCurve.Evaluate(t);
            // ungleichmäßig aufblähen, damit es organisch wirkt
            float wobble = Mathf.Sin(Time.time * 25f) * 0.05f * k;
            body.localScale = new Vector3(
                baseScale.x * Mathf.Lerp(1f, maxScale, k) + wobble,
                baseScale.y * Mathf.Lerp(1f, maxScale * 0.8f, k),
                baseScale.z * Mathf.Lerp(1f, maxScale, k) - wobble);
            body.localPosition += Random.insideUnitSphere * 0.01f * k; // Zuckungen
            if (bodyRenderer) bodyRenderer.material.color = Color.Lerp(startColor, frozen, k);
            yield return null;
        }

        Burst();
        yield return new WaitForSeconds(restartDelay);
        SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
    }

    void Burst()
    {
        if (frostCrackParticles) frostCrackParticles.Stop();
        if (audioSource)
        {
            audioSource.loop = false;
            if (burstClip) audioSource.PlayOneShot(burstClip);
        }
        if (burstPrefab) Instantiate(burstPrefab, body.position, Quaternion.identity).Play();
        if (craterDecalPrefab)
        {
            if (Physics.Raycast(body.position + Vector3.up, Vector3.down, out RaycastHit hit, 5f))
                Instantiate(craterDecalPrefab, hit.point + hit.normal * 0.02f,
                    Quaternion.FromToRotation(Vector3.up, hit.normal));
        }
        if (bodyRenderer) bodyRenderer.enabled = false;
    }
}
