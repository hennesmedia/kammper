import * as THREE from 'three';
import { OrbitControls } from './lib/OrbitControls.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { DRACOLoader } from './lib/DRACOLoader.js';
import { RGBELoader } from './lib/RGBELoader.js';

const IN = 0.0254, P = (x, y, z) => new THREE.Vector3(x * IN, z * IN, -y * IN);
const COL = { fresh: 0x1f6fe0, hot: 0xd8361f, gray: 0x8b959c, black: 0x23292d, gas: 0xe0a800, elec: 0xf07a1a, ac: 0x1b9bb0, drain: 0x5fb7c6, heat: 0xb0452f, frame: 0x6c7a84, axle: 0x55626b, jack: 0x55626b, tire: 0x2a2f33, rail: 0x6c7a84, steel: 0xaeb6bb, bath: 0xe6eaec, appl: 0xaeb6bb, well: 0xc9d1d5 };
const SETS = { water: ['fresh'], hot: ['hot'], drains: ['gray', 'black'], gas: ['gas'], power: ['elec'], air: ['ac', 'drain', 'heat'], frame: ['frame', 'axle', 'jack', 'tire', 'rail'] };
const PANO = { R: 2, U: 2, L: 2, S: 2 };

export async function start(root, base = '') {
  const stage = root.querySelector('.v-stage'), note = root.querySelector('.v-note'), $ = (s) => [...root.querySelectorAll(s)];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.95; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; stage.append(gl.domElement);
  gl.domElement.setAttribute('role', 'img'); gl.domElement.setAttribute('aria-label', '3D model of the camper. Drag to turn it.');
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 0.05, 200), ctl = new OrbitControls(cam, gl.domElement);
  ctl.enableDamping = true; ctl.enableZoom = false; ctl.enablePan = false; ctl.maxPolarAngle = Math.PI * 0.497; gl.domElement.style.touchAction = 'pan-y'; ctl.autoRotateSpeed = 0.7;
  const pm = new THREE.PMREMGenerator(gl); new RGBELoader().load(base + 'lib/sky.hdr', (t) => { scene.environment = pm.fromEquirectangular(t).texture; t.dispose(); });
  scene.environmentIntensity = 0.75;
  const sun = new THREE.DirectionalLight(0xfff1e0, 2.2); sun.position.set(6, 9, 7); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 5; scene.add(sun, sun.target);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.22 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -28 * IN; floor.receiveShadow = true; scene.add(floor);
  const dl = new DRACOLoader().setDecoderPath(base + 'lib/draco/'), gltf = new GLTFLoader().setDRACOLoader(dl), cache = {};
  const load = (n) => cache[n] ??= gltf.loadAsync(`${base}models/${n}.glb`).then(({ scene: s }) => { s.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.material.side = THREE.DoubleSide; } }); s.visible = false; scene.add(s); return s; });
  const [plans, sys] = await Promise.all(['data/plans.json', 'data/systems.json'].map((u) => fetch(base + u).then((r) => r.json())));
  const st = { model: root.dataset.model || 'U', view: root.dataset.view || 'outside', bed: 1, bedNow: 1, sets: new Set(Object.keys(SETS)) }; let sysG = {}, ghost = {}, pano, token = 0, picked;

  function buildSys(id) {
    if (sysG[id]) return sysG[id]; const g = new THREE.Group();
    const mk = (k) => new THREE.MeshStandardMaterial({ color: COL[k] ?? 0x999999, roughness: 0.45, metalness: k === 'frame' || k === 'steel' ? 0.5 : 0.05 });
    for (const [n, b] of Object.entries(sys[id].boxes)) {
      if (['slide', 'sofa', 'appl', 'well', 'cover'].includes(b.g)) continue; const [x0, x1, y0, y1, z0, z1] = b.q; let geo, rot = 0;
      if (b.g === 'tire') { geo = new THREE.CylinderGeometry(14 * IN, 14 * IN, (n.startsWith('Spare') ? z1 - z0 : y1 - y0) * IN, 48); if (!n.startsWith('Spare')) rot = Math.PI / 2; }
      else if (n.startsWith('Propane')) geo = new THREE.CapsuleGeometry((x1 - x0) / 2 * IN, (z1 - z0 - (x1 - x0)) * IN, 8, 32);
      else geo = new THREE.BoxGeometry((x1 - x0) * IN, (z1 - z0) * IN, (y1 - y0) * IN);
      const m = new THREE.Mesh(geo, mk(b.g)); m.position.copy(P((x0 + x1) / 2, (y0 + y1) / 2, b.g === 'tire' && rot ? -14 : (z0 + z1) / 2)); m.rotation.x = rot; m.userData = { n, g: b.g }; m.castShadow = true; g.add(m);
    }
    for (const [n, q] of Object.entries(sys[id].pipes)) {
      const mat = mk(q.g), pts = q.p.map((p) => P(...p)); const r = Math.max(q.r, 0.5) * IN, gr = new THREE.Group();
      for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], L = a.distanceTo(b); if (L < 1e-4) continue; const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 14), mat); m.position.lerpVectors(a, b, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); const s = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), mat); s.position.copy(b); for (const o of [m, s]) { o.userData = { n, g: q.g }; o.castShadow = true; gr.add(o); } }
      gr.userData.g = q.g; g.add(gr);
    }
    g.visible = false; scene.add(g); return sysG[id] = g;
  }
  async function getGhost(k) {
    if (ghost[k]) return ghost[k]; const s = (await load('out-' + k)).clone(true); s.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshStandardMaterial({ color: 0x9fb2bd, transparent: true, opacity: 0.1, depthWrite: false, side: THREE.DoubleSide }); o.castShadow = false; o.receiveShadow = false; } }); scene.add(s); return ghost[k] = s;
  }
  function frame(kind) {
    const p = plans.plans.find((q) => q.id === st.model), slide = p.id !== 'R' && st.bed && kind !== 'systems', x0 = slide ? -53 : 0, x1 = p.length + 60, c = P((x0 + x1) / 2, 48, kind === 'outside' ? 18 : kind === 'systems' ? 14 : 4), wide = stage.clientWidth / stage.clientHeight;
    const span = (x1 - x0) * IN, d = (span / 2) / Math.tan(THREE.MathUtils.degToRad(16)) / Math.min(wide, 2.1) * (wide < 1 ? 1.02 : 1.2) + 0.8; ctl.target.copy(c); sun.target.position.copy(c); sun.position.set(c.x + 3, 9, c.z + 7);
    const dir = kind === 'outside' ? [0.62, 0.2, 0.76] : kind === 'systems' ? [0.45, 0.42, 0.79] : [0.24, 0.93, 0.5]; cam.position.copy(c).add(new THREE.Vector3(...dir).normalize().multiplyScalar(d * (kind === 'roof' ? 1.1 : 1))); cam.fov = 32; cam.updateProjectionMatrix();
  }
  async function show(reframe = true) {
    const t = ++token, { model, view } = st, k = model === 'R' ? 'R' : 'T'; root.dataset.busy = ''; picked = null; note.textContent = '';
    let on = [];
    if (view === 'inside') {
      const tex = await new THREE.TextureLoader().loadAsync(`${base}img/${model}-pano${st.spot || 1}.jpg`); if (t !== token) return; tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
      if (!pano) { const g = new THREE.SphereGeometry(20, 64, 40); g.scale(-1, 1, 1); pano = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ toneMapped: false })); scene.add(pano); } pano.material.map?.dispose(); pano.material.map = tex; pano.material.needsUpdate = true; on = [pano];
    } else if (view === 'systems') { on = [buildSys(model), await getGhost(k)]; } else on = [await load(view === 'roof' ? model : 'out-' + k)];
    if (t !== token) return;
    scene.children.forEach((o) => { if (o.isLight || o === sun.target || o === floor) return; o.visible = on.includes(o); }); floor.visible = view !== 'inside'; delete root.dataset.busy;
    root.dataset.view = view; root.dataset.model = model;
    if (view === 'inside') { ctl.enableZoom = false; ctl.minPolarAngle = Math.PI * 0.25; ctl.maxPolarAngle = Math.PI * 0.75; ctl.rotateSpeed = -0.35; ctl.target.set(0, 0, 0); const a = st.spot === 2 ? Math.PI : 0; cam.position.set(0.01 * Math.cos(a), 0, 0.01 * Math.sin(a)); cam.fov = stage.clientWidth < 700 ? 88 : 72; cam.updateProjectionMatrix(); ctl.autoRotate = false; }
    else { ctl.minPolarAngle = 0; ctl.maxPolarAngle = view === 'systems' ? Math.PI * 0.8 : Math.PI * 0.497; ctl.rotateSpeed = 0.7; if (reframe) frame(view); floor.visible = view !== 'systems'; ctl.autoRotate = !reduced && view === 'outside'; }
    sets(); place(); ctl.update();
    note.textContent = { outside: 'Drag to turn it', roof: 'Drag to turn it. The roof is lifted off.', systems: 'Tap any part to see what it is', inside: 'Drag to look around' }[view];
  }
  function sets() { const g = sysG[st.model]; if (!g) return; const want = new Set([...st.sets].flatMap((s) => SETS[s]).concat(['steel', 'bath'])); g.children.forEach((o) => { o.visible = want.has(o.userData.g); }); }
  function place() { const off = (1 - st.bedNow) * 53 * IN; scene.traverse((o) => { if (o.name === 'Slide') { o.position.x = off; } if (o.name === 'SlideFace') o.visible = st.bedNow < 0.03; if (o.name === 'Legs') o.visible = st.bedNow > 0.97; if (o.name === 'Camp') o.visible = st.bedNow > 0.6; }); }
  const press = (sel, key, val) => $(sel).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset[key] === val)));
  root.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
    if (d.m) { st.model = d.m; st.bed = st.bedNow = 1; press('[data-m]', 'm', d.m); label(); show(); root.dispatchEvent(new CustomEvent('model', { detail: d.m })); }
    if (d.v) { st.view = d.v; press('[data-v]', 'v', d.v); show(); }
    if (d.spot) { st.spot = +d.spot; press('[data-spot]', 'spot', d.spot); show(); }
    if ('bed' in d) { st.bed = 1 - st.bed; label(); }
    if (d.set) { st.sets.has(d.set) ? st.sets.delete(d.set) : st.sets.add(d.set); b.setAttribute('aria-pressed', String(st.sets.has(d.set))); sets(); }
  });
  function label() { $('[data-bed]').forEach((b) => { b.textContent = st.bed ? 'Slide the bed in' : 'Slide the bed out'; }); }
  const ray = new THREE.Raycaster(); let dn;
  gl.domElement.addEventListener('pointerdown', (e) => { dn = [e.clientX, e.clientY]; ctl.autoRotate = false; });
  gl.domElement.addEventListener('pointerup', (e) => {
    if (st.view !== 'systems' || !dn || Math.hypot(e.clientX - dn[0], e.clientY - dn[1]) > 6) return; const r = gl.domElement.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), cam);
    const h = ray.intersectObjects(sysG[st.model].children.filter((o) => o.visible), true)[0]; if (picked) picked.material.emissive?.setHex(0); picked = h?.object; if (picked) { picked.material.emissive.setHex(0x553311); note.textContent = picked.userData.n; } else note.textContent = 'Tap any part to see what it is';
  });
  const size = () => { const w = stage.clientWidth, h = stage.clientHeight; gl.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); }; new ResizeObserver(size).observe(stage); size();
  let live = true; new IntersectionObserver(([e]) => { live = e.isIntersecting; }).observe(stage);
  gl.setAnimationLoop(() => { if (!live) return; if (Math.abs(st.bedNow - st.bed) > 0.001) { st.bedNow += reduced ? st.bed - st.bedNow : Math.sign(st.bed - st.bedNow) * Math.min(0.012, Math.abs(st.bed - st.bedNow)); place(); } ctl.update(); gl.render(scene, cam); });
  press('[data-m]', 'm', st.model); press('[data-v]', 'v', st.view); press('[data-spot]', 'spot', '1'); label(); await show(); root.dataset.ready = '';
  return { set(m) { root.querySelector(`[data-m="${m}"]`)?.click(); } };
}
