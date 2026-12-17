using System;
using UnityEngine;

/// Skifahrer: fahren, stürzen, aufstehen, zu Fuß laufen, sterben.
[RequireComponent(typeof(Rigidbody))]
public class SkierController : MonoBehaviour
{
    public enum State { Skiing, Fallen, OnFoot, Dead }

    public State CurrentState { get; private set; } = State.Skiing;
    public event Action<State> StateChanged;
    public event Action<SkierController> Fell;

    [Header("Skifahren")]
    public float turnSpeed = 90f;
    public float edgeGrip = 6f;          // wie stark seitliches Rutschen abgebaut wird
    public float brakeDecel = 8f;
    public float maxSpeed = 22f;
    [Range(0f, 1f)] public float iceGripMultiplier = 0.25f;

    [Header("Sturz")]
    public float crashSpeed = 8f;        // Aufprall-Geschwindigkeit, ab der man stürzt
    public int pressesToStandUp = 14;
    public float recoveryDecayPerSecond = 3f;
    public GameObject skiVisual;         // Skier am Körper
    public SkiPickup skiPickupPrefab;    // verlorener Ski

    [Header("Zu Fuß")]
    public float walkSpeed = 3.5f;

    [Header("Boden")]
    public LayerMask groundMask = ~0;
    public float groundCheckDistance = 1.5f;

    Rigidbody rb;
    float recovery;
    bool loseSkiOnStandUp;
    Vector3 groundNormal = Vector3.up;
    bool grounded;
    float yaw;

    public float RecoveryProgress => Mathf.Clamp01(recovery / pressesToStandUp);
    public float Speed => rb.linearVelocity.magnitude;
    public bool OnIce { get; set; }      // von Eis-Zonen gesetzt

    void Awake()
    {
        rb = GetComponent<Rigidbody>();
        rb.constraints = RigidbodyConstraints.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation.Interpolate;
        yaw = transform.eulerAngles.y;
    }

    void Update()
    {
        if (CurrentState == State.Fallen)
        {
            if (Input.GetKeyDown(KeyCode.Space)) recovery += 1f;
            recovery = Mathf.Max(0f, recovery - recoveryDecayPerSecond * Time.deltaTime);
            if (recovery >= pressesToStandUp) StandUp();
        }
    }

    void FixedUpdate()
    {
        UpdateGround();
        switch (CurrentState)
        {
            case State.Skiing: Ski(); break;
            case State.OnFoot: Walk(); break;
            case State.Fallen: rb.linearVelocity = Vector3.Lerp(rb.linearVelocity, Vector3.zero, 3f * Time.fixedDeltaTime); break;
            case State.Dead: rb.linearVelocity = Vector3.zero; break;
        }
    }

    void UpdateGround()
    {
        grounded = Physics.Raycast(transform.position + Vector3.up * 0.5f, Vector3.down,
            out RaycastHit hit, groundCheckDistance, groundMask, QueryTriggerInteraction.Ignore);
        groundNormal = grounded ? hit.normal : Vector3.up;
    }

    void Ski()
    {
        yaw += Input.GetAxis("Horizontal") * turnSpeed * Time.fixedDeltaTime;
        Quaternion heading = Quaternion.Euler(0f, yaw, 0f);
        Quaternion aligned = Quaternion.FromToRotation(Vector3.up, groundNormal) * heading;
        rb.MoveRotation(Quaternion.Slerp(rb.rotation, aligned, 10f * Time.fixedDeltaTime));

        if (!grounded) return;

        // Kanten-Grip: seitliches Rutschen in Fahrtrichtung umlenken
        Vector3 v = rb.linearVelocity;
        Vector3 right = aligned * Vector3.right;
        Vector3 sideways = Vector3.Dot(v, right) * right;
        float grip = edgeGrip * (OnIce ? iceGripMultiplier : 1f);
        rb.AddForce(-sideways * grip, ForceMode.Acceleration);

        // Bremsen (Schneepflug)
        if (Input.GetAxis("Vertical") < -0.1f && v.sqrMagnitude > 0.01f)
            rb.AddForce(-v.normalized * brakeDecel, ForceMode.Acceleration);

        if (v.magnitude > maxSpeed) rb.linearVelocity = v.normalized * maxSpeed;
    }

    void Walk()
    {
        Transform cam = Camera.main ? Camera.main.transform : transform;
        Vector3 fwd = Vector3.ProjectOnPlane(cam.forward, Vector3.up).normalized;
        Vector3 rgt = Vector3.ProjectOnPlane(cam.right, Vector3.up).normalized;
        Vector3 input = fwd * Input.GetAxis("Vertical") + rgt * Input.GetAxis("Horizontal");
        input = Vector3.ClampMagnitude(input, 1f);

        Vector3 target = Vector3.ProjectOnPlane(input, groundNormal) * walkSpeed;
        Vector3 v = rb.linearVelocity;
        Vector3 planar = Vector3.ProjectOnPlane(v, groundNormal);
        rb.AddForce((target - planar) * 10f, ForceMode.Acceleration);

        if (input.sqrMagnitude > 0.01f)
        {
            yaw = Quaternion.LookRotation(input).eulerAngles.y;
            rb.MoveRotation(Quaternion.Euler(0f, yaw, 0f));
        }
    }

    void OnCollisionEnter(Collision c)
    {
        if (CurrentState != State.Skiing) return;
        // Bodenkontakt ist kein Sturz
        if (Vector3.Dot(c.GetContact(0).normal, Vector3.up) > 0.6f) return;

        bool hitLanzer = c.collider.CompareTag("Lanzer");
        if (hitLanzer || c.relativeVelocity.magnitude >= crashSpeed)
            Fall(loseSki: hitLanzer);
    }

    public void Fall(bool loseSki)
    {
        if (CurrentState == State.Dead) return;
        recovery = 0f;
        loseSkiOnStandUp = loseSki;
        if (loseSki) DropSki();
        rb.MoveRotation(Quaternion.Euler(0f, yaw, 80f)); // liegt im Schnee
        SetState(State.Fallen);
        Fell?.Invoke(this);
    }

    void StandUp()
    {
        rb.MoveRotation(Quaternion.Euler(0f, yaw, 0f));
        SetState(loseSkiOnStandUp ? State.OnFoot : State.Skiing);
    }

    void DropSki()
    {
        if (skiVisual) skiVisual.SetActive(false);
        if (!skiPickupPrefab) return;
        // Ski rutscht ein Stück den Hang hinunter
        Vector3 downhill = Vector3.ProjectOnPlane(Vector3.down, groundNormal).normalized;
        Vector3 pos = transform.position + downhill * UnityEngine.Random.Range(6f, 14f)
                      + Vector3.Cross(groundNormal, downhill) * UnityEngine.Random.Range(-5f, 5f) + Vector3.up;
        Instantiate(skiPickupPrefab, pos, Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f));
    }

    public void RegainSkis()
    {
        if (CurrentState != State.OnFoot) return;
        if (skiVisual) skiVisual.SetActive(true);
        loseSkiOnStandUp = false;
        SetState(State.Skiing);
    }

    public void Kill()
    {
        if (CurrentState == State.Dead) return;
        rb.isKinematic = true;
        SetState(State.Dead);
    }

    void SetState(State s)
    {
        CurrentState = s;
        StateChanged?.Invoke(s);
    }
}
