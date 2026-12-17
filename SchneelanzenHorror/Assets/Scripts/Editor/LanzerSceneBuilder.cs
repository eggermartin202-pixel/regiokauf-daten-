#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using Unity.AI.Navigation;

/// Baut die komplette Prototyp-Szene per Menü: Lanzer → Prototyp-Szene bauen
public static class LanzerSceneBuilder
{
    const string ScenePath = "Assets/Scenes/Prototyp.unity";
    const string SkiPrefabPath = "Assets/Prefabs/SkiPickup.prefab";
    const int LanzerCount = 14;

    [MenuItem("Lanzer/Prototyp-Szene bauen")]
    public static void Build()
    {
        EnsureTag("Lanzer");
        System.IO.Directory.CreateDirectory("Assets/Scenes");
        System.IO.Directory.CreateDirectory("Assets/Prefabs");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

        // --- Dämmerung ---
        var sun = Object.FindFirstObjectByType<Light>();
        if (sun)
        {
            sun.transform.rotation = Quaternion.Euler(8f, -30f, 0f);
            sun.color = new Color(1f, 0.72f, 0.4f);
            sun.intensity = 0.9f;
        }
        RenderSettings.fog = true;
        RenderSettings.fogMode = FogMode.ExponentialSquared;
        RenderSettings.fogDensity = 0.012f;
        RenderSettings.fogColor = new Color(0.55f, 0.5f, 0.48f);
        RenderSettings.ambientLight = new Color(0.35f, 0.38f, 0.45f);

        // --- Hang ---
        var slope = GameObject.CreatePrimitive(PrimitiveType.Plane);
        slope.name = "Hang";
        slope.transform.localScale = new Vector3(10f, 1f, 40f);
        slope.transform.rotation = Quaternion.Euler(20f, 0f, 0f);
        slope.GetComponent<Renderer>().sharedMaterial = Mat("Schnee", new Color(0.92f, 0.94f, 0.98f));
        var noFriction = new PhysicsMaterial("KeineReibung")
        {
            dynamicFriction = 0f, staticFriction = 0f,
            frictionCombine = PhysicsMaterialCombine.Minimum
        };
        AssetDatabase.CreateAsset(noFriction, "Assets/Prefabs/KeineReibung.physicMaterial");
        slope.GetComponent<Collider>().sharedMaterial = noFriction;

        // NavMesh backen, bevor Lanzer im Weg stehen
        var surface = slope.AddComponent<NavMeshSurface>();
        surface.collectObjects = CollectObjects.All;
        surface.useGeometry = NavMeshCollectGeometry.PhysicsColliders;
        surface.BuildNavMesh();

        // --- Ski-Prefab ---
        var ski = GameObject.CreatePrimitive(PrimitiveType.Cube);
        ski.name = "SkiPickup";
        ski.transform.localScale = new Vector3(0.12f, 0.05f, 1.7f);
        ski.GetComponent<Renderer>().sharedMaterial = Mat("Ski", new Color(0.8f, 0.1f, 0.1f));
        var skiCol = ski.GetComponent<BoxCollider>();
        skiCol.isTrigger = true;
        skiCol.size = new Vector3(12f, 40f, 1.2f); // großzügiger Aufheb-Bereich
        ski.AddComponent<SkiPickup>();
        var skiPrefab = PrefabUtility.SaveAsPrefabAsset(ski, SkiPrefabPath).GetComponent<SkiPickup>();
        Object.DestroyImmediate(ski);

        // --- Spieler ---
        var player = new GameObject("Spieler");
        player.tag = "Player";
        player.layer = 2; // Ignore Raycast, damit der Bodencheck sich nicht selbst trifft
        player.transform.position = slope.transform.TransformPoint(new Vector3(0f, 0f, -4.6f)) + Vector3.up * 1.5f;
        var cap = player.AddComponent<CapsuleCollider>();
        cap.height = 1.8f; cap.radius = 0.35f;
        var rb = player.AddComponent<Rigidbody>();
        rb.mass = 80f;
        rb.collisionDetectionMode = CollisionDetectionMode.Continuous;

        var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
        body.name = "Body";
        Object.DestroyImmediate(body.GetComponent<Collider>());
        body.transform.SetParent(player.transform, false);
        body.transform.localScale = new Vector3(0.7f, 0.9f, 0.7f);
        body.GetComponent<Renderer>().sharedMaterial = Mat("Jacke", new Color(0.1f, 0.35f, 0.8f));

        var skis = new GameObject("Skis");
        skis.transform.SetParent(player.transform, false);
        foreach (float x in new[] { -0.15f, 0.15f })
        {
            var s = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(s.GetComponent<Collider>());
            s.transform.SetParent(skis.transform, false);
            s.transform.localPosition = new Vector3(x, -0.9f, 0f);
            s.transform.localScale = new Vector3(0.1f, 0.04f, 1.7f);
            s.GetComponent<Renderer>().sharedMaterial = Mat("Ski", new Color(0.8f, 0.1f, 0.1f));
        }

        var skier = player.AddComponent<SkierController>();
        skier.groundMask = ~(1 << 2);
        skier.groundCheckDistance = 2.2f;
        skier.skiVisual = skis;
        skier.skiPickupPrefab = skiPrefab;

        var death = player.AddComponent<SnowInflationDeath>();
        death.body = body.transform;
        death.audioSource = player.AddComponent<AudioSource>();

        // --- Lanzer ---
        var rng = new System.Random(415);
        var parent = new GameObject("Lanzer");
        for (int i = 0; i < LanzerCount; i++)
        {
            Vector3 local = new Vector3((float)(rng.NextDouble() * 6 - 3), 0f, (float)(rng.NextDouble() * 8.2 - 3.8));
            Vector3 top = slope.transform.TransformPoint(local) + Vector3.up * 20f;
            if (!Physics.Raycast(top, Vector3.down, out RaycastHit hit, 50f)) continue;
            CreateLanzer(hit.point, rng, parent.transform);
        }

        // --- Kamera & HUD ---
        var cam = Camera.main;
        cam.transform.position = player.transform.position + new Vector3(0f, 3f, -7f);
        cam.backgroundColor = new Color(0.85f, 0.65f, 0.4f);
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.gameObject.AddComponent<ChaseCamera>().target = player.transform;
        new GameObject("HUD").AddComponent<PrototypeHUD>();

        EditorSceneManager.SaveScene(scene, ScenePath);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        AssetDatabase.SaveAssets();
        Debug.Log("Lanzer: Prototyp-Szene gebaut → " + ScenePath);
    }

