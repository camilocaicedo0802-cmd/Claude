// Piezas 3D comunes para los motion graphics GEODA (Three.js, render local en Chromium).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE, RoundedBoxGeometry };
export const W = 1080, H = 1920;
export const C = { navy: 0x14284b, teal: 0x14a6a0, yel: 0xffd23f, red: 0xe22e2e, green: 0x28aa5a, white: 0xffffff, mint: 0xdff5ef };

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const easeOut = x => { x = clamp(x); return 1 - Math.pow(1 - x, 3); };
export const back = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const elastic = x => { x = clamp(x); return x === 0 || x === 1 ? x : Math.pow(2, -9 * x) * Math.sin((x * 10 - 0.75) * 2 * Math.PI / 3) + 1; };
export const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(12345);
export function seeded(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

export function init(opts = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = opts.exposure || 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.style.margin = '0'; document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = opts.envI ?? 0.9;
  const camera = new THREE.PerspectiveCamera(opts.fov || 32, W / H, 0.1, 200);
  const key = new THREE.DirectionalLight(0xffffff, opts.keyI ?? 2.2); key.position.set(4, 9, 6); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024); key.shadow.camera.left = -6; key.shadow.camera.right = 6; key.shadow.camera.top = 8; key.shadow.camera.bottom = -4;
  key.shadow.radius = 6; key.shadow.bias = -0.0005; scene.add(key);
  const rim = new THREE.DirectionalLight(0xbfe8ff, 1.2); rim.position.set(-5, 4, -4); scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xcfe9e4, 0.6));
  // fondo: degradado vertical (canvas) + piso que solo recibe sombra
  const bg = gradientTexture(opts.bg || ['#eaf8f4', '#ffffff', '#fff6db']); scene.background = bg;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.18 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  return { renderer, scene, camera, key, rim, floor, render: () => renderer.render(scene, camera) };
}

export function gradientTexture(cols, w = 4, h = 512) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, h); cols.forEach((col, i) => gr.addColorStop(i / (cols.length - 1), col));
  g.fillStyle = gr; g.fillRect(0, 0, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export async function loadTex(url) {
  const t = await new THREE.TextureLoader().loadAsync(url); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// GEODA real: torno con la silueta de la foto y la foto proyectada de frente (etiqueta real). Girar máx. ±40°.
export async function makeGeoda(height = 3) {
  const prof = await (await fetch('assets/geoda_profile.json')).json();
  const tex = await loadTex('assets/geoda_stick.png');
  const s = height / prof.h; const pts = prof.prof.map(([r, y]) => new THREE.Vector2(Math.max(0.001, r * s), (prof.h - y) * s));
  pts.unshift(new THREE.Vector2(0.001, pts[0].y)); pts.push(new THREE.Vector2(0.001, pts[pts.length - 1].y));
  const geo = new THREE.LatheGeometry(pts.reverse(), 72);
  const pos = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    uv.setXY(i, (prof.cx + x / s) / prof.w, y / height * (1 - 6 / prof.h) + 3 / prof.h);
  }
  uv.needsUpdate = true; geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.42, metalness: 0.0, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.32 });
  const mesh = new THREE.Mesh(geo, mat); mesh.castShadow = true;
  const g = new THREE.Group(); g.add(mesh); g.userData.h = height; return g;
}

export function labelTexture(text, bg = '#ffffff', fg = '#14284b', w = 512, h = 160, sub = null) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `900 ${Math.round(h * 0.5)}px GeodaFont, Arial Black, sans-serif`; g.fillText(text, w / 2, sub ? h * 0.42 : h / 2);
  if (sub) { g.font = `700 ${Math.round(h * 0.2)}px GeodaFont, sans-serif`; g.fillText(sub, w / 2, h * 0.78); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

function glossy(color, rough = 0.25) { return new THREE.MeshPhysicalMaterial({ color, roughness: rough, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.15 }); }
function bandLabel(r, y0, y1, text, arc = Math.PI * 0.9) {   // etiqueta envolvente solo al frente
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.012, r * 1.012, y1 - y0, 48, 1, true, -arc / 2, arc),
    new THREE.MeshStandardMaterial({ map: labelTexture(text), roughness: 0.5 }));
  m.position.y = (y0 + y1) / 2; m.castShadow = true; return m;
}
// frascos genéricos SIN marca (solo la palabra que pida el guion)
export function makeCan(h = 3, color = 0x8fb3d6, text = 'ALUMBRE') {
  const g = new THREE.Group(), r = h * 0.17;
  const body = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h * 0.82, 48), glossy(color, 0.2)); body.position.y = h * 0.41; body.castShadow = true; g.add(body);
  const sh = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), glossy(color, 0.2)); sh.scale.y = 0.45; sh.position.y = h * 0.82; g.add(sh);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.72, r * 0.8, h * 0.16, 40), glossy(0xf2f4f7, 0.3)); cap.position.y = h * 0.93; cap.castShadow = true; g.add(cap);
  g.add(bandLabel(r, h * 0.3, h * 0.55, text)); g.userData.nozzle = new THREE.Vector3(r * 0.5, h, 0); return g;
}
export function makeRollon(h = 3, color = 0xd9c6ef, text = 'ALUMBRE') {
  const g = new THREE.Group(), r = h * 0.2;
  const prof = [[0.001, 0], [r * 0.9, 0], [r, h * 0.05], [r, h * 0.55], [r * 0.75, h * 0.66], [r * 0.6, h * 0.7]].map(([x, y]) => new THREE.Vector2(x, y));
  const body = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), glossy(color, 0.15)); body.castShadow = true; g.add(body);
  const cap = new THREE.Mesh(new RoundedBoxGeometry(r * 1.25, h * 0.32, r * 1.25, 6, r * 0.3), glossy(0x6f7a8c, 0.35)); cap.position.y = h * 0.84; cap.castShadow = true; g.add(cap);
  g.add(bandLabel(r, h * 0.18, h * 0.42, text)); return g;
}
export function makeTube(h = 3, color = 0xbfe8d9, text = 'ALUMBRE') {
  const g = new THREE.Group(); const geo = new THREE.CylinderGeometry(h * 0.21, h * 0.14, h * 0.8, 48);
  const body = new THREE.Mesh(geo, glossy(color, 0.2)); body.position.y = h * 0.5; body.castShadow = true; g.add(body);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(h * 0.1, h * 0.1, h * 0.12, 32), glossy(0x4f9a86, 0.3)); cap.position.y = h * 0.05; g.add(cap);
  const crimp = new THREE.Mesh(new THREE.BoxGeometry(h * 0.44, h * 0.05, h * 0.06), glossy(color, 0.3)); crimp.position.y = h * 0.92; g.add(crimp);
  const lab = bandLabel(h * 0.19, h * 0.45, h * 0.65, text); g.add(lab); return g;
}

