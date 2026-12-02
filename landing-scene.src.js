// The siliconwat.org landing's 3D scene, prototype (A775(b), /build phase 3). Bundled by the README's step (three@0.187.0 +
// esbuild, in a temporary folder so no node_modules lands here). Nothing is downloaded but this file: every shape is
// generated below, one unit = one metre.
//
// What it draws (founder 2026-12-01): a Silica Wat is a REST AREA standing on its own on a walking path, never beside a
// village wat: an open-sided sala with a glass roof over deep eaves (⛔ never a sealed glass box), hammocks between its
// posts, a kitchen, garden beds, a pond with lotuses, shade trees. B-Monk caretakers are clay jars on two legs, stone gray,
// a light in a window in the body and an INDIGO work apron at the waist (⛔ never a robe, never a cloth over one shoulder,
// never saffron, orange, ochre, maroon or white). Walkers carry packs and sticks, in lay clothes. ⛔ No robed figure, no
// Buddha image, no shrine. The many rest areas of step 3 sit on a mesh of footpaths with no centre and no hub, each with the
// same light; the land is imagined (plains, hills, a coast), never a map.
//
// One scroll drives one camera: dusk on the path, the rest area ahead (0) → under the eaves, the garden and the kitchen (1)
// → the camera rises over many rest areas (2) → first light, a walker setting out (3).
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, LineSegments, BoxGeometry, EdgesGeometry, LatheGeometry, PlaneGeometry,
  CylinderGeometry, SphereGeometry, CircleGeometry, ConeGeometry, TubeGeometry, BufferGeometry, Float32BufferAttribute,
  MeshStandardMaterial, MeshBasicMaterial, LineBasicMaterial, PointsMaterial, SpriteMaterial, Sprite, Points, InstancedMesh,
  Object3D, CanvasTexture, Color, Vector2, Vector3, PointLight, AmbientLight, HemisphereLight, AdditiveBlending, DoubleSide,
  MathUtils, CatmullRomCurve3, QuadraticBezierCurve3,
} from "three";

const C = JSON.parse(document.getElementById("scene-colors").textContent);
const canvas = document.getElementById("scene");
const root = document.documentElement;
const debug = /[?&]debug\b/.test(location.search);
const snap = /[?&]beat=\d/.test(location.search); // screenshots: jump straight to the scroll position, no easing

function gl2() {
  try { return !!document.createElement("canvas").getContext("webgl2"); } catch (e) { return false; }
}
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const saveData = !!(navigator.connection && navigator.connection.saveData);
if (reduce || saveData || !gl2() || /[?&]stills\b/.test(location.search)) {
  root.classList.add("stills"); // the four drawn stills stand in; nothing below runs
} else {
  try { start(); } catch (e) { root.classList.add("stills"); console.error(e); }
}

function seeded(seed) {
  let s = seed;
  return () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648);
}
const sstep = (a, b, x) => { const t = MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

function glowTexture(inner, outer) {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, inner); r.addColorStop(1, outer);
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new CanvasTexture(c);
}