    static void CreateLanzer(Vector3 groundPoint, System.Random rng, Transform parent)
    {
        var root = new GameObject("Lanzer");
        root.transform.SetParent(parent);
        root.transform.position = groundPoint;
        root.transform.rotation = Quaternion.Euler(0f, (float)rng.NextDouble() * 360f, 0f);

        var poleRoot = new GameObject("Pole");
        poleRoot.transform.SetParent(root.transform, false);
        poleRoot.transform.localRotation = Quaternion.Euler(0f, 0f, (float)(rng.NextDouble() * 30 - 15));
        var pole = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        pole.transform.SetParent(poleRoot.transform, false);
        pole.transform.localPosition = new Vector3(0f, 2.5f, 0f);
        pole.transform.localScale = new Vector3(0.15f, 2.5f, 0.15f);
        pole.GetComponent<Renderer>().sharedMaterial = Mat("Lanze", new Color(0.85f, 0.87f, 0.9f));
        pole.tag = "Lanzer";

        var pad = GameObject.CreatePrimitive(PrimitiveType.Cube);
        pad.name = "Pad";
        pad.tag = "Lanzer";
        pad.transform.SetParent(root.transform, false);
        pad.transform.localPosition = new Vector3(0f, 0.6f, 0f);
        pad.transform.localScale = new Vector3(0.8f, 1.2f, 0.4f);
        pad.GetComponent<Renderer>().sharedMaterial = Mat("Polster", new Color(0.95f, 0.68f, 0.05f));

        var legs = new GameObject("Legs");
        legs.transform.SetParent(root.transform, false);
        for (int i = 0; i < 8; i++)
        {
            float ang = i * 45f + 22.5f;
            var leg = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.DestroyImmediate(leg.GetComponent<Collider>());
            leg.transform.SetParent(legs.transform, false);
            leg.transform.localRotation = Quaternion.Euler(0f, ang, 0f) * Quaternion.Euler(0f, 0f, 35f);
            leg.transform.localPosition = Quaternion.Euler(0f, ang, 0f) * new Vector3(0.7f, 0.5f, 0f);
            leg.transform.localScale = new Vector3(1.6f, 0.06f, 0.06f);
            leg.GetComponent<Renderer>().sharedMaterial = Mat("Bein", new Color(0.15f, 0.08f, 0.08f));
        }
        legs.SetActive(false);

        var agent = root.AddComponent<NavMeshAgent>();
        agent.radius = 0.6f;
        agent.acceleration = 30f;
        agent.angularSpeed = 600f;
        agent.enabled = false;

        var hiss = root.AddComponent<AudioSource>();
        hiss.loop = true;
        hiss.spatialBlend = 1f;
        hiss.playOnAwake = false;

        var ai = root.AddComponent<LanzerAI>();
        ai.pole = poleRoot.transform;
        ai.pad = pad.transform;
        ai.legs = legs;
        ai.hiss = hiss;
    }

    static Material Mat(string name, Color c)
    {
        string path = $"Assets/Prefabs/{name}.mat";
        var existing = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (existing) return existing;
        var shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
        var m = new Material(shader) { color = c };
        AssetDatabase.CreateAsset(m, path);
        return m;
    }

    static void EnsureTag(string tag)
    {
        var tagManager = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]);
        var tags = tagManager.FindProperty("tags");
        for (int i = 0; i < tags.arraySize; i++)
            if (tags.GetArrayElementAtIndex(i).stringValue == tag) return;
        tags.InsertArrayElementAtIndex(tags.arraySize);
        tags.GetArrayElementAtIndex(tags.arraySize - 1).stringValue = tag;
        tagManager.ApplyModifiedProperties();
    }
}
#endif
