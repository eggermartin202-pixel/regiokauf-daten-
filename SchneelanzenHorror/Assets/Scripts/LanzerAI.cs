using System.Collections;
using UnityEngine;
using UnityEngine.AI;

/// Die Schneelanze: schläft, reißt sich raus, jagt, spießt auf.
[RequireComponent(typeof(NavMeshAgent))]
public class LanzerAI : MonoBehaviour
{
    public enum State { Dormant, RippingOut, Hunting, Impaling, Done }
    public State CurrentState { get; private set; } = State.Dormant;

    [Header("Teile")]
    public Transform pole;          // die Lanze (wird zum Stachel)
    public Transform pad;           // das gelbe Polster (Maul)
    public GameObject legs;         // Spinnenbeine, anfangs deaktiviert
    public AudioSource hiss;        // Kompressor-Zischen
    public ParticleSystem nozzleSteam; // Dampf aus den Düsen-Augen (optional)

    [Header("Verhalten")]
    public float wakeRadius = 12f;
    public float ripOutDuration = 3.5f;   // so lange hat der Spieler zum Aufstehen
    public float huntSpeed = 6f;
    public float giveUpDistance = 60f;    // fährt der Spieler weit genug davon, gräbt er sich neu ein
    public float impaleRange = 2.2f;
    [Range(0f, 40f)] public float extraLeanWhenEscaped = 10f; // überlebt? Er bleibt schiefer stehen

    SkierController player;
    NavMeshAgent agent;
    Quaternion poleRestRotation;
    Vector3 restPosition;
    float ripProgress;

    public float RipProgress => ripProgress;

    void Awake()
    {
        agent = GetComponent<NavMeshAgent>();
        agent.enabled = false;
        agent.speed = huntSpeed;
        if (legs) legs.SetActive(false);
        if (pole) poleRestRotation = pole.localRotation;
        restPosition = transform.position;
    }

    void OnEnable()
    {
        player = FindFirstObjectByType<SkierController>();
        if (player) player.Fell += OnPlayerFell;
    }

    void OnDisable()
    {
        if (player) player.Fell -= OnPlayerFell;
    }

    void OnPlayerFell(SkierController p)
    {
        if (CurrentState != State.Dormant) return;
        if (Vector3.Distance(p.transform.position, transform.position) > wakeRadius) return;
        StartCoroutine(RipOut());
    }

    IEnumerator RipOut()
    {
        CurrentState = State.RippingOut;
        if (hiss) { hiss.pitch = 0.6f; hiss.Play(); }
        if (nozzleSteam) nozzleSteam.Play();

        ripProgress = 0f;
        while (ripProgress < 1f)
        {
            ripProgress += Time.deltaTime / ripOutDuration;
            if (hiss) hiss.pitch = Mathf.Lerp(0.6f, 1.4f, ripProgress);

            // Zittern und Herausheben, stärker je weiter
            float shake = Mathf.Lerp(1f, 12f, ripProgress);
            if (pole) pole.localRotation = poleRestRotation *
                Quaternion.Euler(Random.Range(-shake, shake), 0f, Random.Range(-shake, shake));
            transform.position = restPosition + Vector3.up * (ripProgress * 0.8f);

            // Spieler hat es geschafft: Er sinkt zurück, bleibt aber schiefer stehen
            if (player.CurrentState != SkierController.State.Fallen)
            {
                yield return SinkBack();
                yield break;
            }
            yield return null;
        }

        BreakFree();
    }

    IEnumerator SinkBack()
    {
        if (hiss) hiss.Stop();
        if (nozzleSteam) nozzleSteam.Stop();
        Vector3 from = transform.position;
        for (float t = 0; t < 1f; t += Time.deltaTime * 2f)
        {
            transform.position = Vector3.Lerp(from, restPosition, t);
            yield return null;
        }
        transform.position = restPosition;
        poleRestRotation *= Quaternion.Euler(0f, 0f, extraLeanWhenEscaped);
        if (pole) pole.localRotation = poleRestRotation;
        ripProgress = 0f;
        CurrentState = State.Dormant;
    }

    void BreakFree()
    {
        CurrentState = State.Hunting;
        if (legs) legs.SetActive(true);
        if (pole) pole.localRotation = Quaternion.Euler(-70f, 0f, 0f); // Lanze nach vorn: Stachel
        if (NavMesh.SamplePosition(transform.position, out NavMeshHit hit, 3f, NavMesh.AllAreas))
            transform.position = hit.position;
        agent.enabled = true;
    }

    void Update()
    {
        if (CurrentState != State.Hunting || !player) return;

        float dist = Vector3.Distance(transform.position, player.transform.position);

        if (dist > giveUpDistance && player.CurrentState == SkierController.State.Skiing)
        {
            Burrow(); // Mast wandert: steht beim nächsten Mal woanders
            return;
        }

        agent.SetDestination(player.transform.position);

        if (dist <= impaleRange && player.CurrentState != SkierController.State.Dead)
            StartCoroutine(Impale());
    }

    void Burrow()
    {
        agent.enabled = false;
        if (legs) legs.SetActive(false);
        if (hiss) hiss.Stop();
        if (pole) pole.localRotation = poleRestRotation;
        restPosition = transform.position;
        CurrentState = State.Dormant;
    }

    IEnumerator Impale()
    {
        CurrentState = State.Impaling;
        agent.enabled = false;
        player.Kill();

        // Lanze in den Körper rammen
        Vector3 toPlayer = (player.transform.position - transform.position).normalized;
        transform.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(toPlayer, Vector3.up));
        Vector3 start = transform.position;
        Vector3 end = player.transform.position - toPlayer * 0.8f;
        for (float t = 0; t < 1f; t += Time.deltaTime * 6f)
        {
            transform.position = Vector3.Lerp(start, end, t);
            yield return null;
        }

        if (hiss) { hiss.pitch = 2f; hiss.volume = 1f; }
        var death = player.GetComponent<SnowInflationDeath>();
        if (death) yield return death.Inflate(this);

        if (hiss) hiss.Stop();
        CurrentState = State.Done;
    }

    void OnDrawGizmosSelected()
    {
        Gizmos.color = new Color(1f, 0.8f, 0f, 0.4f);
        Gizmos.DrawWireSphere(transform.position, wakeRadius);
    }
}
