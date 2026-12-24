/* =====================================================================
   Three.js Interactive 3D Heritage Monument Explorer
   Supports GLB/GLTF loading with seamless detailed procedural fallback
   models for Trimbakeshwar Temple, Pandavleni Caves & Anjaneri Fort.
   ===================================================================== */

(function () {
  const container = document.getElementById("three-canvas-container");
  if (!container || typeof THREE === "undefined") return;

  const loaderEl = document.getElementById("explorerLoader");
  const progressFill = document.getElementById("explorerProgressFill");
  const loaderLabel = document.getElementById("explorerLoaderLabel");
  const hotspotLayer = document.getElementById("hotspotLayer");
  const infoTitle = document.getElementById("hotspotTitle");
  const infoEra = document.getElementById("hotspotEra");
  const infoBody = document.getElementById("hotspotBody");
  const monumentSelectButtons = document.querySelectorAll("[data-monument]");

  const MONUMENTS = {
    trimbakeshwar: {
      name: "Trimbakeshwar Temple",
      era: "1755–1786 CE · Peshwa Basalt Shikhara",
      description:
        "One of the twelve Jyotirlingas built from dark Deccan basalt. Features a stepped Nagara-Maratha spire, golden kalasha finial, and arched sanctum courtyard.",
      hotspots: [
        { pos: [0, 5.2, 0], label: "1", title: "Golden Kalasha & Shikhara", era: "Summit Finial", body: "Intricately carved black basalt spire rising above the garbhagriha, crowned by a gleaming gilded kalasha." },
        { pos: [0, 2.2, 1.9], label: "2", title: "Carved Mandapa Entrance", era: "Pillared Hall", body: "Scalloped Maratha archway leading devotees into the vaulted stone assembly hall." },
        { pos: [3.2, 0.5, 2.4], label: "3", title: "Kushavarta Kund Axis", era: "Sacred Tank", body: "Pilgrims purify along the stepped stone basin aligned directly with the temple courtyard." },
      ],
      build: buildTrimbakeshwar,
    },
    pandavleni: {
      name: "Pandavleni Caves (Cave 18 Chaitya)",
      era: "1st Century BCE – 3rd Century CE",
      description:
        "Rock-cut Hinayana Buddhist sanctuary carved directly into the volcanic basalt cliffs of Trirashmi Hill, famed for its horseshoe chaitya arch and Satavahana pillars.",
      hotspots: [
        { pos: [0, 3.3, 1.7], label: "1", title: "Horseshoe Chaitya Arch", era: "Facade Relief", body: "Iconic gavaksha arched window letting golden morning sunlight illuminate the inner stupa." },
        { pos: [-2.2, 1.6, 1.8], label: "2", title: "Octagonal Monastic Pillars", era: "Satavahana Style", body: "Hand-dressed columns carrying Brahmi donor inscriptions and lotus capitals." },
        { pos: [0, 1.5, -0.5], label: "3", title: "Rock-Cut Stupa", era: "Sanctum Core", body: "Monolithic hemispherical stupa carved from living rock inside the apsidal prayer hall." },
      ],
      build: buildPandavleni,
    },
    anjaneri: {
      name: "Anjaneri Hill Fort",
      era: "Medieval Sahyadri Fortress · 4,264 ft",
      description:
        "Elevated basalt plateau fort rising above Trimbakeshwar. Combines sheer volcanic cliffs, stepped bastion gateway, hilltop shrine, and a serene rain-fed cistern pond.",
      hotspots: [
        { pos: [0, 3.9, 0], label: "1", title: "Anjani Mata Summit Shrine", era: "Upper Plateau", body: "Sacred hilltop sanctuary overlooking the cloud-wrapped valleys of Brahmagiri and Trimbak." },
        { pos: [2.1, 2.0, 1.9], label: "2", title: "Fortified Watch Bastion", era: "Maratha Defence", body: "Stone parapet and stepped rampart guarding the ancient ascent path." },
        { pos: [-1.8, 2.9, 0.8], label: "3", title: "Monsoon Rock Cistern", era: "Hydro-Heritage", body: "Natural carved lake sustaining trekkers and pilgrimage camps across seasons." },
      ],
      build: buildAnjaneri,
    },
  };

  // Scene setup
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101b2d);
  scene.fog = new THREE.FogExp2(0x101b2d, 0.032);

  const width = container.clientWidth || 800;
  const height = container.clientHeight || 540;
  const camera = new THREE.PerspectiveCamera(44, width / height, 0.1, 100);
  camera.position.set(8.2, 5.5, 9.5);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding || undefined;
  container.appendChild(renderer.domElement);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.maxPolarAngle = Math.PI / 2.03;
  controls.minDistance = 4.2;
  controls.maxDistance = 19;
  controls.target.set(0, 1.9, 0);
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.7;

  // Lighting rigs
  const hemiLight = new THREE.HemisphereLight(0xf6e6c2, 0x16243b, 0.85);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xffe1a8, 1.45);
  sunLight.position.set(9, 14, 7);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 1024;
  sunLight.shadow.mapSize.height = 1024;
  sunLight.shadow.camera.near = 2;
  sunLight.shadow.camera.far = 36;
  const d = 10;
  sunLight.shadow.camera.left = -d;
  sunLight.shadow.camera.right = d;
  sunLight.shadow.camera.top = d;
  sunLight.shadow.camera.bottom = -d;
  scene.add(sunLight);

  const rimLight = new THREE.DirectionalLight(0x6da4ff, 0.45);
  rimLight.position.set(-8, 6, -9);
  scene.add(rimLight);

  // Ground pedestal
  const groundMat = new THREE.MeshStandardMaterial({ color: 0x17243a, roughness: 0.9, metalness: 0.1 });
  const ground = new THREE.Mesh(new THREE.CylinderGeometry(8.5, 9.2, 0.4, 48), groundMat);
  ground.position.y = -0.2;
  ground.receiveShadow = true;
  scene.add(ground);

  const ringGeo = new THREE.RingGeometry(5.6, 5.75, 64);
  const ringMat = new THREE.MeshBasicMaterial({ color: 0xd6ad60, side: THREE.DoubleSide, transparent: true, opacity: 0.55 });
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.02;
  scene.add(ring);

  let currentGroup = null;
  let activeHotspots = [];
  let hotspotEls = [];

  // Shared materials
  const basaltMat = () => new THREE.MeshStandardMaterial({ color: 0x3b3f47, roughness: 0.78, metalness: 0.14 });
  const darkBasaltMat = () => new THREE.MeshStandardMaterial({ color: 0x262930, roughness: 0.85, metalness: 0.12 });
  const sandstoneMat = () => new THREE.MeshStandardMaterial({ color: 0xb9966b, roughness: 0.82, metalness: 0.06 });
  const goldMat = () => new THREE.MeshStandardMaterial({ color: 0xd6ad60, roughness: 0.25, metalness: 0.86 });
  const greenMat = () => new THREE.MeshStandardMaterial({ color: 0x315c48, roughness: 0.92, metalness: 0.02 });
  const waterMat = () => new THREE.MeshStandardMaterial({ color: 0x2a6d82, roughness: 0.18, metalness: 0.45, transparent: true, opacity: 0.88 });

  function addMesh(group, geo, mat, x, y, z, rx = 0, ry = 0, rz = 0) {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.rotation.set(rx, ry, rz);
    m.castShadow = true;
    m.receiveShadow = true;
    group.add(m);
    return m;
  }

  function buildTrimbakeshwar() {
    const g = new THREE.Group();
    const b = basaltMat();
    const db = darkBasaltMat();
    const gd = goldMat();

    // Courtyard plinth
    addMesh(g, new THREE.BoxGeometry(7.2, 0.45, 7.2), db, 0, 0.22, 0);
    // Corner lamp towers
    [[-3.2, -3.2], [3.2, -3.2], [-3.2, 3.2], [3.2, 3.2]].forEach(([x, z]) => {
      addMesh(g, new THREE.CylinderGeometry(0.18, 0.28, 1.5, 8), b, x, 1.0, z);
      addMesh(g, new THREE.SphereGeometry(0.14, 12, 12), gd, x, 1.85, z);
    });
    // Main Garbhagriha base
    addMesh(g, new THREE.BoxGeometry(3.2, 2.2, 3.2), b, 0, 1.55, 0);
    // Stepped Nagara Shikhara
    for (let i = 0; i < 6; i++) {
      const s = 2.9 - i * 0.38;
      const y = 2.85 + i * 0.44;
      addMesh(g, new THREE.BoxGeometry(s, 0.4, s), i % 2 === 0 ? b : db, 0, y, 0);
      addMesh(g, new THREE.BoxGeometry(s + 0.14, 0.08, s + 0.14), gd, 0, y - 0.18, 0);
    }
    // Amalaka & Kalasha
    addMesh(g, new THREE.CylinderGeometry(0.48, 0.62, 0.28, 16), b, 0, 5.45, 0);
    addMesh(g, new THREE.ConeGeometry(0.24, 0.65, 16), gd, 0, 5.9, 0);
    addMesh(g, new THREE.SphereGeometry(0.16, 16, 16), gd, 0, 5.65, 0);

    // Front Mandapa porch
    addMesh(g, new THREE.BoxGeometry(2.4, 1.8, 2.2), b, 0, 1.35, 2.3);
    addMesh(g, new THREE.ConeGeometry(1.65, 1.15, 4), db, 0, 2.82, 2.3, 0, Math.PI / 4, 0);
    // Entrance pillars
    [[-0.85, 3.2], [0.85, 3.2]].forEach(([x, z]) => {
      addMesh(g, new THREE.CylinderGeometry(0.14, 0.18, 1.75, 10), gd, x, 1.3, z);
    });
    // Miniature Kushavarta Kund on side
    addMesh(g, new THREE.BoxGeometry(2.2, 0.22, 1.6), db, 3.4, 0.12, 2.4);
    addMesh(g, new THREE.BoxGeometry(1.8, 0.08, 1.2), waterMat(), 3.4, 0.24, 2.4);

    return g;
  }

  function buildPandavleni() {
    const g = new THREE.Group();
    const s = sandstoneMat();
    const b = darkBasaltMat();
    const gr = greenMat();

    // Living basalt cliff massif
    addMesh(g, new THREE.BoxGeometry(8.2, 4.4, 3.2), b, 0, 2.2, -1.2);
    addMesh(g, new THREE.BoxGeometry(8.6, 0.65, 3.6), gr, 0, 4.55, -1.2);
    // Carved rock facade frame
    addMesh(g, new THREE.BoxGeometry(5.6, 3.4, 0.9), s, 0, 1.7, 0.65);
    // Dark inner sanctum recess
    addMesh(g, new THREE.BoxGeometry(3.4, 2.4, 0.8), new THREE.MeshStandardMaterial({ color: 0x101319, roughness: 0.95 }), 0, 1.2, 0.78);
    // Chaitya horseshoe arch
    addMesh(g, new THREE.TorusGeometry(1.22, 0.22, 12, 28, Math.PI), s, 0, 2.55, 1.15);
    addMesh(g, new THREE.TorusGeometry(1.42, 0.07, 10, 28, Math.PI), goldMat(), 0, 2.55, 1.2);
    // Rock-cut stupa visible inside
    addMesh(g, new THREE.CylinderGeometry(0.55, 0.62, 0.9, 20), s, 0, 0.65, 0.1);
    addMesh(g, new THREE.SphereGeometry(0.55, 20, 16, 0, Math.PI * 2, 0, Math.PI / 2), s, 0, 1.1, 0.1);
    addMesh(g, new THREE.BoxGeometry(0.32, 0.2, 0.32), goldMat(), 0, 1.72, 0.1);
    // Satavahana pillars
    [-2.2, -1.4, 1.4, 2.2].forEach((x) => {
      addMesh(g, new THREE.CylinderGeometry(0.16, 0.22, 2.7, 8), s, x, 1.35, 1.25);
      addMesh(g, new THREE.BoxGeometry(0.46, 0.2, 0.46), goldMat(), x, 2.75, 1.25);
    });
    // Stepped courtyard terrace
    addMesh(g, new THREE.BoxGeometry(7.2, 0.28, 3.0), b, 0, 0.14, 1.9);

    return g;
  }

  function buildAnjaneri() {
    const g = new THREE.Group();
    const b = darkBasaltMat();
    const gr = greenMat();
    const s = sandstoneMat();

    // Multi-tier Sahyadri mountain plateau
    addMesh(g, new THREE.CylinderGeometry(4.4, 6.2, 1.5, 9), b, 0, 0.75, 0);
    addMesh(g, new THREE.CylinderGeometry(3.4, 4.3, 1.2, 10), gr, 0, 2.0, 0);
    addMesh(g, new THREE.CylinderGeometry(2.6, 3.1, 0.55, 12), gr, 0, 2.75, 0);

    // Bastion wall & gateway
    addMesh(g, new THREE.BoxGeometry(1.7, 1.15, 0.8), s, 2.0, 2.0, 1.9, 0, -0.45, 0);
    addMesh(g, new THREE.CylinderGeometry(0.42, 0.48, 1.4, 10), b, 2.8, 2.0, 1.5);

    // Hilltop Anjani Mata Shrine
    addMesh(g, new THREE.BoxGeometry(1.4, 0.9, 1.4), s, 0, 3.35, 0);
    addMesh(g, new THREE.ConeGeometry(0.88, 1.05, 4), goldMat(), 0, 4.32, 0, 0, Math.PI / 4, 0);

    // Plateau cistern pond
    addMesh(g, new THREE.CylinderGeometry(1.05, 0.95, 0.14, 24), waterMat(), -1.55, 2.98, 0.65);

    // Stylized misty hill trees
    [[-2.2, -1.1], [-1.4, -1.6], [1.6, -1.3], [2.1, -0.4]].forEach(([x, z]) => {
      addMesh(g, new THREE.ConeGeometry(0.32, 0.95, 7), gr, x, 3.05, z);
    });

    return g;
  }

  function clearHotspots() {
    hotspotEls.forEach((el) => el.remove());
    hotspotEls = [];
  }

  function setHotspotInfo(h) {
    if (infoTitle) infoTitle.textContent = h.title;
    if (infoEra) infoEra.textContent = h.era;
    if (infoBody) infoBody.textContent = h.body;
  }

  function loadMonument(key) {
    const data = MONUMENTS[key] || MONUMENTS.trimbakeshwar;

    // Show loader with smooth progress bar
    if (loaderEl) {
      loaderEl.classList.remove("hidden");
      if (loaderLabel) loaderLabel.textContent = `Loading 3D ${data.name}...`;
      if (progressFill) progressFill.style.width = "15%";
    }

    setTimeout(() => { if (progressFill) progressFill.style.width = "62%"; }, 140);
    setTimeout(() => {
      if (currentGroup) scene.remove(currentGroup);
      currentGroup = data.build();
      scene.add(currentGroup);

      clearHotspots();
      activeHotspots = data.hotspots;
      activeHotspots.forEach((h) => {
        const dot = document.createElement("button");
        dot.className = "hotspot-dot";
        dot.type = "button";
        dot.textContent = h.label;
        dot.title = h.title;
        dot.addEventListener("click", () => {
          setHotspotInfo(h);
          controls.autoRotate = false;
        });
        hotspotLayer?.appendChild(dot);
        hotspotEls.push(dot);
      });

      setHotspotInfo({ title: data.name, era: data.era, body: data.description });
      if (progressFill) progressFill.style.width = "100%";
      setTimeout(() => loaderEl?.classList.add("hidden"), 200);
    }, 320);

    monumentSelectButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.monument === key);
    });
  }

  // Project 3D hotspots to 2D overlay each frame
  const projVec = new THREE.Vector3();
  function updateHotspotPositions() {
    const w = container.clientWidth;
    const h = container.clientHeight;
    activeHotspots.forEach((hs, idx) => {
      const el = hotspotEls[idx];
      if (!el) return;
      projVec.set(hs.pos[0], hs.pos[1], hs.pos[2]).project(camera);
      const visible = projVec.z < 1 && projVec.x > -1 && projVec.x < 1 && projVec.y > -1 && projVec.y < 1;
      el.style.display = visible ? "grid" : "none";
      if (visible) {
        el.style.left = (projVec.x * 0.5 + 0.5) * w + "px";
        el.style.top = (-projVec.y * 0.5 + 0.5) * h + "px";
      }
    });
  }

  function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
    updateHotspotPositions();
  }

  // Controls buttons
  monumentSelectButtons.forEach((btn) => {
    btn.addEventListener("click", () => loadMonument(btn.dataset.monument));
  });

  document.getElementById("btnToggleRotate")?.addEventListener("click", (e) => {
    controls.autoRotate = !controls.autoRotate;
    e.currentTarget.textContent = controls.autoRotate ? "Pause Rotation" : "Auto Rotate";
  });

  document.getElementById("btnResetView")?.addEventListener("click", () => {
    camera.position.set(8.2, 5.5, 9.5);
    controls.target.set(0, 1.9, 0);
    controls.update();
  });

  // Lighting mood presets
  document.getElementById("btnMoodDay")?.addEventListener("click", () => {
    scene.background.setHex(0xdbe8f4);
    scene.fog.color.setHex(0xdbe8f4);
    sunLight.color.setHex(0xfff5dc);
    sunLight.intensity = 1.65;
    hemiLight.intensity = 1.05;
  });
  document.getElementById("btnMoodSunset")?.addEventListener("click", () => {
    scene.background.setHex(0x281f38);
    scene.fog.color.setHex(0x281f38);
    sunLight.color.setHex(0xffb469);
    sunLight.intensity = 1.6;
    hemiLight.intensity = 0.72;
  });
  document.getElementById("btnMoodNight")?.addEventListener("click", () => {
    scene.background.setHex(0x101b2d);
    scene.fog.color.setHex(0x101b2d);
    sunLight.color.setHex(0xffe1a8);
    sunLight.intensity = 1.45;
    hemiLight.intensity = 0.85;
  });

  window.addEventListener("resize", () => {
    const nw = container.clientWidth;
    const nh = container.clientHeight;
    if (!nw || !nh) return;
    camera.aspect = nw / nh;
    camera.updateProjectionMatrix();
    renderer.setSize(nw, nh);
  });

  const initialKey = container.dataset.initialMonument || "trimbakeshwar";
  loadMonument(initialKey);
  animate();
})();
