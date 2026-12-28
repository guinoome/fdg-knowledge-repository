// The cut-open building in 3D. It draws what layout.js returns and moves the water at the calculated speed.
// It never supplies a number: rule R9 in FEIS-CESV-0001.
import * as THREE from '../../vendor/three/three.module.js';
import { W, D } from './layout.js';
import { css } from './look.js';

const HOME = { azimuth: Math.PI / 4, elevation: 0.5, zoom: 1 };
const ARROW_EVERY = 1.5; // metres of pipe between two arrows
const v3 = ([x, y, z]) => new THREE.Vector3(x, z, y); // the layout has z up, three.js has y up
const clamp = (v, low, high) => Math.min(high, Math.max(low, v));

// Collects many simple parts into one mesh, so a phone draws them in one go.
class Parts {
  p = []; n = []; uv = []; index = []; edges = [];

  box({ x0, x1, y0, y1, z0, z1 }) {
    const low = [x0, z0, y0], high = [x1, z1, y1];
    for (const [normal, u, v] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const side of [1, -1]) {
      const [a, b] = side > 0 ? [u, v] : [v, u], base = this.p.length / 3;
      for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
        const corner = [0, 0, 0], out = [0, 0, 0];
        corner[normal] = side > 0 ? high[normal] : low[normal]; corner[a] = i ? high[a] : low[a]; corner[b] = j ? high[b] : low[b]; out[normal] = side;
        this.p.push(...corner); this.n.push(...out); this.uv.push(i, j);
      }
      this.index.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    for (const axis of [0, 1, 2]) for (const i of [0, 1]) for (const j of [0, 1]) {
      const a = [0, 0, 0], b = [0, 0, 0], [u, v] = [(axis + 1) % 3, (axis + 2) % 3];
      a[u] = b[u] = i ? high[u] : low[u]; a[v] = b[v] = j ? high[v] : low[v]; a[axis] = low[axis]; b[axis] = high[axis];
      this.edges.push(...a, ...b);
    }
    return this;
  }

  // A round pipe with real bends. The first texture direction is metres along the pipe.
  pipe(points, radius, bend, sides = 20) {
    const path = [], at = points.map(v3), dir = at.slice(1).map((q, i) => q.clone().sub(at[i])), long = dir.map(d => d.length());
    dir.forEach(d => d.normalize());
    let along = 0;
    const add = (p, t) => { if (path.length) along += p.distanceTo(path.at(-1).p); path.push({ p, t, s: along }); };
    add(at[0], dir[0]);
    for (let i = 1; i < at.length - 1; i++) {
      const a = dir[i - 1], b = dir[i];
      if (a.dot(b) > 0.999) continue;
      const r = Math.min(bend, long[i - 1] * 0.49, long[i] * 0.49), centre = at[i].clone().addScaledVector(a, -r).addScaledVector(b, r);
      for (let k = 0; k <= 10; k++) {
        const w = k / 10 * Math.PI / 2, c = Math.cos(w), s = Math.sin(w);
        add(centre.clone().addScaledVector(b, -r * c).addScaledVector(a, r * s), a.clone().multiplyScalar(c).addScaledVector(b, s));
      }
    }
    add(at.at(-1), dir.at(-1));
    const base = this.p.length / 3, normal = new THREE.Vector3(Math.abs(path[0].t.y) > 0.5 ? 1 : 0, Math.abs(path[0].t.y) > 0.5 ? 0 : 1, 0), turn = new THREE.Quaternion();
    path.forEach(({ p, t, s }, k) => {
      if (k) normal.applyQuaternion(turn.setFromUnitVectors(path[k - 1].t, t));
      const side = t.clone().cross(normal);
      for (let j = 0; j <= sides; j++) {
        const w = j / sides * Math.PI * 2, out = normal.clone().multiplyScalar(Math.cos(w)).addScaledVector(side, Math.sin(w));
        this.p.push(p.x + out.x * radius, p.y + out.y * radius, p.z + out.z * radius); this.n.push(out.x, out.y, out.z); this.uv.push(s, j / sides);
        if (k && j) { const d = base + k * (sides + 1) + j, c = d - 1, a = d - sides - 1, b = a - 1; this.index.push(b, a, d, b, d, c); }
      }
    });
    return this;
  }

  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.index);
    return g;
  }

  lines() { return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(this.edges, 3)); }
}

