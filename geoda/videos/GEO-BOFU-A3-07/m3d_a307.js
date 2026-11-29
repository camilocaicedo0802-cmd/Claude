// A3-07 (UGC BOFU) · insertos 3D: hook A (tres piedras caen y los frascos salen volando), hook D (contador de frascos),
// B1b (una para mí / esposo / hija), B4 (sello 14 días), K4 (estante que se vacía). Acción de ~600 px hacia abajo.
import * as L from './lib.js';
import { canvasTex, fitText, pedestal, camRig, burstFX, flash, ring, popIn } from './a305.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp, seeded } = L;

function table(scene, w = 7, d = 3.5, color = 0xc9935f) {
  const tex = canvasTex(512, 256, (c, W, H) => { c.fillStyle = '#c9935f'; c.fillRect(0, 0, W, H); for (let i = 0; i < 40; i++) { c.strokeStyle = `rgba(120,70,30,${0.08 + 0.1 * Math.random()})`; c.lineWidth = 2 + Math.random() * 3; c.beginPath(); const y = Math.random() * H; c.moveTo(0, y); c.bezierCurveTo(W * 0.3, y + 8, W * 0.6, y - 8, W, y + 4); c.stroke(); } });
  const top = new THREE.Mesh(new RoundedBoxGeometry(w, 0.18, d, 4, 0.05), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55 }));
  top.position.y = -0.09; top.receiveShadow = true; scene.add(top); return top;
}
const warm = ['#f6ede2', '#fbf6ef', '#f3e3cf'];
const wait = (t, t0) => Math.max(0, t - t0);

