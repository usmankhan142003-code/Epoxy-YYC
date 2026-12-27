import * as T from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

const $ = s => document.querySelector(s), root = document.documentElement;
const demo = $('form[data-demo]');
if (demo) demo.onsubmit = e => { e.preventDefault(); demo.querySelector('.note').textContent = 'This is a demo, so nothing was sent. On your site this goes straight to you.'; };

const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const SECT = [...document.querySelectorAll('.s')], cl = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const only = s => SECT.forEach(x => { x.classList.toggle('on', x === s); x.style.opacity = x === s ? 1 : 0; });
let R; try { R = new T.WebGLRenderer({ canvas: $('#gl'), antialias: true, powerPreference: 'high-performance' }); } catch { root.classList.add('still'); document.body.style.background = '#1c2836'; only(SECT[5]); }
if (still) root.classList.add('still');
if (R) scene3d();

function scene3d() {
  const touch = matchMedia('(pointer:coarse)').matches;
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  R.toneMapping = T.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.shadowMap.autoUpdate = false;
  const S = new T.Scene(), cam = new T.PerspectiveCamera(40, 1, .1, 600);
  S.fog = new T.Fog('#e6c7bb', 50, 400);

  /* textures drawn in code: world scale, so boards and seams keep their size on any wall */
  const tex = (size, draw, rep) => { const c = document.createElement('canvas'); c.width = c.height = size; draw(c.getContext('2d'), size); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t; };
  const noise = (g, n, a, amp) => { const d = g.getImageData(0, 0, n, n); for (let i = 0; i < d.data.length; i += 4) { const v = (rnd() - .5) * amp; d.data[i] += v; d.data[i + 1] += v; d.data[i + 2] += v; } g.putImageData(d, 0, 0); };
  const boards = tex(512, (g, n) => { for (let i = 0; i < 4; i++) { const v = 205 + rnd() * 40; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(i * n / 4, 0, n / 4, n); g.fillStyle = '#383838'; g.fillRect(i * n / 4, 0, 7, n); } noise(g, n, 0, 16); }, .8);
  const planks = tex(1024, (g, n) => { for (let y = 0; y < 8; y++) for (let x = -1; x < 2; x++) { const v = rnd() * 34; g.fillStyle = `rgb(${188 + v},${148 + v},${104 + v})`; g.fillRect((x + (y % 3) / 3) * n, y * n / 8, n, n / 8 - 3); g.strokeStyle = 'rgba(90,55,25,.13)'; for (let k = 0; k < 7; k++) { const yy = (y + rnd()) * n / 8; g.beginPath(); g.moveTo(0, yy); g.bezierCurveTo(n / 3, yy + 8, n / 1.5, yy - 8, n, yy); g.stroke(); } } }, .55);
  const conc = tex(512, (g, n) => { g.fillStyle = '#c4c3bf'; g.fillRect(0, 0, n, n); for (let i = 0; i < 90; i++) { const x = rnd() * n, y = rnd() * n, r = 20 + rnd() * 80, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, rnd() > .5 ? '#ffffff16' : '#00000012'); q.addColorStop(1, '#0000'); g.fillStyle = q; g.fillRect(0, 0, n, n); } noise(g, n, 0, 22); }, .3);
  const marble = tex(512, (g, n) => { g.fillStyle = '#f2f0ec'; g.fillRect(0, 0, n, n); g.strokeStyle = '#8c8a8733'; for (let i = 0; i < 12; i++) { g.lineWidth = .6 + rnd() * 5; let x = rnd() * n, y = 0; g.beginPath(); g.moveTo(x, y); while (y < n) { x += (rnd() - .35) * 60; y += 24; g.lineTo(x, y); } g.stroke(); } }, .4);
  for (const t of [boards, planks, conc, marble]) t.colorSpace = T.SRGBColorSpace;
  const mat = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .85, ...o });
  const M = {
    side: mat('#2b2f35', { map: boards, bumpMap: boards, bumpScale: 3, roughness: .7 }), cedar: mat('#b0713f', { map: boards, bumpMap: boards, bumpScale: 2 }), roof: mat('#23262b', { bumpMap: boards, bumpScale: 4, roughness: .45, metalness: .55 }),
    conc: mat('#d4d2cd', { map: conc }), floor: mat('#ffffff', { map: planks, roughness: .42 }), wood: mat('#d9a869'), black: mat('#15171a', { roughness: .45, metalness: .4 }), wall: mat('#f1ede6', { side: T.DoubleSide }), dirt: mat('#8d6f55', { map: conc }),
    glass: new T.MeshPhysicalMaterial({ color: '#cfe0ea', roughness: .03, metalness: 0, transparent: true, opacity: .2, envMapIntensity: 2.4, depthWrite: false }),
    cab: mat('#24433b', { roughness: .5 }), stone: mat('#fff', { map: marble, roughness: .22 }), brass: mat('#c79a52', { metalness: .9, roughness: .28 }), fabric: mat('#c9bba6'), rug: mat('#a34e2f'), leaf: mat('#4a6b3c'), glow: new T.MeshStandardMaterial({ color: '#fff2d8', emissive: '#ffbe73', emissiveIntensity: 0 }),
    tree: mat('#fff', { flatShading: true, vertexColors: true }), grass: mat('#7f9152', { side: T.DoubleSide })
  };
  const wuv = g => { g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, n = g.attributes.normal, u = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i)); if (ax > ay && ax > az) { u[2 * i] = p.getZ(i); u[2 * i + 1] = p.getY(i); } else if (ay > az) { u[2 * i] = p.getZ(i); u[2 * i + 1] = p.getX(i); } else { u[2 * i] = p.getX(i); u[2 * i + 1] = p.getY(i); } } g.setAttribute('uv', new T.BufferAttribute(u, 2)); return g; };

  /* every piece knows when it arrives (scroll position) and where from */
  const parts = [], out = k => 1 - (1 - k) ** 4;
  const put = (geo, m, x, y, z, t, from = [0, 0, 0], o = {}) => { const a = new T.Mesh(wuv(geo), m); a.position.set(x, y, z); if (o.rz) a.rotation.z = o.rz; a.castShadow = m !== M.glass && !o.ns; a.receiveShadow = m !== M.glass; S.add(a); if (t != null) parts.push({ a, b: a.position.clone(), t, d: o.d || .045, f: from, g: o.grow }); return a; };
  const box = (w, h, d, ...r) => put(new T.BoxGeometry(w, h, d), ...r), cyl = (r1, r2, h, ...r) => put(new T.CylinderGeometry(r1, r2, h, 24), ...r);

  /* land */
  const hill = (x, z) => { const d = Math.hypot(x, z); return (Math.sin(x * .07) * Math.cos(z * .06) * 1.3 + Math.sin(x * .19 + z * .13) * .3) * ss(14, 45, d); };
  { const g = new T.PlaneGeometry(320, 320, 120, 120).rotateX(-Math.PI / 2), p = g.attributes.position, c = new Float32Array(p.count * 3), a = new T.Color('#8b9458'), b = new T.Color('#b5a368'), q = new T.Color();
    for (let i = 0; i < p.count; i++) { p.setY(i, hill(p.getX(i), p.getZ(i)) - .02); q.copy(a).lerp(b, rnd() * .55 + .2 * Math.sin(p.getX(i) * .1)); q.toArray(c, i * 3); }
    g.setAttribute('color', new T.BufferAttribute(c, 3)); g.computeVertexNormals(); const m = new T.Mesh(g, mat('#fff', { vertexColors: true })); m.receiveShadow = true; S.add(m); }
  { const sh = new T.Shape(); for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283, r = 1 + .07 * Math.sin(a * 5) + .05 * Math.sin(a * 9 + 1); sh[i ? 'lineTo' : 'moveTo'](Math.cos(a) * 10.6 * r + .6, Math.sin(a) * 8.2 * r); } const g = new T.ShapeGeometry(sh).rotateX(-Math.PI / 2); const m = new T.Mesh(wuv(g), M.dirt); m.position.y = .012; m.receiveShadow = true; S.add(m); }
  /* Rockies */
  for (const [z, h, col, n] of [[-165, 74, '#7f90a8', 1], [-112, 25, '#5d7078', 2]]) { const g = new T.PlaneGeometry(460, 60, 110, 14).rotateX(-Math.PI / 2).toNonIndexed(), p = g.attributes.position, c = new Float32Array(p.count * 3), N = (x, y) => { let v = 0, a = 1, f = .028; for (let i = 0; i < 5; i++) { v += a * (1 - Math.abs(Math.sin(x * f + i * 2.1 * n + Math.sin(y * f * 1.7 + i) * 1.4))); a *= .48; f *= 2.07; } return v / 1.9; };
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getZ(i); p.setY(i, N(x, y) ** 1.6 * h * (1 - (Math.abs(y) / 30) ** 1.5) - 1); }
    g.computeVertexNormals(); const a = new T.Color(col), b = new T.Color('#f4f3f5'), q = new T.Color(); for (let i = 0; i < p.count; i += 3) { const y = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3; q.copy(a).lerp(b, n === 1 ? ss(24, 33, y + (rnd() - .5) * 7) : 0); for (let k = 0; k < 3; k++) q.toArray(c, (i + k) * 3); }
    g.setAttribute('color', new T.BufferAttribute(c, 3)); const m = new T.Mesh(g, mat('#fff', { vertexColors: true, flatShading: true, fog: true })); m.position.set(-10, 0, z); S.add(m); }
  /* spruce */
  { const pos = [], col = [], dark = new T.Color('#23402f'), lite = new T.Color('#4d7048'); for (let l = 0; l < 7; l++) { const g = new T.ConeGeometry((1.5 - l * .19), 1.7, 11, 1, true).toNonIndexed(), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), a = Math.atan2(p.getZ(i), p.getX(i)), j = y < 0 ? 1 + .2 * Math.sin(a * 5 + l * 2) : 1; pos.push(p.getX(i) * j, y + 1.4 + l * .92 + (y < 0 ? .16 * Math.sin(a * 7 + l) : 0), p.getZ(i) * j); const c = dark.clone().lerp(lite, y < 0 ? .75 : .05); col.push(c.r, c.g, c.b); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    const at = [[-11.5, -5, .95], [-14, -1.5, .7], [-13, -10, 1.2], [12.5, -7, .95], [15, -3, .75], [14, -12, 1.1]]; while (at.length < 170) { const a = rnd() * 6.283, r = 24 + rnd() * 62, x = Math.cos(a) * r, z = Math.sin(a) * r; if (z < 6 && (z > -34 || rnd() < .35) && (Math.abs(x + z * .35) > 17 || z < -52)) at.push([x, z, .55 + rnd() * .55]); }
    const m = new T.InstancedMesh(g, M.tree, at.length), o = new T.Object3D(); at.forEach(([x, z, s], i) => { o.position.set(x, hill(x, z) - .3, z); o.rotation.y = rnd() * 6; o.scale.set(s, s * (.95 + rnd() * .35), s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, new T.Color().setScalar(.8 + rnd() * .5)); }); m.castShadow = true; S.add(m); }
  { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-.05, 0, 0, .05, 0, 0, .03, .42, .06, 0, 0, -.05, 0, 0, .05, -.07, .34, 0, -.04, 0, .03, .05, 0, -.02, .1, .27, -.05], 3)); g.computeVertexNormals(); const n = touch ? 2600 : 7000, m = new T.InstancedMesh(g, M.grass, n), o = new T.Object3D(), c = new T.Color(); let i = 0; while (i < n) { const x = (rnd() - .5) * 62, z = rnd() * 38 - 14; if (((x - .6) / 11.3) ** 2 + (z / 8.8) ** 2 < 1 || (z > 2 && ((x > 1.8 && x < 6.9) || Math.abs(x + 2.5) < 1.1))) continue; o.position.set(x, hill(x, z), z); o.rotation.y = rnd() * 6; o.scale.setScalar(.5 + rnd() * .9); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set('#9aa35c').lerp(new T.Color('#d8c27c'), rnd() * .8)); i++; } m.receiveShadow = true; S.add(m); }

  /* house: gabled hall x -6..1, z -5..4, plus garage wing x 1..7.5 */
  const X0 = -6, X1 = 1, CX = -2.5, Z0 = -5, Z1 = 4, H = 5.2, RISE = 3.1, ang = Math.atan2(RISE, 3.5), SL = Math.hypot(3.5, RISE);
  /* stakes and string */
  const pegs = []; for (const [x, z] of [[X0, Z1], [X1, Z1], [7.5, 3], [7.5, Z0], [X0, Z0]]) pegs.push(box(.09, .9, .09, M.wood, x, .4, z));
  const line = new T.Line(new T.BufferGeometry().setFromPoints([[X0, Z1], [X1, Z1], [X1, 3], [7.5, 3], [7.5, Z0], [X0, Z0], [X0, Z1]].map(([x, z]) => new T.Vector3(x, .75, z))), new T.LineBasicMaterial({ color: '#ff5a1f' })); S.add(line); pegs.push(line);
  /* foundation */
  box(7.5, .5, 9.5, M.conc, CX, .02, -.5, .07, [0, -.6, 0], { d: .06 }); box(6.6, .44, 8.3, M.conc, 4.2, 0, -.95, .095, [0, -.6, 0], { d: .06 });
  box(4.8, .1, 9, M.conc, 4.35, .03, 7.6, .585, [0, 0, 14], { d: .06 }); for (let i = 0; i < 6; i++) box(2, .1, .95, M.conc, CX, .05, 5.1 + i * 1.25, .6 + i * .006, [0, 0, 9]);

  /* framing: one instanced mesh, each stick with its own timing */
  const sticks = [], stick = (a, b, w, d, t, f = [0, 6, 0]) => { const A = new T.Vector3(...a), B = new T.Vector3(...b), dir = B.clone().sub(A), len = dir.length(), q = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), dir.normalize()); sticks.push({ m: A.add(B).multiplyScalar(.5), q, s: new T.Vector3(w, len, d), t, f }); };
  const F = .25; for (const x of [X0 + .1, X1 - .1]) { for (let i = 0; i <= 18; i++) { const z = Z0 + .1 + i * 8.8 / 18; stick([x, F, z], [x, H, z], .1, .05, .2 + i * .004); } for (const y of [F + .03, 2.8, H]) stick([x, y, Z0], [x, y, Z1], .1, .06, .24 + y * .004, [x < -3 ? -5 : 5, 0, 0]); }
  for (let i = 0; i <= 14; i++) { const x = X0 + .1 + i * 6.8 / 14, top = H + RISE * (1 - Math.abs(x - CX) / 3.5); stick([x, F, Z0 + .1], [x, top - .1, Z0 + .1], .05, .1, .22 + i * .004); if (i < 2 || i > 12) stick([x, F, Z1 - .1], [x, top - .1, Z1 - .1], .05, .1, .24 + i * .003); }
  for (let i = 0; i <= 12; i++) { const z = Z0 + .1 + i * 8.8 / 12, t = .3 + i * .005; stick([X0, H, z], [CX, H + RISE, z], .16, .07, t, [-3, 7, 0]); stick([X1, H, z], [CX, H + RISE, z], .16, .07, t, [3, 7, 0]); if (i % 3 === 0) stick([X0 + 1.2, H + 1.06, z], [X1 - 1.2, H + 1.06, z], .14, .07, t + .01, [0, 7, 0]); }
  stick([CX, H + RISE - .06, Z0], [CX, H + RISE - .06, Z1], .07, .22, .3, [0, 8, 0]);
  for (let i = 0; i <= 13; i++) { const x = X1 + .2 + i * 6.2 / 13; stick([x, F, Z0 + .1], [x, 2.9, Z0 + .1], .05, .1, .27 + i * .003); stick([x, 2.95, Z0], [x, 2.95, 3], .05, .2, .33 + i * .003); } for (let i = 0; i <= 14; i++) stick([7.4, F, Z0 + .1 + i * 7.8 / 14], [7.4, 2.9, Z0 + .1 + i * 7.8 / 14], .1, .05, .28 + i * .003); for (const x of [1.3, 1.7, 7, 7.4]) stick([x, F, 2.9], [x, 2.9, 2.9], .05, .1, .32);
  stick([X1, 2.8, 2.9], [7.5, 2.8, 2.9], .1, .25, .335);
  const W = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), M.wood, sticks.length); W.castShadow = W.receiveShadow = true; W.frustumCulled = false; const wc = new T.Color(); sticks.forEach((_, i) => W.setColorAt(i, wc.setScalar(.82 + rnd() * .3))); S.add(W);

  /* shell */
  const gable = (w, top, inset, hole) => { const s = new T.Shape(), k = inset, hw = w / 2 - k; s.moveTo(-hw, F + 0); s.lineTo(hw, F); s.lineTo(hw, top); s.lineTo(0, top + RISE); s.lineTo(-hw, top); s.closePath(); if (hole) { const h = new T.Path(), a = hw - hole, sl = RISE / 3.5, t2 = top - hole * .45; h.moveTo(-a, F); h.lineTo(-a, t2); h.lineTo(0, t2 + a * sl); h.lineTo(a, t2); h.lineTo(a, F); h.closePath(); s.holes.push(h); } return s; };
  box(.14, H - F, 9.1, M.side, X0 - .08, (H + F) / 2, -.5, .41, [0, 11, 0]); box(.14, H - F, 9.1, M.side, X1 + .08, (H + F) / 2, -.5, .425, [0, 11, 0]);
  put(new T.ExtrudeGeometry(gable(7.3, H, 0), { depth: .14, bevelEnabled: false }), M.side, CX, 0, Z0 - .12, .42, [0, 11, 0]);
  /* front frame drawn as four boards, so the glass can fill the gable */
  box(.62, H - F + .1, .34, M.side, X0 + .15, (H + F) / 2, Z1, .435, [0, 11, 0]); box(.62, H - F + .1, .34, M.side, X1 - .15, (H + F) / 2, Z1, .44, [0, 11, 0]);
  for (const s of [-1, 1]) { box(SL + .55, .42, .34, M.side, CX + s * 1.72, H + RISE / 2 - .22, Z1, .45, [s * 4, 9, 0], { rz: -s * ang });
    box(SL + .62, .16, 10.1, M.roof, CX + s * 1.93, H + RISE / 2 + .1, -.45, s < 0 ? .455 : .47, [s * 5, 9, 0], { rz: -s * ang }); }
  /* glazing */
  { const a = 3.05, y = 2.75, s = new T.Shape(); s.moveTo(-a, y); s.lineTo(a, y); s.lineTo(a, H - .35); s.lineTo(0, H - .35 + a * RISE / 3.5); s.lineTo(-a, H - .35); s.closePath(); put(new T.ShapeGeometry(s), M.glass, CX, 0, Z1, .49, [0, 0, 7]);
    box(6.1, .12, .16, M.black, CX, y, Z1, .475, [0, 0, 7]); for (const x of [-1.1, 1.1]) box(.09, 5.2, .14, M.black, CX + x, 2.85 + F, Z1, .48, [0, 0, 7]); for (const x of [-2.08, 2.08]) box(1.85, y - F, .03, M.glass, CX + x, (y + F) / 2, Z1, .495, [0, 0, 7]);
  }
  const doors = [-1, 1].map(s => { const g = new T.Group(); const w = 1.08; for (const [bw, bh, x, yy] of [[.07, 2.45, -w / 2, 0], [.07, 2.45, w / 2, 0], [w, .07, 0, -1.2], [w, .07, 0, 1.2]]) { const m = new T.Mesh(new T.BoxGeometry(bw, bh, .06), M.black); m.position.set(x, yy, 0); m.castShadow = true; g.add(m); } g.add(new T.Mesh(new T.PlaneGeometry(w, 2.4), M.glass)); g.position.set(CX + s * .55, 1.5, Z1 + .1); S.add(g); parts.push({ a: g, b: g.position.clone(), t: .5, d: .045, f: [0, 0, 7], door: s }); return g; });
  /* garage wing */
  box(.14, 2.75, 8.2, M.cedar, 7.58, 1.62, -.95, .43, [9, 0, 0]); box(6.6, 2.75, .14, M.cedar, 4.3, 1.62, Z0 - .05, .435, [0, 9, 0]); box(.75, 2.75, .16, M.cedar, 1.52, 1.62, 3.05, .45, [0, 9, 0]); box(.75, 2.75, .16, M.cedar, 7.25, 1.62, 3.05, .455, [0, 9, 0]); box(5, .5, .16, M.cedar, 4.38, 2.75, 3.05, .46, [0, 9, 0]);
  box(7, .3, 9.2, M.roof, 4.5, 3.14, -.6, .475, [0, 9, 0]); for (let i = 0; i < 4; i++) { box(4.96, .54, .07, M.black, 4.38, .53 + i * .56, 3, .5 + i * .008, [0, 4, 0]); } box(4.3, .3, .02, M.glow, 4.38, 2.21, 3.05, .53, [0, 4, 0]);
  /* planting */
  for (let i = 0; i < 26; i++) { const lf = i < 13, x = lf ? X0 + .3 + rnd() * 2 : -1.1 + rnd() * 2.4, z = 4.7 + rnd() * 1.1, r = .22 + rnd() * .3; put(new T.IcosahedronGeometry(r, 1), M.leaf, x, r * .6, z, .6 + rnd() * .03, [0, -.9, 0]); }
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) { cyl(.035, .035, .5, M.black, CX + s * 1.35, .25, 5.6 + i * 1.5, .62, [0, -.7, 0]); cyl(.07, .07, .08, M.glow, CX + s * 1.35, .53, 5.6 + i * 1.5, .62, [0, -.9, 0], { ns: 1 }); }

  /* inside: arrives as the camera walks in */
  box(6.7, .05, 8.7, M.floor, CX, F + .04, -.5, .655, [0, 0, 0], { grow: 1, ns: 1 });
  box(.05, H - F, 8.7, M.wall, X0 + .24, (H + F) / 2, -.5, .72, [0, -5.2, 0], { ns: 1, d: .06 }); box(.05, H - F, 8.7, M.wall, X1 - .24, (H + F) / 2, -.5, .73, [0, -5.2, 0], { ns: 1, d: .06 });
  put(new T.ShapeGeometry(gable(7, H, .2)), M.wall, CX, 0, Z0 + .22, .735, [0, -8.3, 0], { ns: 1, d: .06 });
  for (const s of [-1, 1]) box(SL, .04, 8.8, M.wall, CX + s * 1.76, H + RISE / 2 + .0, -.5, .7, [s * .1, .5, 0], { rz: -s * ang, ns: 1 });
  const K = Z0 + .6; for (let i = 0; i < 2; i++) box(.98, 2.7, .72, M.cab, X0 + .8 + i * 1, F + 1.4, K, .75 + i * .006, [0, 6, 0]); for (let i = 0; i < 4; i++) { box(.97, .86, .7, M.cab, X0 + 2.8 + i, F + .5, K, .76 + i * .006, [0, 6, 0]); box(.34, .02, .03, M.brass, X0 + 2.8 + i, F + .78, K + .37, .775, [0, 6, 0]); } for (const i of [0, 1]) box(.03, 1, .04, M.brass, X0 + 1.16 + i * .26, F + 1.35, K + .38, .775, [0, 6, 0]);
  box(4.06, .06, .76, M.stone, X0 + 4.3, F + .97, K + .02, .782, [0, 5, 0]); box(4.06, 1.1, .04, M.stone, X0 + 4.3, F + 1.55, K - .3, .785, [0, 5, 0]); box(4.06, .07, .3, M.wood, X0 + 4.3, F + 2.15, K - .16, .79, [0, 5, 0]); for (let i = 0; i < 9; i++) { const h = .14 + rnd() * .16; cyl(.05 + rnd() * .04, .06, h, [M.stone, M.brass, M.cab, M.rug][i % 4], X0 + 2.6 + i * .42, F + 2.19 + h / 2, K - .12, .8, [0, 4, 0]); }
  box(3.3, .88, 1.05, M.cedar, CX + .1, F + .5, -2.15, .765, [0, 6, 0]); box(3.6, .09, 1.3, M.stone, CX + .1, F + .98, -2.15, .78, [0, 6, 0]);
  for (let i = 0; i < 3; i++) { const x = CX - 1 + i * 1.1; cyl(.2, .19, .07, M.fabric, x, F + .72, -1.15, .79, [0, 5, 0]); for (const [a, b] of [[-.13, -.13], [.13, -.13], [-.13, .13], [.13, .13]]) cyl(.014, .018, .7, M.black, x + a, F + .37, -1.15 + b, .79, [0, 5, 0]);
    cyl(.008, .008, 3.9, M.black, x, F + 2.05 + 2.1, -2.15, .775 + i * .006, [0, 5, 0]); put(new T.SphereGeometry(.17, 24, 16), M.glow, x, F + 2.05, -2.15, .775 + i * .006, [0, 5, 0], { ns: 1 }); cyl(.05, .09, .12, M.brass, x, F + 2.24, -2.15, .775 + i * .006, [0, 5, 0]); }
  cyl(.13, .09, .26, M.rug, CX + 1.1, F + 1.15, -2.2, .8, [0, 4, 0]); for (let i = 0; i < 9; i++) put(new T.IcosahedronGeometry(.1 + rnd() * .07, 1), M.leaf, CX + 1.1 + (rnd() - .5) * .4, F + 1.4 + rnd() * .3, -2.2 + (rnd() - .5) * .4, .805, [0, 4, 0]);
  box(1.0, .42, 2.5, M.fabric, X0 + .95, F + .3, 1.6, .77, [0, 6, 0]); box(.28, .55, 2.5, M.fabric, X0 + .55, F + .66, 1.6, .775, [0, 6, 0]); box(2.2, .02, 3, M.rug, X0 + 1.9, F + .08, 1.6, .755, [0, 3, 0]);

  /* sky */
  const sky = { top: { value: new T.Color() }, hor: { value: new T.Color() }, sun: { value: new T.Color() }, dir: { value: new T.Vector3() }, night: { value: 0 } };
  const dome = new T.Mesh(new T.SphereGeometry(300, 32, 20), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: sky, vertexShader: 'varying vec3 v;void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform vec3 top,hor,sun,dir;uniform float night;varying vec3 v;float h(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  void main(){vec3 d=normalize(v);float y=max(d.y,0.);vec3 c=mix(hor,top,pow(smoothstep(0.,.62,y),.7));float s=max(dot(d,normalize(dir)),0.);c+=sun*(pow(s,9.)*.28+pow(s,90.)*.4)*(1.-night);vec3 g=d*150.;vec3 f=fract(g)-.5;c+=step(.996,h(floor(g)))*smoothstep(.32,.0,length(f))*night*smoothstep(.05,.4,y);gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }` })); S.add(dome);
  const sun = new T.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.setScalar(touch ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 90 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .04; sun.shadow.radius = 5; S.add(sun, sun.target);
  const hemi = new T.HemisphereLight('#fff', '#8a7a62', 1); S.add(hemi);
  const lamps = [[CX, 3.4, -.9, 26], [CX, 4.2, 1.2, 30], [CX, 1.4, 5.6, 9]].map(([x, y, z, i]) => { const l = new T.PointLight('#ffc88f', 0, 15, 1.7); l.position.set(x, y, z); l.userData.i = i; S.add(l); return l; });
  /*      at   top        horizon    sun        int   sun position     sky  exposure night */
  const DAY = [[0, '#5f7fae', '#f3bfa6', '#ffc193', 3.6, [-22, 11, 15], 1.25, 1.15, 0], [.2, '#3f7fc4', '#cfe2ee', '#ffeed6', 3.6, [-16, 21, 17], 1.15, .9, 0], [.52, '#3a78bd', '#d6e2e6', '#ffe9c9', 3.5, [15, 19, 19], 1.1, .9, 0], [.64, '#39528b', '#f6a06a', '#ff9550', 2.9, [24, 6, 13], .8, .95, 0], [.73, '#101e42', '#a8616b', '#ff7a5a', .55, [26, 3, 9], .5, 1.05, .5], [.8, '#081024', '#2b3a63', '#8fa9e8', .5, [-14, 20, 14], .42, 1.15, 1], [1, '#070d20', '#33426b', '#93acec', .75, [-14, 20, 14], .55, 1.2, 1]];
  const ca = new T.Color(), cb = new T.Color(), lerpC = (t, a, b, k) => t.copy(ca.set(a)).lerp(cb.set(b), k);
  const env = new T.PMREMGenerator(R), envS = new T.Scene(); { const g = new T.Mesh(new T.SphereGeometry(20, 32, 16), new T.ShaderMaterial({ side: T.BackSide, vertexShader: 'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 v;void main(){vec3 d=normalize(v);vec3 c=mix(vec3(.95,.74,.6),vec3(.3,.46,.75),smoothstep(-.02,.6,d.y));c=mix(vec3(.2,.18,.14),c,smoothstep(-.06,.02,d.y));c+=vec3(6.,4.4,3.)*smoothstep(.93,.99,dot(d,normalize(vec3(.5,.35,.8))));gl_FragColor=vec4(c,1.);}' })); envS.add(g); S.environment = env.fromScene(envS, .02).texture; }

  /* camera walk */
  const V = (...a) => new T.Vector3(...a), PATH = [[0, V(13, 1.5, 19), V(-1, 3.2, -4)], [.14, V(11, 6.2, 15), V(.2, .6, -.6)], [.3, V(-4, 4.2, 17.5), V(-.2, 3.2, 0)], [.42, V(-15, 3.2, 13.5), V(-.6, 3.6, 0)], [.56, V(8.5, 2.6, 18.5), V(-.2, 3.4, 0)], [.66, V(-1, 1.9, 15), V(-1.6, 3.4, 0)], [.735, V(CX, 1.85, 8.4), V(CX, 2.6, 0)], [.8, V(CX, 1.85, 3.1), V(CX, 1.95, -4)], [.875, V(CX - .7, 2.15, 2.7), V(CX + .1, 1.75, -4)], [.94, V(CX + 1, 2, 11), V(-1.6, 3, 0)], [1, V(11.5, 2.1, 17.5), V(-.4, 3.1, -1)]];
  const at = (p, k) => { let i = 0; while (i < PATH.length - 2 && p > PATH[i + 1][0]) i++; const f = cl((p - PATH[i][0]) / (PATH[i + 1][0] - PATH[i][0])), P = j => PATH[Math.min(PATH.length - 1, Math.max(0, j))]; const t0 = P(i)[0], t1 = P(i + 1)[0], dt = t1 - t0, tan = j => { const a = P(j - 1), b = P(j + 1); return j <= 0 || j >= PATH.length - 1 ? V(0, 0, 0) : b[k].clone().sub(a[k]).multiplyScalar(1 / (b[0] - a[0])); }; const f2 = f * f, f3 = f2 * f; return P(i)[k].clone().multiplyScalar(2 * f3 - 3 * f2 + 1).add(tan(i).multiplyScalar((f3 - 2 * f2 + f) * dt * .6)).add(P(i + 1)[k].clone().multiplyScalar(-2 * f3 + 3 * f2)).add(tan(i + 1).multiplyScalar((f3 - f2) * dt * .6)); };

  /* siding choice */
  const SIDE = { Charcoal: '#343a42', White: '#f0ece4', Sage: '#7d9079', Barn: '#8e2f22' }, want = new T.Color(SIDE[$('#sw').dataset.start] || SIDE.Charcoal); M.side.color.copy(want);
  $('#sw').innerHTML = Object.entries(SIDE).map(([k, c]) => `<button type="button" aria-pressed="${k === $('#sw').dataset.start}"><i style="background:${c}"></i>${k}</button>`).join('');
  $('#sw').onclick = e => { const b = e.target.closest('button'); if (!b) return; want.set(SIDE[b.textContent]); for (const x of $('#sw').children) x.setAttribute('aria-pressed', x === b); };

  /* glow at night, only where the device can afford it */
  let comp, bloom; if (!touch) { comp = new EffectComposer(R, new T.WebGLRenderTarget(2, 2, { type: T.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(S, cam)); bloom = new UnrealBloomPass(new T.Vector2(2, 2), .3, .55, .92); comp.addPass(bloom); comp.addPass(new OutputPass()); }
  let q = Math.min(devicePixelRatio || 1, touch ? 1.6 : 1.75), tall = 0;
  const size = () => { const w = innerWidth, h = $('#gl').clientHeight; R.setPixelRatio(q); R.setSize(w, h, false); if (comp) { comp.setPixelRatio(q); comp.setSize(w, h); } cam.aspect = w / h; tall = cl((1.3 - cam.aspect) / .8); cam.fov = mix(38, 58, tall); cam.updateProjectionMatrix(); dirty = 9; };
  let dirty = 9, pos = still ? 1 : 0, last = 0, slow = 16, mx = 0, my = 0, tx = 0, ty = 0, prev = -1; addEventListener('resize', size); size();
  addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { tx = e.clientX / innerWidth - .5; ty = e.clientY / innerHeight - .5; } });
  const m4 = new T.Matrix4(), v3 = new T.Vector3(), zero = new T.Vector3(0, 0, 0);
  const set = p => {
    sticks.forEach((s, i) => { const k = cl((p - s.t) / .05), e = 1 - out(k); v3.set(s.m.x + s.f[0] * e, s.m.y + s.f[1] * e, s.m.z + s.f[2] * e); W.setMatrixAt(i, m4.compose(v3, s.q, k > 0 ? s.s : zero)); }); W.instanceMatrix.needsUpdate = true;
    for (const o of parts) { const k = cl((p - o.t) / o.d), e = 1 - out(k); o.a.visible = k > 0; o.a.position.set(o.b.x + o.f[0] * e, o.b.y + o.f[1] * e, o.b.z + o.f[2] * e); if (o.g) o.a.scale.z = Math.max(.001, 1 - e); if (o.door) o.a.position.x += o.door * 1.05 * ss(.735, .775, p) * (1 - ss(.945, .985, p)); }
    pegs.forEach(a => a.visible = p < .17);
    let i = 0; while (i < DAY.length - 2 && p > DAY[i + 1][0]) i++; const a = DAY[i], b = DAY[i + 1], k = ss(a[0], b[0], p);
    lerpC(sky.top.value, a[1], b[1], k); lerpC(sky.hor.value, a[2], b[2], k); lerpC(sky.sun.value, a[3], b[3], k); sun.color.copy(sky.sun.value); sun.intensity = mix(a[4], b[4], k); sun.position.set(...a[5].map((v, j) => mix(v, b[5][j], k))); sky.dir.value.copy(sun.position); hemi.intensity = mix(a[6], b[6], k); hemi.color.copy(sky.hor.value).lerp(sky.top.value, .3); S.environmentIntensity = mix(a[6], b[6], k) * .42; R.toneMappingExposure = mix(a[7], b[7], k); sky.night.value = mix(a[8], b[8], k); S.fog.color.copy(sky.hor.value);
    const on = ss(.665, .74, p); const inn = ss(.7, .79, p) * (1 - ss(.9, .97, p)); lamps.forEach((l, j) => l.intensity = l.userData.i * on * mix(1, j ? .36 : .22, inn)); M.glow.emissiveIntensity = on * mix(3.2, 1.5, inn); hemi.intensity *= 1 + inn * .5; if (bloom) bloom.strength = .1 + on * mix(.3, .02, inn);
  };
  const frame = now => {
    if (!still) requestAnimationFrame(frame); const dt = now - last; last = now;
    const tr = $('#track'), y = scrollY, end = tr.offsetHeight - innerHeight; if (y > tr.offsetHeight + 80) return;
    if (dt < 250) slow = slow * .96 + dt * .04; if (slow > 27 && q > .7) { q *= .82; slow = 16; size(); }
    if (!still) pos += (cl(y / end) - pos) * (window.SNAP ? 1 : 1 - Math.exp(-Math.min(dt, 60) / 130)); mx += (tx - mx) * .05; my += (ty - my) * .05;
    const p = pos; if (Math.abs(p - prev) > .00002 || dirty) { set(p); prev = p; R.shadowMap.needsUpdate = true; if (dirty) dirty--; }
    M.side.color.lerp(want, window.SNAP ? 1 : .07);
    const c = at(p, 1), l = at(p, 2), ins = ss(.66, .76, p) * (1 - ss(.9, .97, p)); c.sub(l).multiplyScalar(1 + tall * .42 * (1 - ins)).add(l); c.y = Math.max(c.y, 1.1); cam.position.copy(c); cam.lookAt(l); cam.translateX(mx * mix(2.4, .5, ins)); cam.translateY(-my * mix(.8, .25, ins)); if (cam.position.y < .8) cam.position.y = .8; cam.lookAt(l); { const w = innerWidth, h = $('#gl').clientHeight, open = ss(0, .1, p); cam.setViewOffset(w, h, -w * .13 * (1 - ins) * (1 - tall) * open, h * mix(.1 * open, mix(.12, .16, tall), Math.max(ins, tall)), w, h); }
    dome.position.copy(cam.position);
    if (still) only(SECT[5]); else for (const s of SECT) { const a = +s.dataset.a, b = +s.dataset.b, o = ss(a, a + .025, p) * (1 - ss(b - .02, b, p)); s.style.opacity = o; s.classList.toggle('on', o > .02); s.firstElementChild.style.transform = `translateY(${(1 - ss(a, a + .035, p)) * 60}px)`; }
    $('#load').style.width = p * 100 + '%'; comp ? comp.render() : R.render(S, cam);
  };
  requestAnimationFrame(frame); if (still) addEventListener('resize', () => requestAnimationFrame(frame));
  $('#gl').addEventListener('webglcontextlost', () => { document.body.style.background = '#1c2836'; });
}