const matt = (color, more) => new THREE.MeshLambertMaterial({ color, ...more });
const shiny = (color, more) => new THREE.MeshStandardMaterial({ color, roughness: 0.42, metalness: 0.08, ...more });
const ink = (opacity = 0.38) => new THREE.LineBasicMaterial({ color: 0x64748b, transparent: true, opacity });

function add(group, geometry, material, { shadow = true, at, turn } = {}) {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.castShadow = shadow && !material.transparent; mesh.receiveShadow = shadow;
  if (at) mesh.position.copy(v3(at));
  if (turn) mesh.rotation.set(...turn);
  group.add(mesh);
  return mesh;
}
const outline = (group, parts, material = ink()) => { const l = new THREE.LineSegments(parts.lines(), material); group.add(l); return l; };

export function createScene(canvas, { onView = () => {}, onLost = () => {}, onSlow = () => {}, still = false } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(11, 1, 1, 900);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd9e2ec, 2.35));
  const sun = new THREE.DirectionalLight(0xffffff, 1.25);
  sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.normalBias = 0.06; sun.shadow.radius = 5; sun.shadow.intensity = 0.55;
  scene.add(sun, sun.target);

  const world = new THREE.Group(), pipeGroup = new THREE.Group();
  scene.add(world, pipeGroup);
  let l = null, look = null, moving = {}, sides = [], view = { width: 1, height: 1, inset: { left: 0, right: 0, top: 0, bottom: 0 } };
  let paused = still, dirty = true, frame = 0, last = 0, along = 0, sharp = 2, slow = 0, guard = true;
  const now = { ...HOME, centre: new THREE.Vector3(), distance: 60 }, goal = { ...now, centre: new THREE.Vector3() };

  // Arrows on the pipe, drawn once per colour and slid along as the water moves.
  const arrows = document.createElement('canvas'); arrows.width = 256; arrows.height = 256;
  const pattern = new THREE.CanvasTexture(arrows);
  pattern.wrapS = pattern.wrapT = THREE.RepeatWrapping; pattern.colorSpace = THREE.SRGBColorSpace; pattern.anisotropy = 4; pattern.repeat.set(1 / ARROW_EVERY, 1);
  const pipeMaterial = shiny(0xffffff, { map: pattern });
  function paintArrows() {
    const c = arrows.getContext('2d');
    c.fillStyle = css(look.colour); c.fillRect(0, 0, 256, 256);
    if (look.flowing) {
      // Four small arrows around the pipe, so one always faces you.
      c.strokeStyle = 'rgba(255,255,255,0.95)'; c.lineWidth = 15; c.lineJoin = 'round'; c.lineCap = 'round';
      for (const y of [32, 96, 160, 224]) { c.beginPath(); c.moveTo(106, y - 19); c.lineTo(144, y); c.lineTo(106, y + 19); c.stroke(); }
    }
    pattern.needsUpdate = true;
  }

  const empty = group => { group.traverse(o => { o.geometry?.dispose(); if (o.material && o.material !== pipeMaterial) o.material.dispose(); }); group.clear(); };

  function buildTank(b) {
    const water = add(world, new Parts().box({ ...b, x0: b.x0 + 0.05, x1: b.x1 - 0.05, y0: b.y0 + 0.05, y1: b.y1 - 0.05, z0: b.z0 + 0.04, z1: b.level }).geometry(), shiny(0x5fa9dc, { transparent: true, opacity: 0.82, roughness: 0.15 }));
    water.renderOrder = 1;
    const shell = new Parts().box(b);
    add(world, shell.geometry(), matt(0xcfe3f4, { transparent: true, opacity: 0.22, depthWrite: false }), { shadow: false }).renderOrder = 3;
    outline(world, shell, ink(0.6));
  }
  function legs(b, foot) {
    if (b.z0 - foot <= 0.12) return;
    const parts = new Parts();
    for (const x of [b.x0 + 0.05, b.x1 - 0.25]) for (const y of [b.y0 + 0.05, b.y1 - 0.25]) parts.box({ x0: x, x1: x + 0.2, y0: y, y1: y + 0.2, z0: foot, z1: b.z0 });
    add(world, parts.geometry(), matt(0x8b9bb0));
  }

  function buildBuilding() {
    const slabs = new Parts(), roof = new Parts(), glassRoof = l.system !== 'tank';
    l.floors.forEach(({ z, h }, i) => (glassRoof && i === l.floors.length - 1 ? roof : slabs).box({ x0: 0, x1: W, y0: 0, y1: D, z0: z + h - 0.2, z1: z + h }));
    if (slabs.p.length) { add(world, slabs.geometry(), matt(0xe9eef4)); outline(world, slabs, ink(0.5)); }
    if (roof.p.length) { add(world, roof.geometry(), matt(0xdfe8f1, { transparent: true, opacity: 0.28, depthWrite: false }), { shadow: false }).renderOrder = 2; outline(world, roof, ink(0.45)); }
    // Four outer walls. Whichever stand between you and the rooms fade away, so the building is always cut open.
    const T = 0.1, wall = {
      back: { out: [0, 0, -1], place: (a, b) => ({ x0: a, x1: b, y0: 0, y1: T }), wide: W }, front: { out: [0, 0, 1], place: (a, b) => ({ x0: a, x1: b, y0: D - T, y1: D }), wide: W },
      left: { out: [-1, 0, 0], place: (a, b) => ({ x0: 0, x1: T, y0: a, y1: b }), wide: D }, right: { out: [1, 0, 0], place: (a, b) => ({ x0: W - T, x1: W, y0: a, y1: b }), wide: D },
    };
    sides = Object.values(wall).map(({ out, place, wide }) => {
      const panel = new Parts(), glass = new Parts();
      for (const { z, h } of l.floors) {
        const sill = z + 0.3 * h, head = z + 0.76 * h, open = [[0.17, 0.4], [0.6, 0.83]].map(p => p.map(t => t * wide)), top = z + h - 0.2;
        panel.box({ ...place(0, wide), z0: z, z1: sill }).box({ ...place(0, wide), z0: head, z1: top });
        for (const [a, b] of [[0, open[0][0]], [open[0][1], open[1][0]], [open[1][1], wide]]) panel.box({ ...place(a, b), z0: sill, z1: head });
        for (const [a, b] of open) glass.box({ ...place(a, b), z0: sill, z1: head });
      }
      const group = new THREE.Group(), materials = [matt(0xf6f8fb, { transparent: true }), matt(0xbfdaf0, { transparent: true })];
      add(group, panel.geometry(), materials[0]); add(group, glass.geometry(), materials[1], { shadow: false });
      const lines = outline(group, glass, ink(0.5));
      world.add(group);
      return { group, out: new THREE.Vector3(...out), materials: [[materials[0], 1], [materials[1], 0.55], [lines.material, 0.5]] };
    });
    const plain = new Parts(), basins = new Parts();
    for (const b of l.furniture) (b.basin ? basins : plain).box(b);
    if (l.basin) basins.box(l.basin);
    if (plain.p.length) { add(world, plain.geometry(), matt(0xdce3ec)); outline(world, plain, ink(0.25)); }
    if (basins.p.length) { add(world, basins.geometry(), matt(0xffffff)); outline(world, basins, ink(0.5)); }
    const feeds = new Parts();
    for (const f of l.feeds) feeds.pipe(f, 0.05, 0.12, 8);
    if (feeds.p.length) add(world, feeds.geometry(), matt(0x8dbbdd));
  }

  function buildPump() {
    const [x, y, z] = l.pump, teal = shiny(0x0f766e), dark = shiny(0x0b5f58), steel = matt(0xaab7c7), flat = [0, 0, Math.PI / 2];
    const base = new Parts().box({ x0: x - 1.65, x1: x + 0.6, y0: y - 0.58, y1: y + 0.58, z0: 0, z1: 0.24 }).box({ x0: x - 1.3, x1: x - 0.55, y0: y - 0.3, y1: y + 0.3, z0: 0.24, z1: 0.62 }).box({ x0: x - 0.16, x1: x + 0.16, y0: y - 0.3, y1: y + 0.3, z0: 0.24, z1: 0.6 });
    add(world, base.geometry(), steel); outline(world, base, ink(0.4));
    add(world, new THREE.CylinderGeometry(0.62, 0.62, 0.44, 40), teal, { at: [x, y, z], turn: flat });
    add(world, new THREE.CylinderGeometry(0.68, 0.68, 0.08, 40), dark, { at: [x + 0.2, y, z], turn: flat });
    add(world, new THREE.CylinderGeometry(0.4, 0.4, 1.02, 36), teal, { at: [x - 0.98, y, z], turn: flat });
    for (let i = 0; i < 7; i++) add(world, new THREE.CylinderGeometry(0.445, 0.445, 0.035, 36), dark, { at: [x - 0.6 - i * 0.125, y, z], turn: flat });
    add(world, new Parts().box({ x0: x - 1.12, x1: x - 0.78, y0: y - 0.2, y1: y + 0.2, z0: z + 0.36, z1: z + 0.62 }).geometry(), dark);
    // The coupling turns with the pump, faster or slower with its speed. Its own speed is not to scale.
    const coupling = new THREE.Group(); coupling.position.copy(v3([x - 0.34, y, z]));
    add(coupling, new THREE.CylinderGeometry(0.2, 0.2, 0.22, 24), matt(0xe2e8f0), { turn: flat });
    add(coupling, new Parts().box({ x0: -0.1, x1: 0.1, y0: -0.26, y1: 0.26, z0: -0.07, z1: 0.07 }).geometry(), matt(0xf59e0b));
    world.add(coupling); moving.coupling = coupling;
  }

  function buildValve() {
    const [x, y, z] = l.valve, r = l.thickness / 2, slate = shiny(0x334155), flat = [0, 0, Math.PI / 2];
    add(pipeGroup, new THREE.CylinderGeometry(r + 0.07, r + 0.07, 0.34, 32), slate, { at: [x, y, z], turn: flat });
    for (const dx of [-0.2, 0.2]) add(pipeGroup, new THREE.CylinderGeometry(r + 0.15, r + 0.15, 0.07, 32), slate, { at: [x + dx, y, z], turn: flat });
    add(pipeGroup, new THREE.CylinderGeometry(0.06, 0.06, 0.34, 12), slate, { at: [x, y, z + r + 0.2] });
    const lever = new THREE.Group(); lever.position.copy(v3([x, y, z + r + 0.38]));
    add(lever, new Parts().box({ x0: -0.12, x1: 1.05, y0: -0.08, y1: 0.08, z0: -0.035, z1: 0.035 }).geometry(), slate);
    pipeGroup.add(lever); moving.lever = lever;
    lever.rotation.y = -(1 - look.valve) * Math.PI / 2;
  }

  function buildPipe() {
    empty(pipeGroup); moving.lever = null;
    const r = l.thickness / 2, runs = l.coilIndex === undefined ? [l.route] : [l.route.slice(0, l.coilIndex + 1), l.route.slice(l.coilIndex + 1)], parts = new Parts();
    for (const run of runs) parts.pipe(run, r, Math.max(l.thickness * 0.75, 0.3), 24);
    add(pipeGroup, parts.geometry(), pipeMaterial);
    if (l.valve) buildValve();
  }

  function buildOutlet() { // where the water leaves: into the roof tank, or out of the top tap
    const end = l.route.at(-1), floor = l.roofTank ? l.roofTank.level : l.basin ? l.basin.z1 : null;
    if (floor === null) return;
    const water = shiny(0x7db9e4, { transparent: true, opacity: 0.88, roughness: 0.2 }), high = Math.max(0.01, end[2] - floor);
    moving.stream = add(world, new THREE.CylinderGeometry(1, 0.9, high, 18), water, { shadow: false, at: [end[0], end[1], floor + high / 2] });
    moving.stream.renderOrder = 2;
    if (!l.roofTank) return;
    moving.rings = [0, 1, 2].map(i => {
      const ring = add(world, new THREE.RingGeometry(0.9, 1, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false }), { shadow: false, at: [end[0], end[1], floor + 0.012], turn: [-Math.PI / 2, 0, 0] });
      ring.renderOrder = 2; ring.userData = { phase: i / 3, room: Math.min(l.roofTank.x1 - end[0], l.roofTank.y1 - end[1]) - 0.12 };
      return ring;
    });
  }

  function buildChiller() {
    const c = l.source, body = new Parts().box(c), fins = new Parts();
    add(world, body.geometry(), matt(0xe2e8f0)); outline(world, body, ink(0.6));
    for (let i = 0; i < 9; i++) fins.box({ x0: c.x0 + 0.2, x1: c.x1 - 0.2, y0: c.y1, y1: c.y1 + 0.02, z0: 0.95 + i * 0.1, z1: 0.99 + i * 0.1 });
    add(world, fins.geometry(), matt(0x94a3b8));
    moving.fans = [0.27, 0.73].map(t => {
      const at = [c.x0 + (c.x1 - c.x0) * t, (c.y0 + c.y1) / 2, c.z1], fan = new THREE.Group();
      add(world, new THREE.CylinderGeometry(0.72, 0.72, 0.16, 36, 1, true), matt(0x64748b, { side: THREE.DoubleSide }), { at: [at[0], at[1], at[2] + 0.08] });
      add(world, new THREE.CircleGeometry(0.72, 36), matt(0x475569), { at: [at[0], at[1], at[2] + 0.012], turn: [-Math.PI / 2, 0, 0] });
      for (let i = 0; i < 4; i++) { const blade = new THREE.Group(); add(blade, new Parts().box({ x0: 0.1, x1: 0.66, y0: -0.11, y1: 0.11, z0: -0.012, z1: 0.012 }).geometry(), matt(0xcbd5e1)); blade.rotation.y = i * Math.PI / 2; fan.add(blade); }
      fan.position.copy(v3([at[0], at[1], at[2] + 0.1])); world.add(fan);
      return fan;
    });
    const coil = new Parts().box(l.coil), grille = new Parts();
    add(world, coil.geometry(), matt(0xffffff)); outline(world, coil, ink(0.7));
    for (let i = 0; i < 6; i++) grille.box({ x0: l.coil.x0 + 0.2, x1: l.coil.x1 - 0.2, y0: l.coil.y0 - 0.02, y1: l.coil.y0, z0: l.coil.z0 + 0.12 + i * 0.1, z1: l.coil.z0 + 0.16 + i * 0.1 });
    add(world, grille.geometry(), matt(0x94a3b8));
  }

  function buildGround() {
    const g = l.ground, shape = new THREE.Shape(), r = 1.1, below = l.size.min[2] < -0.1;
    shape.moveTo(g.x0 + r, g.y0); shape.lineTo(g.x1 - r, g.y0); shape.quadraticCurveTo(g.x1, g.y0, g.x1, g.y0 + r); shape.lineTo(g.x1, g.y1 - r); shape.quadraticCurveTo(g.x1, g.y1, g.x1 - r, g.y1);
    shape.lineTo(g.x0 + r, g.y1); shape.quadraticCurveTo(g.x0, g.y1, g.x0, g.y1 - r); shape.lineTo(g.x0, g.y0 + r); shape.quadraticCurveTo(g.x0, g.y0, g.x0 + r, g.y0);
    const plate = new THREE.ExtrudeGeometry(shape, { depth: 0.18, bevelEnabled: false, curveSegments: 8 });
    plate.rotateX(Math.PI / 2);
    const ground = add(world, plate, matt(0xdde5ee, below ? { transparent: true, opacity: 0.5, depthWrite: false } : {}));
    ground.position.y = -0.005; ground.castShadow = false; ground.receiveShadow = true;
    const [x, y] = l.dimension.at, mark = new Parts(), t = 0.022;
    mark.box({ x0: x - t, x1: x + t, y0: y - t, y1: y + t, z0: l.dimension.from, z1: Math.max(l.dimension.to, l.dimension.from + 0.01) });
    for (const z of [l.dimension.from, l.dimension.to]) mark.box({ x0: x - 0.3, x1: x + 0.3, y0: y - t, y1: y + t, z0: z - t, z1: z + t }).box({ x0: x - t, x1: x + t, y0: y - 0.3, y1: y + 0.3, z0: z - t, z1: z + t });
    add(world, mark.geometry(), new THREE.MeshBasicMaterial({ color: 0x475569 }), { shadow: false });
    // A person, 1.7 m tall, to show the size of the building.
    const grey = matt(0x7c8ba1), at = [3.4, D + 0.95, 0];
    add(world, new THREE.CapsuleGeometry(0.2, 0.95, 6, 14), grey, { at: [at[0], at[1], 0.72] }); add(world, new THREE.SphereGeometry(0.15, 18, 14), grey, { at: [at[0], at[1], 1.55] });
  }

  function build() {
    empty(world); moving = {}; sides = [];
    buildGround(); if (l.floors.length) buildBuilding(); else if (l.basin) add(world, new Parts().box(l.basin).geometry(), matt(0xffffff));
    if (l.source.chiller) buildChiller(); else { buildTank(l.source); legs(l.source, 0); }
    if (l.roofTank) { buildTank(l.roofTank); legs(l.roofTank, l.roof); }
    buildPump(); buildOutlet();
    const { min, max } = l.size, centre = v3([(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2]), reach = Math.hypot(max[0] - min[0], max[1] - min[1], max[2] - min[2]) / 2 + 1;
    sun.target.position.copy(centre); sun.position.copy(centre).add(new THREE.Vector3(0.34, 1, 0.62).normalize().multiplyScalar(reach + 20));
    Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 2 * reach + 40 }); sun.shadow.camera.updateProjectionMatrix();
  }

  const direction = (azimuth, elevation) => new THREE.Vector3(Math.sin(azimuth) * Math.cos(elevation), Math.sin(elevation), Math.cos(azimuth) * Math.cos(elevation));

  // Camera distance and centre that show the whole drawing from the home angle, clear of the labels at the sides.
  function fit() {
    if (!l) return;
    const { min, max } = l.size, g = l.ground, toCamera = direction(HOME.azimuth, HOME.elevation), right = new THREE.Vector3(Math.cos(HOME.azimuth), 0, -Math.sin(HOME.azimuth)), up = toCamera.clone().cross(right);
    const points = [[g.x0, g.y1, 0], [g.x1, g.y0, 0], [g.x1, g.y1, 0], [0, 0, l.roof], [0, D, l.roof], [W, 0, l.roof], [0, 0, min[2]], ...l.route, ...[l.source, l.roofTank].filter(Boolean).flatMap(b => [[b.x0, b.y0, b.z1], [b.x1, b.y0, b.z1], [b.x1, b.y1, b.z0]])].map(v3);
    const span = axis => { const s = points.map(p => p.dot(axis)); return [Math.min(...s), Math.max(...s)]; }, [x0, x1] = span(right), [y0, y1] = span(up), { inset } = view;
    const tall = Math.tan(camera.fov * Math.PI / 360) * 2, free = [Math.max(60, view.width - inset.left - inset.right) / view.height, Math.max(60, view.height - inset.top - inset.bottom) / view.height];
    goal.distance = Math.max((x1 - x0) / free[0], (y1 - y0) / free[1]) / tall * 1.03 + 6;
    const depth = v3([(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, 0]).dot(toCamera);
    goal.centre.set(0, 0, 0).addScaledVector(right, (x0 + x1) / 2).addScaledVector(up, (y0 + y1) / 2).addScaledVector(toCamera, depth);
  }

  function aim() {
    const d = direction(now.azimuth, now.elevation);
    camera.position.copy(now.centre).addScaledVector(d, now.distance / now.zoom); camera.lookAt(now.centre);
    camera.near = Math.max(1, now.distance / now.zoom - 80); camera.far = now.distance / now.zoom + 120;
    const { width, height, inset } = view;
    camera.setViewOffset(width, height, (inset.right - inset.left) / 2, (inset.bottom - inset.top) / 2, width, height);
    camera.updateMatrixWorld();
    for (const s of sides) {
      const seen = clamp(0.5 - s.out.dot(d) * 5, 0, 1);
      s.group.visible = seen > 0.02;
      for (const [m, full] of s.materials) { m.opacity = full * seen; m.depthWrite = m.opacity > 0.9; }
    }
  }

  function moveWater(dt) {
    along += look.speed * dt;
    pattern.offset.x = -(along / ARROW_EVERY) % 1;
    if (moving.coupling) moving.coupling.rotation.x += look.pump * dt * 9;
    moving.fans?.forEach(f => { f.rotation.y += dt * 7; });
    moving.rings?.forEach(r => { r.userData.phase = (r.userData.phase + dt * 0.55) % 1; });
    if (moving.stream) moving.stream.userData.t = (moving.stream.userData.t ?? 0) + dt;
  }
  function placeWater() {
    if (moving.stream) {
      const width = l.thickness / 2 * (l.basin ? 0.5 * look.tap : 0.62) * (1 + 0.05 * Math.sin((moving.stream.userData.t ?? 0) * 17));
      moving.stream.visible = look.flowing; moving.stream.scale.set(width, 1, width);
    }
    moving.rings?.forEach(r => { const { phase, room } = r.userData, size = 0.2 + phase * (room - 0.2); r.visible = look.flowing; r.scale.set(size, size, 1); r.material.opacity = 0.85 * (1 - phase); });
  }

  function tick(time) {
    frame = 0;
    // Real time, also when a frame takes long, or the water would look slower than it is. Zero for the first frame after a rest.
    const dt = last ? clamp((time - last) / 1000, 0, 1) : 0; last = time;
    // A slow phone first gets a coarser picture, then a still one. Counted in seconds, so the slowest phone does not wait the longest.
    if (dt > 0.09) slow += dt; else slow = Math.max(0, slow - 0.05);
    if (slow > 1.5) { slow = 0; if (sharp > 1) { sharp = 1; api.resize(view); } else if (guard) onSlow(); }
    const water = !paused && look?.flowing, ease = still ? 1 : 1 - Math.exp(-dt * 9);
    let turning = false;
    for (const k of ['azimuth', 'elevation', 'zoom', 'distance']) { const gap = goal[k] - now[k]; if (Math.abs(gap) > 1e-4) { now[k] += Math.abs(gap) < 2e-3 ? gap : gap * ease; turning = true; } }
    if (now.centre.distanceTo(goal.centre) > 1e-3) { now.centre.lerp(goal.centre, ease); turning = true; }
    if (moving.lever) { const to = -(1 - look.valve) * Math.PI / 2, gap = to - moving.lever.rotation.y; if (Math.abs(gap) > 1e-3) { moving.lever.rotation.y += gap * ease; turning = true; } }
    if (water) moveWater(dt);
    if (l && (turning || water || dirty)) { if (turning || dirty) { aim(); onView(); } placeWater(); renderer.render(scene, camera); dirty = false; }
    if (turning || water) wake(); else last = 0;
  }
  const wake = () => { if (document.hidden || !api.onScreen) last = 0; else if (!frame) frame = requestAnimationFrame(tick); };
  const redraw = () => { dirty = true; wake(); };

  // One finger or the mouse turns the building; up and down still scrolls the page on a phone. Two fingers zoom.
  const fingers = new Map();
  let spread = 0;
  canvas.addEventListener('pointerdown', e => { fingers.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture(e.pointerId); spread = 0; });
  canvas.addEventListener('pointermove', e => {
    const from = fingers.get(e.pointerId); if (!from) return;
    const dx = e.clientX - from[0], dy = e.clientY - from[1];
    fingers.set(e.pointerId, [e.clientX, e.clientY]);
    if (fingers.size === 2) {
      const [a, b] = [...fingers.values()], wide = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (spread) goal.zoom = clamp(goal.zoom * wide / spread, 0.7, 5);
      spread = wide;
    } else api.turn(-dx * 0.0075, e.pointerType === 'mouse' ? dy * 0.006 : 0);
    redraw();
  });
  const lift = e => { fingers.delete(e.pointerId); spread = 0; };
  canvas.addEventListener('pointerup', lift); canvas.addEventListener('pointercancel', lift);
  canvas.addEventListener('touchmove', e => { if (e.touches.length > 1 && e.cancelable) e.preventDefault(); }, { passive: false });
  canvas.addEventListener('wheel', e => { if (!e.ctrlKey) return; e.preventDefault(); api.zoom(Math.exp(-e.deltaY * 0.01)); }, { passive: false });
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(frame); onLost(); });
  const visibility = () => { last = 0; wake(); };
  document.addEventListener('visibilitychange', visibility);

  const api = {
    onScreen: true,
    show(nextLayout, nextLook) {
      const { thickness: a, ...shape } = l ?? {}, { thickness: b, ...next } = nextLayout, sameShape = l && JSON.stringify(shape) === JSON.stringify(next), first = !l;
      const repaint = !look || String(look.colour) !== String(nextLook.colour) || look.flowing !== nextLook.flowing;
      l = nextLayout; look = nextLook;
      if (!sameShape) { build(); fit(); }
      if (!sameShape || a !== b) buildPipe();
      if (repaint) paintArrows();
      if (first) { Object.assign(now, { distance: goal.distance }); now.centre.copy(goal.centre); }
      renderer.shadowMap.needsUpdate = true;
      redraw();
    },
    resize(next) {
      view = next;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, sharp)); renderer.setSize(view.width, view.height, false);
      camera.aspect = view.width / view.height; fit(); now.distance = goal.distance; now.centre.copy(goal.centre); redraw();
    },
    project(point) { const p = v3(point).project(camera); return [(p.x + 1) / 2 * view.width, (1 - p.y) / 2 * view.height]; },
    turn(azimuth, elevation = 0) { goal.azimuth += azimuth; goal.elevation = clamp(goal.elevation + elevation, 0.05, 1.35); redraw(); },
    zoom(by) { goal.zoom = clamp(goal.zoom * by, 0.7, 5); redraw(); },
    home() { const turns = Math.round((goal.azimuth - HOME.azimuth) / (2 * Math.PI)); Object.assign(goal, HOME, { azimuth: HOME.azimuth + turns * 2 * Math.PI }); redraw(); },
    pause(value, asked = false) { paused = value; if (asked && !value) guard = false; redraw(); }, // whoever presses play gets movement, also on a slow phone
    seen(value) { api.onScreen = value; if (value) redraw(); },
    get turned() { return Math.abs(goal.zoom - HOME.zoom) > 0.01 || Math.abs(goal.elevation - HOME.elevation) > 0.01 || Math.abs(Math.sin((goal.azimuth - HOME.azimuth) / 2)) > 0.01; },
    get travelled() { return along; }, // metres the water has moved, for the tests
    dispose() { cancelAnimationFrame(frame); document.removeEventListener('visibilitychange', visibility); empty(world); empty(pipeGroup); pattern.dispose(); pipeMaterial.dispose(); renderer.dispose(); },
  };
  return api;
}