export const S = {
  async ha(ctx, d) {   // tres GEODA caen en cámara lenta sobre la mesa y los frascos genéricos salen volando
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene);
    const G3 = []; for (let i = 0; i < 3; i++) { const g = await L.makeGeoda(1.9); scene.add(g); G3.push(g); }
    const bots = [L.makeRollon(1.6, 0xd9c6ef), L.makeCan(1.8), L.makeRollon(1.5, 0xbfe8d9, 'FRASCO'), L.makeCan(1.6, 0xf2b8c6, 'FRASCO')];
    const bx = [-1.6, -0.55, 0.55, 1.55]; bots.forEach((b, i) => { b.position.set(bx[i], 0, -0.4); scene.add(b); });
    const fx = burstFX(scene, 40, 21); const rig = camRig(ctx); const xs = [-1.05, 0, 1.05];
    const dirs = [[-6, 3.5, 1, 9], [-3, 5, -2, -7], [4, 4.5, -1, 8], [6.5, 3, 1.5, -10]];
    return t => {
      const slow = t < 1.2 ? t * 0.55 : 0.66 + (t - 1.2) * 1.0;   // cámara lenta al principio
      G3.forEach((g, i) => { const t0 = 0.1 + i * 0.12; const u = clamp((slow - t0) / 0.5); g.position.set(xs[i], 2.3 * (1 - u * u) + (u >= 1 ? 0.12 * Math.abs(Math.sin((slow - t0 - 0.5) * 9)) * Math.exp(-(slow - t0 - 0.5) * 5) : 0), 0.3);
        g.rotation.set(0, -0.25 + 0.25 * i + 0.25 * Math.sin(t * 1.4), (1 - u) * (i - 1) * 0.6); });
      const hit = 0.42; bots.forEach((b, i) => { const w = wait(slow, hit + i * 0.03); const [vx, vy, vz, sp] = dirs[i];
        b.position.set(bx[i] + vx * w, vy * w - 9 * w * w + (w > 0 ? 0 : 0), -0.4 + vz * w); b.rotation.set(sp * w * 0.4, sp * w * 0.3, sp * w); b.visible = b.position.y > -3; });
      fx(slow, hit, 0, 0.8, 0.4);
      rig(t, { orb0: -0.25, inT: 0.3, orb: 0.1, drift: 0.04, push: 0.35, ty: 2.5, tx: 0, lift: 1.0, shake: [hit / 0.55, 0.15] });
    };
  },
  async hd(ctx, d) {   // los frascos caen uno a uno en una pila y un contador 3D sube: ¿cuántos compraste este año?
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene);
    const N = 12, r = seeded(31); const pile = [];
    for (let i = 0; i < N; i++) { const b = i % 3 === 0 ? L.makeCan(1.1, [0x8fb3d6, 0xf2b8c6, 0xbfe8d9][i % 3], 'FRASCO') : L.makeRollon(1.0, [0xd9c6ef, 0xf6d98a, 0xbfe8d9][i % 3], 'FRASCO');
      const row = Math.floor(i / 4), col = i % 4; b.userData.p = [(col - 1.5) * 0.62 + (row % 2) * 0.3 - 0.15, row * 1.05, (r() - 0.5) * 0.3]; b.userData.rz = (r() - 0.5) * 0.3; scene.add(b); pile.push(b); }
    const nums = []; for (let i = 1; i <= N; i++) { const m = L.text3D(String(i), 0.75, C.red, null, 0x7a1010); m.visible = false; scene.add(m); nums.push(m); }
    const rig = camRig(ctx); const step = (d - 0.5) / N;
    return t => {
      let n = 0; pile.forEach((b, i) => { const t0 = 0.1 + i * step; const u = clamp((t - t0) / 0.28); const [x, y, z] = b.userData.p; b.visible = t >= t0; if (u > 0) n = i + 1;
        b.position.set(x, y + 4 * (1 - u) ** 2, z); b.rotation.z = b.userData.rz + (1 - u) * 1.2; });
      nums.forEach((m, i) => { m.visible = i === n - 1; if (m.visible) { const t0 = 0.1 + i * step; const s = back(clamp((t - t0) / 0.2)); m.scale.setScalar(Math.max(1e-3, s)); m.position.set(1.05, 3.2, 0.6); m.rotation.y = -0.3 + 0.15 * Math.sin(t * 3); } });
      rig(t, { orb0: 0.25, orb: 0.08, drift: -0.04, push: 0.3, ty: 2.55, tx: 0.2, lift: 0.8 });
    };
  },
  async b1b(ctx, d) {   // una para mí, una para mi esposo y otra para mi hija: tres GEODA caen en tres pedestales con nombre
    const { scene } = ctx; scene.background = L.gradientTexture(warm);
    const labels = ['PARA MÍ', 'ESPOSO', 'HIJA'], cols = [C.teal, 0x2f6fb8, 0xe07a9a], xs = [-1.25, 0, 1.25];
    const peds = labels.map((l, i) => { const p = pedestal(cols[i], l); p.scale.setScalar(0.72); p.position.x = xs[i]; scene.add(p); return p; });
    const G3 = []; for (let i = 0; i < 3; i++) { const g = await L.makeGeoda(1.75); scene.add(g); G3.push(g); }
    const fx = [0, 1, 2].map(i => burstFX(scene, 18, 40 + i, [cols[i], C.yel, 0xffffff])); const rig = camRig(ctx);
    const T0 = [0.1, 0.95, 2.0];
    return t => {
      G3.forEach((g, i) => { const u = clamp((t - T0[i]) / 0.35); g.visible = t >= T0[i]; g.position.set(xs[i], 0.4 + 4.5 * (1 - u) ** 2 + (u >= 1 ? 0.1 * Math.abs(Math.sin((t - T0[i] - 0.35) * 10)) * Math.exp(-(t - T0[i] - 0.35) * 5) : 0), 0);
        g.rotation.y = -0.2 + 0.3 * Math.sin(t * 1.5 + i); fx[i](t, T0[i] + 0.35, xs[i], 0.6, 0.4); });
      peds.forEach((p, i) => { p.position.y = t > T0[i] + 0.3 && t < T0[i] + 0.5 ? -0.06 : 0; });
      rig(t, { orb0: -0.3, orb: 0.08, drift: 0.04, push: 0.35, ty: 2.45, tx: 0, lift: 0.9 });
    };
  },
  async b4(ctx, d) {   // sello 3D de 14 días que gira y se clava junto a la GEODA real
    const { scene } = ctx; const ped = pedestal(C.teal); ped.position.x = 0.85; scene.add(ped); const g = await L.makeGeoda(2.3); g.position.set(0.85, 0.56, 0); scene.add(g);
    const seal = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.24, 64), new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.3, clearcoat: 1 }));
    disc.rotation.x = Math.PI / 2; seal.add(disc); const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 16, 64), new THREE.MeshPhysicalMaterial({ color: C.yel, metalness: 0.4, roughness: 0.25, clearcoat: 1 })); seal.add(rim);
    const n = L.text3D('14', 0.62, 0xffffff, 0.16, 0x0d6f6a); n.position.set(0, 0.12, 0.14); seal.add(n);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 0.42), new THREE.MeshBasicMaterial({ map: canvasTex(512, 144, (c, W, H) => { c.fillStyle = '#ffd23f'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, 'DÍAS DE GARANTÍA', W - 24, 70); c.fillText('DÍAS DE GARANTÍA', W / 2, H / 2 + 3); }), transparent: true }));
    face.position.set(0, -0.48, 0.14); seal.add(face); seal.traverse(o => o.castShadow = true); seal.position.set(-0.62, 2.4, 0.6); scene.add(seal);
    const fx = burstFX(scene, 34, 51, [C.yel, C.teal, 0xffffff]); const rig = camRig(ctx);
    return t => {
      const u = clamp((t - 0.05) / 0.45); seal.scale.setScalar(Math.max(1e-3, 0.35 + 0.65 * back(u))); seal.rotation.set(0.2 * Math.sin(t * 2), (1 - easeOut(u)) * Math.PI * 2 + 0.3 * Math.sin(t * 1.6), 0.08 * Math.sin(t * 2.5));
      seal.position.y = 2.4 + 0.08 * Math.sin(t * 2.2); fx(t, 0.45, -0.62, 2.4, 0.8); g.rotation.y = 0.3 * Math.sin(t * 1.2);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.35, ty: 2.5, tx: -0.1, lift: 0.7 });
    };
  },
  async k4(ctx, d) {   // estante de GEODA que se va vaciando (se las llevan una a una); quedan pocas
    const { scene } = ctx; scene.background = L.gradientTexture(['#eaf4f2', '#ffffff', '#f6efe4']);
    const wood = new THREE.MeshPhysicalMaterial({ color: 0xd2a679, roughness: 0.5, clearcoat: 0.4 });
    [0.0, 1.75].forEach(y => { const s = new THREE.Mesh(new RoundedBoxGeometry(4.2, 0.14, 1.1, 4, 0.04), wood); s.position.set(-0.1, y, 0); s.castShadow = s.receiveShadow = true; scene.add(s); });
    const back_ = new THREE.Mesh(new THREE.BoxGeometry(4.2, 3.6, 0.08), new THREE.MeshStandardMaterial({ color: 0xf3ece2, roughness: 0.9 })); back_.position.set(-0.1, 1.6, -0.58); back_.receiveShadow = true; scene.add(back_);
    const items = []; const r = seeded(77);
    for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) { const g = await L.makeGeoda(1.3); g.position.set(-1.85 + i * 0.7, row * 1.75 + 0.07, 0.05); g.rotation.y = (r() - 0.5) * 0.4; scene.add(g); items.push(g); }
    const keep = new Set([3, 8, 10]); const order = items.map((_, i) => i).filter(i => !keep.has(i)).sort(() => r() - 0.5);
    const rig = camRig(ctx); const step = (d - 0.8) / order.length;
    return t => {
      order.forEach((idx, k) => { const g = items[idx]; const t0 = 0.25 + k * step; const u = clamp((t - t0) / 0.35); const y0 = Math.floor(idx / 6) * 1.75 + 0.07;
        g.visible = u < 1; g.position.y = y0 + 1.8 * easeOut(u); g.position.z = 0.05 + 2.5 * u * u; g.scale.setScalar(Math.max(1e-3, 1 - 0.6 * u)); });
      [...keep].forEach((idx, k) => { items[idx].rotation.y = 0.3 * Math.sin(t * 1.5 + k); });
      rig(t, { orb0: 0.25, orb: 0.06, drift: -0.03, push: 0.45, ty: 2.4, tx: -0.1, lift: 0.6, dist: 12.6 });
    };
  },
};
