// 3D view of the box. x and y are the drawing's millimetres; z is the distance from the back wall of the box.
let W = 325.6, H = 225.6, DEEP = 135; const PLATE = 6, RAIL = PLATE + 7.5, CTRL = 24, MET = PLATE + 10;
const V = (x, y, z) => new THREE.Vector3(x - W / 2, H / 2 - y, z);
const Q = new URLSearchParams(location.hash.slice(1));
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.NeutralToneMapping; document.body.prepend(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color('#dfe4e8'); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new THREE.RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
const cam = new THREE.PerspectiveCamera(32, 1, 5, 5000), ctl = new THREE.OrbitControls(cam, renderer.domElement); ctl.enableDamping = true;
const sun = new THREE.DirectionalLight('#fff', 1.9); sun.position.set(-180, 260, 480); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -300, right: 300, top: 300, bottom: -300, near: 50, far: 1100 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.4; scene.add(sun);
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0, ...o });
const glass = (c, op) => mat(c, { transparent: true, opacity: op, roughness: 0.15, depthWrite: false, side: THREE.DoubleSide });
const STEEL = mat('#c3cbd0', { metalness: 0.6, roughness: 0.4 }), BRASS = mat('#c9a24a', { metalness: 0.7, roughness: 0.35 }), DARK = mat('#23282b'), TABS = mat('#b9774f', { metalness: 0.6, roughness: 0.4 });
let root, layers;
function add(g, geo, m, x, y, z, name) { const o = new THREE.Mesh(geo, m); o.position.copy(V(x, y, z)); o.castShadow = !m.transparent; o.receiveShadow = !m.transparent; if (name) o.userData.name = name; g.add(o); return o; }
// a block from its top left corner on the drawing, between two depths
function block(g, x, y, w, h, z0, z1, m, name, r = 0.8) { return add(g, r ? new THREE.RoundedBoxGeometry(w, h, z1 - z0, 2, Math.min(r, w / 3, h / 3, (z1 - z0) / 3)) : new THREE.BoxGeometry(w, h, z1 - z0), m, x + w / 2, y + h / 2, (z0 + z1) / 2, name); }
function rod(g, x, y, z0, z1, r, m, name) { const o = add(g, new THREE.CylinderGeometry(r, r, z1 - z0, 28), m, x, y, (z0 + z1) / 2, name); o.rotation.x = Math.PI / 2; return o; }
function upright(g, x, y0, y1, z, r, m, name) { return add(g, new THREE.CylinderGeometry(r, r, y1 - y0, 32), m, x, (y0 + y1) / 2, z, name); }
function head(g, x, y, z) { rod(g, x, y, z, z + 2.4, 3.6, STEEL); const m = mat('#59646b'); block(g, x - 2, y - 0.4, 4, 0.8, z + 2.3, z + 2.5, m, null, 0); block(g, x - 0.4, y - 2, 0.8, 4, z + 2.3, z + 2.5, m, null, 0); }
function text(g, lines, x, y, w, h, z, turn) { const k = 8, a = turn ? h : w, b = turn ? w : h, c = document.createElement('canvas'); c.width = a * k; c.height = b * k; const d = c.getContext('2d'); d.textAlign = 'center'; d.textBaseline = 'middle'; d.fillStyle = '#1d2429';
  lines.forEach((s, i) => { let f = i ? 3 : 4; d.font = `bold ${f * k}px Helvetica,Arial`; const l = d.measureText(s).width; if (l > c.width * 0.94) d.font = `bold ${f * k * c.width * 0.94 / l}px Helvetica,Arial`; d.fillText(s, c.width / 2, c.height / 2 + (i - (lines.length - 1) / 2) * 5.4 * k); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const o = add(g, new THREE.PlaneGeometry(a, b), new THREE.MeshBasicMaterial({ map: t, transparent: true }), x + w / 2, y + h / 2, z + 0.15); o.castShadow = false; if (turn) o.rotation.z = Math.PI / 2; }
const bytes = (s, T) => new T(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer), boards = {};
function pcb(key, g, x, y, z, name) { // KiCad's model lies flat, so stand it up
  boards[key] ??= D[key].map(m => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(bytes(m.p, Int16Array), v => v / 100), 3)); q.setIndex(new THREE.BufferAttribute(bytes(m.i, Uint32Array), 1)); return [q, new THREE.MeshStandardMaterial({ color: new THREE.Color(m.c[0], m.c[1], m.c[2]), roughness: 0.5, metalness: 0.1, flatShading: true, side: THREE.DoubleSide, transparent: m.c[3] < 0.99, opacity: m.c[3] })]; });
  const b = new THREE.Group(); boards[key].forEach(([q, m]) => { const o = new THREE.Mesh(q, m); o.castShadow = o.receiveShadow = true; o.userData.name = name; b.add(o); }); b.rotation.x = Math.PI / 2; b.position.copy(V(x, y, z)); g.add(b); }