function start() {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", logarithmicDepthBuffer: true });
  const scene = new Scene();
  const camera = new PerspectiveCamera(45, 1, 0.5, 6000);
  const bg = new Color(C.NIGHT), night = new Color(C.NIGHT), dawn = new Color(C.DAWN);
  scene.background = bg;
  const rnd = seeded(11);
  const o = new Object3D();
  const mat = (color, extra) => new MeshStandardMaterial(Object.assign({ color, roughness: 0.9, metalness: 0 }, extra || {}));

  // ── materials, shared by every rest area ──────────────────────────────────────────────────────────────────────────
  const M = {
    ground: mat(C.GROUND), ground2: mat(C.GROUND_2), path: mat(C.PATH), soil: mat(C.SOIL), leaf: mat(C.LEAF), leaf2: mat(C.LEAF_2),
    post: mat(C.WALL_DIM), plinth: mat(C.CLAY_EDGE), wall: mat(C.WALL), roof: mat(C.ROOF), trunk: mat(C.PALM),
    pond: mat(C.POND, { roughness: 0.3 }), lotus: mat(C.LOTUS), sea: mat(C.SEA, { roughness: 0.4 }),
    clay: mat(C.CLAY), clayEdge: mat(C.CLAY_EDGE), apron: mat(C.APRON), pack: mat(C.PACK), hair: mat(C.HAIR),
    cloth1: mat(C.CLOTH_1), cloth2: mat(C.CLOTH_2), cloth3: mat(C.CLOTH_3), skin1: mat(C.SKIN_1), skin2: mat(C.SKIN_2), skin3: mat(C.SKIN_3),
    glass: new MeshStandardMaterial({ color: C.GLASS, transparent: true, opacity: 0.32, roughness: 0.15, metalness: 0, depthWrite: false, side: DoubleSide }),
    light: new MeshBasicMaterial({ color: C.LIGHT }),
  };
  const glassEdge = new LineBasicMaterial({ color: C.GLASS_EDGE, transparent: true, opacity: 0.8 });
  const glowMat = new SpriteMaterial({ map: glowTexture("rgba(255,211,138,.9)", "rgba(255,211,138,0)"), blending: AdditiveBlending,
                                       transparent: true, depthWrite: false });

  // ── the ground: plains, low hills, a far ridge, a coast to the east ───────────────────────────────────────────────
  const ground = new Mesh(new PlaneGeometry(6000, 6000), M.ground); ground.rotation.x = -Math.PI / 2; scene.add(ground);
  const sea = new Mesh(new PlaneGeometry(2600, 6000), M.sea); sea.rotation.x = -Math.PI / 2; sea.position.set(2400, 0.4, 0); scene.add(sea);
  const hills = new Group(); scene.add(hills);
  for (let i = 0; i < 14; i++) {
    const r = 120 + rnd() * 260, h = 18 + rnd() * 60;
    const hill = new Mesh(new SphereGeometry(1, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), i % 2 ? M.ground2 : M.ground);
    const a = rnd() * Math.PI * 2, d = 700 + rnd() * 1500;
    hill.scale.set(r, h, r * (0.6 + rnd() * 0.6)); hill.position.set(Math.cos(a) * d - 300, 0, Math.sin(a) * d);
    hills.add(hill);
  }
  const ridge = new Mesh(new SphereGeometry(1, 32, 8, 0, Math.PI * 2, 0, Math.PI / 2), M.ground2);
  ridge.scale.set(1800, 220, 300); ridge.position.set(-400, -30, -2600); scene.add(ridge);

  // ── one rest area, built once and reused small in step 3 ──────────────────────────────────────────────────────────
  function sala(full) {
    const g = new Group();
    const plinth = new Mesh(new BoxGeometry(14, 0.5, 9), M.plinth); plinth.position.y = 0.25; g.add(plinth);
    const posts = [];
    for (let i = 0; i < 6; i++) for (const z of [-4, 4]) posts.push([-6.5 + i * 2.6, z]);
    for (const [x, z] of posts) { const p = new Mesh(new CylinderGeometry(0.12, 0.14, 3.2, 6), M.post); p.position.set(x, 2.1, z); g.add(p); }
    // the deep hip roof: a four-sided frustum, its eaves well past the posts; glass panes with their frame drawn
    const roofGeo = new CylinderGeometry(0.42, 1, 2.6, 4, 1, true); roofGeo.rotateY(Math.PI / 4);
    const roof = new Mesh(roofGeo, M.glass); roof.scale.set(13.5, 1, 9); roof.position.y = 5; g.add(roof);
    const edges = new LineSegments(new EdgesGeometry(roofGeo), glassEdge); edges.scale.copy(roof.scale); edges.position.copy(roof.position); g.add(edges);
    const ridge = new Mesh(new BoxGeometry(8, 0.12, 0.3), M.post); ridge.position.y = 6.3; g.add(ridge);
    // lamps under the eaves: the same light at every rest area
    for (const x of [-4, 0, 4]) {
      const lamp = new Mesh(new SphereGeometry(0.16, 10, 8), M.light); lamp.position.set(x, 3.4, 0); g.add(lamp);
      const glow = new Sprite(glowMat); glow.position.copy(lamp.position); glow.scale.set(full ? 3.2 : 20, full ? 3.2 : 20, 1); g.add(glow);
    }
    if (!full) return g;
    // hammocks between the posts: what says REST at a glance
    for (const [x0, x1, z, m] of [[-6.5, -3.9, -4, M.cloth1], [1.3, 3.9, 4, M.cloth2], [-3.9, -1.3, 4, M.cloth3]]) {
      const curve = new QuadraticBezierCurve3(new Vector3(x0, 2.3, z), new Vector3((x0 + x1) / 2, 1.05, z), new Vector3(x1, 2.3, z));
      g.add(new Mesh(new TubeGeometry(curve, 16, 0.16, 6, false), m));
    }
    // mats and a low table where a meal is eaten
    const table = new Mesh(new BoxGeometry(3, 0.35, 1.1), M.post); table.position.set(1.5, 0.68, -0.6); g.add(table);
    return g;
  }

  function kitchen() {
    const g = new Group();
    const body = new Mesh(new BoxGeometry(4, 2.6, 3.4), M.wall); body.position.y = 1.3; g.add(body);
    const roofGeo = new CylinderGeometry(0.01, 2.9, 1.6, 4, 1); roofGeo.rotateY(Math.PI / 4);
    const roof = new Mesh(roofGeo, M.roof); roof.scale.set(1, 1, 0.85); roof.position.y = 3.4; g.add(roof);
    const hearth = new Sprite(glowMat); hearth.position.set(0, 1, 1.8); hearth.scale.set(3, 3, 1); g.add(hearth);
    return g;
  }

  function tree(x, z, s) {
    const g = new Group();
    const t = new Mesh(new CylinderGeometry(0.25 * s, 0.35 * s, 4 * s, 6), M.trunk); t.position.y = 2 * s; g.add(t);
    for (const [dx, dy, dz, r] of [[0, 5.4, 0, 2.6], [1.6, 4.6, 0.4, 2], [-1.5, 4.8, -0.5, 2.1]]) {
      const c = new Mesh(new SphereGeometry(r * s, 10, 8), M.leaf); c.position.set(dx * s, dy * s, dz * s); g.add(c);
    }
    g.position.set(x, 0, z); return g;
  }

  // a B-Monk: a lidded clay jar on two short legs, its light in a window; an indigo apron at the WAIST, never over a shoulder
  const jarProfile = [[0, 0], [0.32, 0], [0.46, 0.25], [0.5, 0.55], [0.42, 0.9], [0.3, 1.05], [0.3, 1.1]].map(([x, y]) => new Vector2(x, y));
  const jarGeo = new LatheGeometry(jarProfile, 18);
  const lidGeo = new SphereGeometry(0.33, 16, 6, 0, Math.PI * 2, 0, Math.PI / 2);
  const apronGeo = new CylinderGeometry(0.505, 0.44, 0.48, 18, 1, true, -Math.PI * 0.42, Math.PI * 0.84);
  function bmonk(x, z, rot, carry) {
    const g = new Group();
    for (const dx of [-0.16, 0.16]) { const leg = new Mesh(new CylinderGeometry(0.08, 0.09, 0.3, 6), M.clayEdge); leg.position.set(dx, 0.15, 0); g.add(leg); }
    const jar = new Mesh(jarGeo, M.clay); jar.position.y = 0.3; g.add(jar);
    const lid = new Mesh(lidGeo, M.clay); lid.position.y = 1.4; g.add(lid);
    const knob = new Mesh(new CylinderGeometry(0.05, 0.06, 0.12, 6), M.clayEdge); knob.position.y = 1.78; g.add(knob);
    const apron = new Mesh(apronGeo, M.apron); apron.position.y = 0.58; g.add(apron);             // the waist band down
    const tie = new Mesh(new CylinderGeometry(0.515, 0.515, 0.05, 18, 1, true), M.apron); tie.position.y = 0.83; g.add(tie);
    const win = new Mesh(new CircleGeometry(0.11, 12), M.light); win.position.set(0, 1.05, 0.47); win.rotation.x = -0.25; g.add(win);
    if (carry) { const basket = new Mesh(new CylinderGeometry(0.28, 0.2, 0.22, 10), M.soil); basket.position.set(0, 0.95, 0.62); g.add(basket);
                 const greens = new Mesh(new SphereGeometry(0.2, 8, 6), M.leaf2); greens.position.set(0, 1.08, 0.62); g.add(greens); }
    g.position.set(x, 0, z); g.rotation.y = rot; return g;
  }

  // a walker: lay clothes, a pack, a stick (a drawn figure, never a real person)
  function walker(x, z, rot, cloth, skin) {
    const g = new Group();
    for (const dx of [-0.11, 0.11]) { const leg = new Mesh(new CylinderGeometry(0.07, 0.07, 0.8, 6), M.post); leg.position.set(dx, 0.4, 0); g.add(leg); }
    const body = new Mesh(new CylinderGeometry(0.2, 0.26, 0.75, 8), cloth); body.position.y = 1.18; g.add(body);
    const head = new Mesh(new SphereGeometry(0.15, 10, 8), skin); head.position.y = 1.72; g.add(head);
    const hair = new Mesh(new SphereGeometry(0.155, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), M.hair); hair.position.y = 1.74; g.add(hair);
    const pack = new Mesh(new BoxGeometry(0.36, 0.48, 0.22), M.pack); pack.position.set(0, 1.25, -0.28); g.add(pack);
    const stick = new Mesh(new CylinderGeometry(0.025, 0.025, 1.6, 5), M.path); stick.position.set(0.32, 0.85, 0.18); stick.rotation.z = -0.12; g.add(stick);
    g.position.set(x, 0, z); g.rotation.y = rot; return g;
  }

  // ── the rest area of steps 0, 1 and 3, at the origin; the walking path runs past it from the south-west to the north ──
  const home = new Group(); scene.add(home);
  home.add(sala(true));
  const k = kitchen(); k.position.set(10, 0, -2); home.add(k);
  home.add(tree(-11, -5, 1.1), tree(12, 6, 1), tree(-8, 9, 0.9), tree(4, -10, 1.2));
  // garden beds in rows, plants instanced
  const NB = 6, bedGeo = new BoxGeometry(7, 0.25, 0.9), beds = new InstancedMesh(bedGeo, M.soil, NB);
  const NPL = NB * 9, plants = new InstancedMesh(new SphereGeometry(0.32, 8, 6), M.leaf2, NPL);
  for (let i = 0; i < NB; i++) {
    o.position.set(2 + (i % 2) * 8, 0.12, 9 + Math.floor(i / 2) * 1.9); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); o.updateMatrix(); beds.setMatrixAt(i, o.matrix);
    for (let j = 0; j < 9; j++) {
      const s = 0.7 + rnd() * 0.6;
      o.position.set(2 + (i % 2) * 8 - 3.2 + j * 0.8, 0.4, 9 + Math.floor(i / 2) * 1.9); o.scale.set(s, s, s); o.updateMatrix(); plants.setMatrixAt(i * 9 + j, o.matrix);
    }
  }
  home.add(beds, plants);
  // the pond: lotus pads on the water, flowers rising from it
  const pond = new Mesh(new CircleGeometry(4.5, 32), M.pond); pond.rotation.x = -Math.PI / 2; pond.scale.set(1.3, 1, 1); pond.position.set(-10, 0.1, 6); home.add(pond);
  for (let i = 0; i < 9; i++) {
    const a = rnd() * Math.PI * 2, r = rnd() * 3.4;
    const pad = new Mesh(new CircleGeometry(0.45, 12), M.leaf); pad.rotation.x = -Math.PI / 2; pad.position.set(-10 + Math.cos(a) * r * 1.3, 0.2, 6 + Math.sin(a) * r); home.add(pad);
    if (i % 3 === 0) { const fl = new Mesh(new ConeGeometry(0.18, 0.35, 6), M.lotus); fl.position.set(pad.position.x, 0.45, pad.position.z); home.add(fl); }
  }
  // the walking path: a strip that comes from the viewer, passes the rest area and goes on over the land
  function strip(points, width, material, y) {
    const curve = new CatmullRomCurve3(points.map(([x, z]) => new Vector3(x, 0, z)));
    const N = 120, pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const p = curve.getPoint(i / N), t = curve.getTangent(i / N), n = new Vector3(-t.z, 0, t.x).multiplyScalar(width / 2);
      pos.push(p.x + n.x, y, p.z + n.z, p.x - n.x, y, p.z - n.z);
      if (i < N) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    const g = new BufferGeometry(); g.setAttribute("position", new Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return new Mesh(g, material);
  }
  scene.add(strip([[-14, 90], [-9, 40], [-4, 16], [-2, 6.5], [6, -8], [2, -40], [-30, -120], [-60, -260]], 2.2, M.path, 0.12));

  // the people: B-Monks at the garden and the kitchen, walkers arriving and resting
  home.add(bmonk(4, 11, 0.4, true), bmonk(9.5, 1.2, -0.6, false), bmonk(11, 9.6, -1.2, false));
  const walkerA = walker(-6.5, 24, Math.PI * 0.95, M.cloth1, M.skin2); scene.add(walkerA);           // arriving along the path
  home.add(walker(-2.5, -1.8, 0.6, M.cloth3, M.skin3));                                                // resting under the eaves
  const walkerDawn = walker(-5.5, 15, 0.15, M.cloth2, M.skin1); scene.add(walkerDawn);              // setting out at first light, toward you

  // ── step 3: many rest areas on a mesh of footpaths across the land, each with the same light; no centre, no hub ──────
  const many = new Group(); scene.add(many);
  const sites = [[0, 0]];
  for (let gx = -3; gx <= 3; gx++) for (let gz = -3; gz <= 2; gz++) {
    if (gx === 0 && gz === 0) continue;
    const x = gx * 230 + (rnd() - 0.5) * 120, z = gz * 230 + (rnd() - 0.5) * 120;
    if (x > 1050) continue; // the coast
    sites.push([x, z]);
  }
  const small = sala(false);
  for (const [x, z] of sites.slice(1)) {
    const s = small.clone(); s.position.set(x, 0, z); s.rotation.y = rnd() * Math.PI; many.add(s);
    many.add(tree(x - 14, z + 6, 1.4));
  }
  const pathMat = new LineBasicMaterial({ color: C.PATH, transparent: true, opacity: 0.55 });
  const pp = [];
  for (let i = 0; i < sites.length; i++) for (let j = i + 1; j < sites.length; j++) {
    const [ax, az] = sites[i], [bx, bz] = sites[j];
    if (Math.hypot(ax - bx, az - bz) < 330) pp.push(ax, 1.2, az, bx, 1.2, bz); // neighbours only: a mesh, never spokes
  }
  const pathGeo = new BufferGeometry(); pathGeo.setAttribute("position", new Float32BufferAttribute(pp, 3));
  const paths = new LineSegments(pathGeo, pathMat); scene.add(paths);

  // ── light: the lamps of the rest area, the stars, the sun rising in the north at dawn ──────────────────────────────
  const amb = new AmbientLight(0xffffff, 0.35); scene.add(amb);
  const hemi = new HemisphereLight(C.DAWN_2, C.GROUND, 0.2); scene.add(hemi);
  const lamp = new PointLight(C.LIGHT, 60, 26, 1.4); lamp.position.set(0, 3.2, 0); scene.add(lamp);
  const sun = new Sprite(new SpriteMaterial({ map: glowTexture("rgba(255,244,214,.95)", "rgba(255,226,163,0)"), blending: AdditiveBlending,
                                             transparent: true, depthWrite: false }));
  sun.position.set(-20, 80, -700); sun.scale.set(170, 170, 1); scene.add(sun);
  const sp = [];
  for (let i = 0; i < 700; i++) {
    const a = rnd() * Math.PI * 2, e = 0.12 + rnd() * 1.3, r = 3500;
    sp.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r);
  }
  const starGeo = new BufferGeometry(); starGeo.setAttribute("position", new Float32BufferAttribute(sp, 3));
  const starMat = new PointsMaterial({ color: C.DUSK_INK, size: 1.4, sizeAttenuation: false, transparent: true, opacity: 0.8 });
  scene.add(new Points(starGeo, starMat));

  // ── the four camera stops (metres); a phone stands back further than a wide screen ────────────────────────────────
  const K = [
    { pos: [-12, 4.2, 44], at: [-1, 3, 0], fov: 42, back: 1.55 },        // 0 dusk on the path, the rest area ahead
    { pos: [-5, 2.4, 17], at: [5, 1.2, 6], fov: 50, back: 1.35 },        // 1 under the eaves' edge: beds, kitchen, B-Monks
    { pos: [-420, 760, 900], at: [-60, 0, -60], fov: 48, back: 1.25 },  // 2 risen over many rest areas
    { pos: [3, 3.4, 30], at: [-2, 5, -60], fov: 46, back: 1.4 },         // 3 first light: the walker sets out, the sun ahead
  ];
  const V = (a) => new Vector3(a[0], a[1], a[2]);
  function placed(kk) {
    const pos = V(kk.pos), at = V(kk.at);
    if (camera.aspect >= 1) return { pos, at };
    return { pos: at.clone().add(pos.clone().sub(at).multiplyScalar(kk.back)), at };
  }

  const cGround = new Color(C.GROUND), cDawnGround = new Color(C.LEAF), cGround2 = new Color(C.GROUND_2), cDawnHill = new Color(C.LEAF_2);
  const cSea = new Color(C.SEA), cDawnSea = new Color(C.GLASS);
  function apply(p) {
    const i = Math.min(2, Math.floor(p)), f = sstep(0, 1, p - i);
    camera.fov = MathUtils.lerp(K[i].fov, K[i + 1].fov, f);
    camera.updateProjectionMatrix();
    const a = placed(K[i]), b = placed(K[i + 1]);
    camera.position.lerpVectors(a.pos, b.pos, f);
    camera.lookAt(new Vector3().lerpVectors(a.at, b.at, f));
    const day = sstep(2.35, 3, p), wide = sstep(1.2, 2, p) * (1 - sstep(2.3, 2.9, p));
    bg.copy(night).lerp(dawn, day);
    M.ground.color.copy(cGround).lerp(cDawnGround, day);
    M.ground2.color.copy(cGround2).lerp(cDawnHill, day);
    M.sea.color.copy(cSea).lerp(cDawnSea, day);
    amb.intensity = 0.35 + 0.9 * day + 0.6 * wide; hemi.intensity = 0.2 + 1.2 * day + 0.5 * wide;
    lamp.intensity = 60 * (1 - 0.85 * day);
    glowMat.opacity = 0.95 * (1 - 0.8 * day);
    starMat.opacity = 0.8 * (1 - day);
    sun.material.opacity = day;
    many.visible = paths.visible = wide > 0.01;
    pathMat.opacity = 0.55 * wide;
    walkerA.visible = p < 1.6;
    walkerDawn.visible = p > 2.4;
  }

  // ── scroll → p, from the four beat sections' tops ─────────────────────────────────────────────────────────────────
  const beats = [...document.querySelectorAll("[data-beat]")].sort((x, y) => +x.dataset.beat - +y.dataset.beat);
  let tops = [];
  function measure() { tops = beats.map((el) => el.getBoundingClientRect().top + scrollY); }
  function target() {
    const y = scrollY;
    for (let i = 0; i < 3; i++) if (y < tops[i + 1]) return MathUtils.clamp(i + (y - tops[i]) / (tops[i + 1] - tops[i]), 0, 3);
    return 3;
  }
  function resize() {
    const w = innerWidth, h = innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    measure(); dirty = true;
  }
  let dirty = true, pCur = 0, pWant = 0, frames = 0, last = performance.now(), fps = 0;
  const hud = debug ? document.body.appendChild(Object.assign(document.createElement("div"), { className: "hud" })) : null;
  addEventListener("resize", resize);
  addEventListener("scroll", () => { pWant = target(); }, { passive: true });
  resize(); pWant = pCur = target();
  root.classList.add("live");
  function frame(t) {
    if (!document.hidden) {
      const d = pWant - pCur;
      if (snap && d !== 0) { pCur = pWant; dirty = true; }
      else if (Math.abs(d) > 1e-4) { pCur += d * 0.16; dirty = true; } else if (pCur !== pWant) { pCur = pWant; dirty = true; }
      if (dirty) { apply(pCur); renderer.render(scene, camera); dirty = false; frames++; }
      if (hud && t - last > 500) { fps = Math.round((frames * 1000) / (t - last)); frames = 0; last = t; hud.textContent = "p " + pCur.toFixed(2) + " · " + fps + " fps · dpr " + renderer.getPixelRatio(); }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