let FONT = null;
export async function loadFont() {
  if (FONT) return FONT;
  const json = await new TTFLoader().loadAsync('assets/font.ttf'); FONT = new Font(json);
  const ff = new FontFace('GeodaFont', 'url(assets/font.ttf)'); await ff.load(); document.fonts.add(ff);
  return FONT;
}
export function text3D(str, size = 1, color = C.yel, depth = null, stroke = null) {
  const geo = new TextGeometry(str, { font: FONT, size, depth: depth ?? size * 0.35, curveSegments: 6, bevelEnabled: true, bevelThickness: size * 0.05, bevelSize: size * 0.035, bevelSegments: 3 });
  geo.computeBoundingBox(); const bb = geo.boundingBox; geo.translate(-(bb.max.x + bb.min.x) / 2, -(bb.max.y + bb.min.y) / 2, -(bb.max.z + bb.min.z) / 2);
  const front = new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.2 });
  const side = new THREE.MeshPhysicalMaterial({ color: stroke ?? new THREE.Color(color).multiplyScalar(0.55), roughness: 0.4 });
  const m = new THREE.Mesh(geo, [front, side]); m.castShadow = true; return m;
}

// íconos 3D
export function check3D(s = 1, color = C.green) {
  const sh = new THREE.Shape(); sh.moveTo(-0.5, 0.05); sh.lineTo(-0.18, -0.3); sh.lineTo(0.55, 0.45); sh.lineTo(0.42, 0.57); sh.lineTo(-0.18, -0.05); sh.lineTo(-0.38, 0.17); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.18, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.04, bevelSegments: 3 }); geo.center();
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.2, 48), new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 1 })); disc.rotation.x = Math.PI / 2;
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 1 })); m.position.z = 0.14;
  const g = new THREE.Group(); g.add(disc, m); g.scale.setScalar(s); g.traverse(o => o.castShadow = true); return g;
}
export function cross3D(s = 1, color = C.red) {
  const g = new THREE.Group(); const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 1 });
  for (const a of [Math.PI / 4, -Math.PI / 4]) { const b = new THREE.Mesh(new RoundedBoxGeometry(1.5, 0.32, 0.3, 4, 0.1), mat); b.rotation.z = a; b.castShadow = true; g.add(b); }
  g.scale.setScalar(s); return g;
}
export function drop3D(s = 1, color = 0x4fa8e8) {
  const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI; const y = -Math.cos(a); const r = Math.sin(a) * (0.55 + 0.45 * (1 - (y + 1) / 2) ** 0.1) * (y > 0 ? 1 - y * 0.95 : 1); pts.push(new THREE.Vector2(Math.max(0.001, r * 0.6), y)); }
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), new THREE.MeshPhysicalMaterial({ color, roughness: 0.05, transmission: 0.0, clearcoat: 1, metalness: 0, opacity: 0.92, transparent: true }));
  m.scale.setScalar(s); m.castShadow = true; return m;
}
export function crystal3D(s = 1, color = 0xffffff, opacity = 0.55) {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshPhysicalMaterial({ color, roughness: 0.1, metalness: 0, clearcoat: 1, transparent: true, opacity, flatShading: true }));
  m.scale.setScalar(s); return m;
}
// partículas decorativas que siempre se mueven (cristales y burbujas)
export function floaters(scene, n = 26, seed = 7, spread = [-5, 5, -1, 9, -6, -1.5], colors = [C.teal, C.yel, 0xa8dcef]) {
  const r = seeded(seed), list = [];
  for (let i = 0; i < n; i++) {
    const col = colors[i % colors.length]; const m = i % 2 ? crystal3D(0.12 + r() * 0.22, col, 0.6) :
      new THREE.Mesh(new THREE.SphereGeometry(0.1 + r() * 0.18, 24, 16), new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.15, clearcoat: 1, transparent: true, opacity: 0.55 }));
    const p = { m, x: spread[0] + r() * (spread[1] - spread[0]), y: spread[2] + r() * (spread[3] - spread[2]), z: spread[4] + r() * (spread[5] - spread[4]), v: 0.3 + r() * 0.6, ph: r() * 6.28, rs: (r() - 0.5) * 2 };
    scene.add(m); list.push(p);
  }
  return t => { for (const p of list) { const h = 10; p.m.position.set(p.x + 0.3 * Math.sin(t * 0.8 + p.ph), ((p.y + t * p.v) % h) - 1, p.z); p.m.rotation.set(t * p.rs, t * p.rs * 0.7, 0); } };
}