const DEPTH = { Fuse: 58, Fuses: 58, 'Override switch': 58, 'Ground terminal': 42, 'Neutral terminal': 42, 'End bracket': 35, Relay: 70, 'Feedback contact': 0 };
const NOTE = { Fuse: 'Fuse for the thin wires', Fuses: 'Two fuses for the thin wires', 'Override switch': 'Override switch: turns the contactor on by hand', 'Ground terminal': 'Ground terminal', 'Neutral terminal': 'Neutral terminal: joined, never switched', 'End bracket': 'End bracket: stops the rail parts sliding', Relay: 'Interface relay: the board switches this, and it switches the contactor coil', 'Feedback contact': 'Feedback contact: tells the board whether the contactor is really open' };
const NUM = (c, q, w, n) => n ?? ({ '#d32f2f': '6', '#8d3b00': '8', '#388e3c': '3', '#37474f': '9', '#00897b': '12' }[c] || (q[0][0] < 100 ? '11' : '10'));

function build(ver) {
  const d = D.versions[ver]; [W, H, DEEP] = [d.w, d.h, d.deep]; if (root) scene.remove(root); root = new THREE.Group(); scene.add(root); layers = {};
  for (const k of ['box', 'door', 'cover', 'wall', 'parts', 'heavy', 'thin', 'low']) { layers[k] = new THREE.Group(); root.add(layers[k]); }
  const { box, door, cover, wall, parts } = layers, BOX = 'Box: ' + d.name;
  // box: inside size from the data, 12 mm more all round outside
  const shell = mat('#d5dade', { roughness: 0.8 }), sides = shell.clone(); box.userData.sides = sides;
  block(box, -5, -5, W + 10, H + 10, -6, 0, shell, BOX, 2);
  for (const [x, y, w, h] of [[-5, -5, W + 10, 5], [-5, H, W + 10, 5], [-5, 0, 5, H], [W, 0, 5, H]]) block(box, x, y, w, h, 0, DEEP, sides, BOX, 0);
  for (const [x, y, w, h] of [[-12, -12, W + 24, 7], [-12, H + 5, W + 24, 7], [-12, -5, 7, H + 10], [W + 5, -5, 7, H + 10]]) block(box, x, y, w, h, DEEP - 14, DEEP, sides, BOX, 0);
  block(parts, (W - d.plate[0]) / 2, (H - d.plate[1]) / 2, d.plate[0], d.plate[1], PLATE - 1.5, PLATE, mat('#aeb8be', { metalness: 0.5, roughness: 0.5 }), 'Steel back plate: everything screws to this', 0);
  // cable, glands, trunk socket
  for (const [gi, [gx, big]] of d.glands.entries()) for (const s of [0, 1]) { const y = s ? H : 0, k = s ? 1 : -1, up = (a, b, r, m, n, x = gx, z = 55) => upright(box, x, Math.min(y + k * a, y + k * b), Math.max(y + k * a, y + k * b), z, r, m, n);
    up(5, 12, 16, DARK, 'Cable gland'); up(12, 26, 13, DARK, 'Cable gland'); up(-5, 0, 14, DARK, 'Gland nut'); up(20, 95, big ? 10 : 7, mat('#f1efe8'), `Original cable${d.glands.length > 1 ? ' ' + (gi + 1) : ''}, ${s ? 'to the load' : 'from the breaker'}`);
    if (s && !gi) { up(5, 14, 9, STEEL, 'Trunk cable socket (M12)', d.m12, 75); up(14, 34, 7, DARK, 'Trunk cable plug', d.m12, 75); up(30, 95, 3.4, DARK, 'Trunk cable: 24 V and data', d.m12, 75); } }
  // rails
  for (const [x, w, y] of d.rails) { block(parts, x, y - 12.5, w, 25, PLATE, PLATE + 1, STEEL, 'DIN rail', 0); for (const s of [-1, 1]) { block(parts, x, y + s * 13 - 0.5, w, 1, PLATE, RAIL, STEEL, 'DIN rail', 0); block(parts, x, y + s * 15 - 2.5, w, 5, RAIL - 1, RAIL, STEEL, 'DIN rail', 0); } }
  for (const [x, y, w, h, f, s] of d.parts) { const n = s[0].replace(/ \d$/, '').replace(/^(Neutral|Ground)$/, '$1 terminal');
    if (n === 'Contactor') continue;
    const z = RAIL + DEPTH[n];
    if (n === 'Feedback contact') { block(parts, x, y, w, h, PLATE + 14, PLATE + 66, mat(f), NOTE[n]); text(parts, s, x, y, w, h, PLATE + 66, true); continue; }
    if (n === 'End bracket') { block(parts, x, y, w, h, RAIL - 5, z, mat('#b9bfc3'), NOTE[n]); continue; }
    if (n === 'Relay' || /terminal/.test(n)) { block(parts, x, y, w, h, RAIL - 5, z * 0.72, mat(f), NOTE[n]); block(parts, x, y + h * 0.2, w, h * 0.6, z * 0.72, z, mat(f), NOTE[n]); text(parts, s, x, y + h * 0.2, w, h * 0.6, z, true); continue; }
    block(parts, x, y, w, h, RAIL - 5, z - 14, mat(f), NOTE[n]); block(parts, x, y + h * 0.25, w, h * 0.5, z - 14, z, mat(f), NOTE[n]); text(parts, n === 'Fuse' || n === 'Fuses' ? s : [s[0]], x, y + h * 0.25, w, h * 0.5, z, n[0] === 'O');
    if (n[0] === 'O') block(parts, x + 2.5, y + 13, w - 5, 9, z - 14, z - 6, DARK, NOTE[n]); }
  // contactor: metal base, body, lugs and push-on tabs
  d.cont.forEach(([x0, y0, w0, h0, big, s0, poles, coil], ci) => { const C = { x: x0, y: y0, w: w0, h: h0, s: s0 }, nm = `${s0[0]}: ${s0[1]}`, cy = C.y + C.h / 2, top = PLATE + (big ? 83.7 : 73.9), body = mat('#e9e2cc'); block(parts, C.x, C.y, C.w, C.h, PLATE, PLATE + 2, STEEL, nm, 0); block(parts, C.x + 1, C.y + 5, C.w - 2, C.h - 10, PLATE + 2, 43, body, nm); block(parts, C.x + 1, cy - 30, C.w - 2, 60, 43, top, mat('#2c3236'), nm); block(parts, C.x + 8, cy - 15, C.w - 16, 30, top, top + 0.6, mat('#f3f0e6'), nm, 0); text(parts, C.s, C.x + 8, cy - 15, C.w - 16, 30, top + 0.7);
    const lug = 'Lug for the thick wire', tab = 'Push-on tabs for thin wires'; for (const x of poles) for (const s of [-1, 1]) { const y = cy + s * (big ? 44 : 42); block(parts, x - 5.8, y - 5, 11.6, 10, 43, 57, BRASS, lug, 1); rod(parts, x, y, 57, 58, 3.2, STEEL, lug); for (const u of [-5, 2]) block(parts, x + u + 1.1, s < 0 ? y - 12 : y + 4, 0.8, 8, 54, 60.3, TABS, tab, 0); }
    for (const x of coil) block(parts, x - 0.4, C.y - 5, 0.8, 8, 38, 44.3, TABS, 'Coil tab', 0);
    for (const x of [C.x + 5, C.x + C.w - 5]) for (const y of [C.y + 2.6, C.y + C.h - 2.6]) rod(parts, x, y, PLATE + 2, PLATE + 4, 2.4, STEEL, 'Contactor screw');
    const cv = d.covers[ci], xs = cv.map(p => p[0]), lo = Math.min(...xs) - 5, hi = Math.max(...xs) + 5; block(cover, lo, 40, hi - lo, d.rings[0][1] + 16 - 40, 101, 103, glass('#9fd0ea', 0.22), 'Clear cover over the live terminals (still to design)', 0); for (const [x, y] of cv) { rod(cover, x, y, PLATE, 101, 2, mat('#eceae2'), 'Cover standoff'); head(cover, x, y, 103); } });
  // partition
  { const m = glass('#5b6870', 0.45), n = 'Partition between mains and low voltage'; for (const [x, y, w, h] of [[d.px, 3.5, 2, H - 7]]) block(wall, x, y, w, h, PLATE, 118, m, n, 0); }
  // sensors
  d.sens.forEach(([x, y, w, h], i) => { const n = 'Voltage sensor' + (d.sens.length > 1 ? ' ' + (i + 1) : ''); block(parts, x, y, w, h, PLATE, PLATE + 37, mat('#aab0dd'), n + ': Magnelab SPT-0375-300, 490 g', 1.5); text(parts, [n, 'SPT-0375-300'], x, y, w, h, PLATE + 37); });
  d.rings.forEach(([x, y], i) => { const c = d.cont.findIndex(c => x > c[0] && x < c[0] + c[2]), l2 = d.rings.some(([u], k) => k < i && u > d.cont[c][0] && u < d.cont[c][0] + d.cont[c][2]), n = `Current sensor${d.cont.length > 1 ? ', circuit ' + (c + 1) : ''}, around ${l2 ? 'L2, facing the other way' : 'L1'} (Continental CTML-0350)`, z = 50, a = 4.6, y0 = y - 11.6; // clips around the wire, leads toward the back
    block(parts, x - 15.25, y0, 30.5, 23.2, z - 26, z - a, DARK, n, 1.5); block(parts, x - 15.25, y0, 30.5, 23.2, z + a, z + 16, DARK, n, 1.5); for (const u of [-15.25, a]) block(parts, x + u, y0, 15.25 - a, 23.2, z - a, z + a, DARK, n, 0); block(parts, x - 18.5, y - 5, 3.5, 10, z - 8, z + 10, DARK, n, 1); });
  // boards
  pcb('control', parts, ...d.ctrl, CTRL, 'Control board'); d.met.forEach(([x, y], i) => pcb('metering', parts, x, y, MET, d.met.length > 1 ? `Metering board ${i + 1}, dial at ${i + 1}` : 'Metering board'));
  for (const x of [d.ctrl[0] + 8, d.ctrl[0] + 70]) block(parts, x, 56, 10, 35, RAIL - 2, CTRL, DARK, 'DIN rail clip');
  for (const [mx, my] of d.met) for (const u of [3, 29]) for (const v of [3, 49]) { rod(parts, mx + u, my + v, PLATE, MET, 2.6, BRASS, 'Standoff'); head(parts, mx + u, my + v, MET + 1.6); }
  for (const [x, y] of d.screws) { if (x > d.px || d.sens.some(([a, b, w, h]) => x > a && x < a + w && y > b && y < b + h)) continue; head(parts, x, y, d.rails.some(([a, w, c]) => x >= a && x <= a + w && Math.abs(y - c) < 2) ? PLATE + 1 : PLATE); }
  // door, hinged on the left
  { const hinge = new THREE.Group(); hinge.position.copy(V(-12, H / 2, DEEP)); door.add(hinge); const g = new THREE.Group(); g.position.copy(V(-12, H / 2, DEEP)).negate(); hinge.add(g); door.userData.hinge = hinge; const n = 'Clear door', fr = mat('#c3cace', { roughness: 0.8 });
    block(g, 0, 0, W, H, DEEP + 3, DEEP + 7, glass('#cfe4ee', 0.16), n, 0); for (const [x, y, w, h] of [[-12, -12, W + 24, 12], [-12, H, W + 24, 12], [-12, 0, 12, H], [W, 0, 12, H]]) block(g, x, y, w, h, DEEP + 0.3, DEEP + 9, fr, n, 0);
    const dn = '20 x 4 display on the door (position not decided)'; const lx = d.ctrl[0] - 3; block(g, lx, 25, 98, 60, DEEP - 1, DEEP + 2.5, mat('#1f5b3a'), dn, 0); block(g, lx + 0.5, 35, 97, 40, DEEP + 2.5, DEEP + 7.6, DARK, dn, 0); block(g, lx + 10, 41, 77, 27, DEEP + 7.6, DEEP + 7.9, mat('#2456c7', { emissive: '#173f9c', emissiveIntensity: 0.6 }), dn, 0); block(g, lx + 9, 28, 42, 20, DEEP - 12, DEEP - 1, DARK, dn, 0);
    const bn = 'Door button (position not decided)'; for (const c of d.cont.keys()) { const bx = lx + 49 + (c - (d.cont.length - 1) / 2) * 34; rod(g, bx, 112, DEEP - 22, DEEP + 7, 8, DARK, bn); rod(g, bx, 112, DEEP + 7, DEEP + 12, 11, mat('#2e7d32'), bn); } }
  // wires
  const list = Object.fromEntries(d.list), seen = {};
  for (const [c, q, w, n0, zz] of d.wires) { if (q.length < 2 || Math.hypot(q[0][0] - q[q.length - 1][0], q[0][1] - q[q.length - 1][1]) < 6) continue;
    const n = NUM(c, q, w, n0), i = seen[c + w] = (seen[c + w] ?? -1) + 1, heavy = (n === '1' || n === '2' || n === '3') && w > 4, lowv = +n >= 9;
    const base = { '#d32f2f': 12, '#7b1fa2': 16, '#757575': 16, '#8d3b00': 20, '#388e3c': 10 }[c], route = zz ?? (lowv ? { 9: 46, 10: 50, 11: 10, 12: 62, 13: 54, 14: 64 }[n] + (n < 13 ? 3 * (i % 2) : 0) : n === '6' && n0 ? 28 : n === '7' ? 24 : base);
    const inside = (x, y, a, b, w, h, m = 0) => x >= a - m && x <= a + w + m && y >= b - m && y <= b + h + m, on = (o, x, y) => o[4] != null && o[1] !== q && o[1].slice(1).some((v, k) => { const u = o[1][k]; return Math.hypot(x - u[0], y - u[1]) + Math.hypot(x - v[0], y - v[1]) - Math.hypot(v[0] - u[0], v[1] - u[1]) < 0.01; });
    const zAt = ([x, y]) => { if (y === 0 || y > H - 0.7) return x === d.m12 ? 75 : 55; const K = d.cont.find(k => x > k[0] && x < k[0] + k[2] && y > k[1] - 12 && y < k[1] + k[3]); if (heavy) return K ? 50 : 36; if (K && y < K[1] + 3.2) return n === '4' ? 57 : 41; if (n === '3') return y > 185 ? PLATE + 1 : 32; if (n === '12' && d.rings.some(([u, v]) => Math.abs(x - u - 15.3) < 0.1 && Math.abs(y - v) < 4)) return 34;
      if (d.met.some(([a, b]) => inside(x, y, a, b, 32, 52, 1))) return n === '13' ? MET + 3.4 : MET + 13; if (inside(x, y, ...d.ctrl, 90, 122.5)) return n === '13' ? CTRL + 5 : CTRL + 14; if (d.sens.some(k => inside(x, y, ...k, 0.6))) return PLATE + 16;
      for (const p of d.parts) if (inside(x, y, p[0], p[1], p[2], p[3])) return p[5][0].startsWith('Relay') ? 46 : p[5][0] === 'Feedback contact' ? 48 : 38; const other = zz == null ? null : d.wires.find(o => o[0] === c && on(o, x, y)); return other ? other[4] : lowv || zz != null ? route : base; };
    const P = [], a = q[0], b = q[q.length - 1], z0 = zAt(a), z1 = zAt(b), ramp = (p, r, z) => { const L = Math.hypot(r[0] - p[0], r[1] - p[1]), e = Math.min(13, L * 0.7), at = t => [p[0] + (r[0] - p[0]) * t / L, p[1] + (r[1] - p[1]) * t / L]; return [V(...p, z), V(...at(e * 0.3), z), V(...at(e), route)]; };
    if (heavy) q.forEach((p, k) => P.push(V(...p, k < 2 ? z0 : z1))); else { P.push(...(z0 === route ? [V(...a, z0)] : ramp(a, q[1], z0))); q.slice(1, -1).forEach(p => P.push(V(...p, route))); P.push(...(z1 === route ? [V(...b, z1)] : ramp(b, q[q.length - 2], z1).reverse())); }
    const path = new THREE.CurvePath(); let from = P[0]; P.slice(1, -1).forEach((p, k) => { const u = P[k], v = P[k + 2], r = Math.min(heavy ? 14 : 4, p.distanceTo(u) * 0.45, p.distanceTo(v) * 0.45), s = p.clone().lerp(u, r / p.distanceTo(u)), e = p.clone().lerp(v, r / p.distanceTo(v)); path.add(new THREE.LineCurve3(from, s)); path.add(new THREE.QuadraticBezierCurve3(s, p, e)); from = e; }); path.add(new THREE.LineCurve3(from, P[P.length - 1]));
    const rad = heavy ? (n === '3' ? 1.6 : w > 6 ? 3.3 : 1.7) : n === '14' ? 3 : n === '13' ? 1.6 : 1.25, bare = heavy && n === '3';
    const o = new THREE.Mesh(new THREE.TubeGeometry(path, Math.ceil(path.getLength() / 1.4), rad, 12), bare ? mat('#c77b46', { metalness: 0.7, roughness: 0.35 }) : mat(c, { roughness: 0.45 })); o.castShadow = o.receiveShadow = true; o.userData = { name: `${n}. ${list[n]}`, n }; layers[heavy ? 'heavy' : lowv ? 'low' : 'thin'].add(o); }
  pick = null; apply(); wires(d.list);
}
const $ = i => document.getElementById(i); let pick = null, version = Q.get('v') || 'neutral', want = 0, now = 0;
const T = { door: ['Door', false], cover: ['Clear cover on the contactor', true], wall: ['Partition', true], heavy: ['Thick wires', true], thin: ['Thin mains wires', true], low: ['Low-voltage wires', true], solid: ['Solid box walls', true] };
(Q.get('off') || '').split(',').forEach(k => T[k] && (T[k][1] = false)); (Q.get('on') || '').split(',').forEach(k => T[k] && (T[k][1] = true));
function apply() { for (const k in T) if (layers[k] && k !== 'door') layers[k].visible = T[k][1]; want = T.door[1] ? 0 : 1; const s = layers.box.userData.sides; s.transparent = !T.solid[1]; s.opacity = T.solid[1] ? 1 : 0.18; s.depthWrite = T.solid[1]; s.needsUpdate = true;
  layers.box.traverse(o => { if (o.material === s) o.castShadow = T.solid[1]; });
  for (const k of ['heavy', 'thin', 'low']) layers[k].children.forEach(o => { const on = !pick || o.userData.n === pick; o.material.transparent = !on; o.material.opacity = on ? 1 : 0.12; o.material.depthWrite = on; o.material.needsUpdate = true; if (pick && on) layers[k].visible = true; }); }
function wires(l) { $('w').replaceChildren(...l.map(([n, s]) => { const b = document.createElement('button'); b.innerHTML = `<b>${n}</b><span>${s}</span>`; b.setAttribute('aria-pressed', false); b.onclick = () => { pick = pick === n ? null : n; [...$('w').children].forEach(c => c.setAttribute('aria-pressed', c === b && !!pick)); apply(); }; return b; })); }
function group(el, items, on) { const bs = items.map(([k, s]) => { const b = document.createElement('button'); b.textContent = s; b.onclick = () => { on(k); if (el.id === 'v') mark(k); }; b.dataset.k = k; return b; }), mark = k => bs.forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k)); el.append(...bs); return mark; }
group($('v'), [['neutral', 'Range or dryer'], ['240', '240 V'], ['120', '120 V'], ['two240', '2 × 240 V'], ['two120', '2 × 120 V'], ['mixed', '240 V + 120 V']], k => { build(version = k); view(at); })(version);
let at = Q.get('view') || 'angle'; const VIEWS = { angle: [210, 200, 800], front: [0, 0, 900], side: [760, 90, 330], below: [-120, -520, 620], close: [-90, 110, 330] };
function view(k) { at = k; const wide = innerWidth > 700, z = k === 'close' ? W / 325.6 : W / 325.6 * Math.max(1, 1.25 / Math.max(0.35, (innerWidth - (wide ? 310 : 0)) / innerHeight)); ctl.target.set(k === 'close' ? -W * 0.05 : 0, k === 'close' ? H * 0.05 : 0, 45); cam.position.set(...VIEWS[k]).multiplyScalar(z); ctl.update(); }
group($('c'), [['angle', 'Angle'], ['front', 'Front'], ['side', 'Side'], ['below', 'From below'], ['close', 'Contactor']], view);
for (const k in T) { const l = document.createElement('label'), i = document.createElement('input'); i.type = 'checkbox'; i.checked = T[k][1]; i.onchange = () => { T[k][1] = i.checked; apply(); }; l.append(i, ' ' + T[k][0] + (k === 'door' ? ' closed' : '')); $('t').append(l); }
function size() { const w = innerWidth, h = innerHeight, wide = w > 700; renderer.setSize(w, h); cam.aspect = w / h; if (wide) cam.setViewOffset(w, h, -155, 0, w, h); else cam.setViewOffset(w, h, 0, h * 0.19, w, h); cam.updateProjectionMatrix(); }
addEventListener('resize', size); size(); build(version); now = want; view(at); if (Q.get('hide')) { $('p').style.display = 'none'; cam.clearViewOffset(); }
const ray = new THREE.Raycaster(), tip = $('tip'); let hover = null;
renderer.domElement.addEventListener('pointermove', e => hover = e.buttons ? null : e); renderer.domElement.addEventListener('pointerleave', () => hover = null); renderer.domElement.addEventListener('click', e => hover = e);
function label() { if (!hover) { tip.style.display = 'none'; return; } ray.setFromCamera(new THREE.Vector2(hover.clientX / innerWidth * 2 - 1, 1 - hover.clientY / innerHeight * 2), cam); const seen = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; }; const hits = ray.intersectObject(root, true).filter(h => h.object.userData.name && seen(h.object)), hit = hits.find(h => !h.object.material.transparent) || hits[0]; tip.style.display = hit ? 'block' : 'none'; if (hit) { tip.textContent = hit.object.userData.name; tip.style.left = Math.min(hover.clientX + 14, innerWidth - 310) + 'px'; tip.style.top = Math.min(hover.clientY + 14, innerHeight - 60) + 'px'; } hover = null; label.off = false; }
let last = 0; renderer.setAnimationLoop(t => { now += (want - now) * 0.12; layers.door.userData.hinge.rotation.y = -now * 2.6; ctl.update(); if (hover && t - last > 60) { last = t; label(); } renderer.render(scene, cam); });
