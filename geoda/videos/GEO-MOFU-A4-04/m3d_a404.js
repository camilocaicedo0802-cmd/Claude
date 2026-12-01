// A4-04 (Faceless / motion graphics · la cuenta) · escenas 3D. SIN precios de GEODA (Camilo, 1-dic): el espectador pone sus números.
import * as L from './lib.js';
import { canvasTex, fitText, card, pedestal, camRig, burstFX, snowFX, ring, gift, monthTile, popIn, flipIn } from './a305.js';
import { table, lcdTex, calculator, bill } from './a401.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp, seeded } = L;
const warm = ['#f4efe6', '#fbf8f2', '#efe4d2'], mint = ['#e6f5f1', '#ffffff', '#fff3d6'], xmas = ['#1d3b2f', '#2c5a45', '#f3e9d8'];
const COLS = [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6, 0x8fb3d6];
const bottle = (i, h = 0.9) => (i % 2 ? L.makeCan(h, COLS[i % 5], 'FRASCO') : L.makeRollon(h, COLS[i % 5], 'FRASCO'));

function tag(text) {   // etiqueta de precio colgante con texto (sin cifras: '$ ____')
  const g = new THREE.Group();
  const mk = s => canvasTex(512, 300, (c, W, H) => { c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(10, 10, W - 20, H - 20, 40); c.fill();
    c.fillStyle = '#14284b'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, s, W - 80, 150); c.fillText(s, W / 2, H / 2 + 8);
    c.fillStyle = '#d8dee6'; c.beginPath(); c.arc(60, 60, 22, 0, 7); c.fill(); });
  const body = new THREE.Mesh(new RoundedBoxGeometry(2.3, 1.35, 0.08, 4, 0.12), new THREE.MeshPhysicalMaterial({ color: C.yel, roughness: 0.35, clearcoat: 1 }));
  const face = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.28), new THREE.MeshBasicMaterial({ map: mk(text), transparent: true })); face.position.z = 0.045;
  g.add(body, face); g.traverse(o => o.castShadow = true); g.userData.face = face; g.userData.mk = mk; return g;
}
function bar(h, color) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(1.2, 1, 1.2, 4, 0.12), new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 1 }));
  m.castShadow = true; m.geometry.translate(0, 0.5, 0); return m;
}

export const S = {
  async ha(ctx, d) {   // calculadora gigante (contrapicado) cuyas teclas se presionan solas; el visor salta + − × ÷ = ?
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene, 9, 4.5); const calc = calculator(1.85); scene.add(calc);
    const texs = ['+', '−', '×', '÷', '=', '?'].map(s => lcdTex(s)); const r = seeded(404); const presses = Array.from({ length: 14 }, (_, i) => [0.05 + i * 0.17, Math.floor(r() * 16)]);
    const rig = camRig(ctx); const fx = burstFX(scene, 30, 41, [C.yel, C.teal, 0xffffff]); const upd = L.floaters(scene, 16, 44);
    return t => {
      calc.position.set(0, 1.95 - 2.2 * (1 - back(t / 0.45)), 0.4); calc.rotation.set(-0.35 + 0.05 * Math.sin(t * 3), 0.25 * Math.sin(t * 1.4), 0.04 * Math.sin(t * 5));
      calc.userData.disp.material.map = texs[Math.min(5, Math.floor(t / 0.42))];
      calc.userData.keys.forEach(k => k.position.z = 0.13); presses.forEach(([t0, i]) => { if (t > t0 && t < t0 + 0.1) calc.userData.keys[i].position.z = 0.07; });
      fx(t, 0.3, 0, 3.2, 1.2); upd(t);
      rig(t, { orb0: 0.35, orb: 0.06, drift: -0.05, push: 0.9, push0: 0.45, ty: 2.5, tx: 0, lift: 0.4, dist: 15.5, shake: [0.32, 0.12] });
    };
  },
  async hb(ctx, d) {   // un billete (genérico, sin denominación) se rompe en pedazos que salen volando alrededor de un frasco
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const b = bottle(0, 1.5); b.position.set(0, 0, 0.2); scene.add(b);
    const halves = [bill(), bill()]; halves.forEach((h, i) => { h.scale.set(2.2, 2.2, 1); scene.add(h); });
    const r = seeded(17); const bits = Array.from({ length: 22 }, () => { const m = bill(); m.scale.set(0.45 + r() * 0.3, 0.45 + r() * 0.3, 1); m.userData.v = [(r() - 0.5) * 7, 2 + r() * 4, (r() - 0.5) * 3, r() * 9]; scene.add(m); return m; });
    const rig = camRig(ctx); const tB = 0.75;
    return t => {
      const u = clamp((t - tB) / 1.2);
      halves.forEach((h, i) => { const s = i ? 1 : -1; h.position.set(s * (0.02 + 2.6 * easeOut(u)), 3.0 + 0.2 * Math.sin(t * 3) - 1.2 * u * u, 0.8); h.rotation.set(0.2 * Math.sin(t * 2), 0, s * (0.05 + 1.1 * easeOut(u))); });
      bits.forEach(m => { const [vx, vy, vz, vr] = m.userData.v; const k = Math.max(0, t - tB); m.visible = t > tB; m.position.set(vx * k, 3.0 + vy * k - 4.5 * k * k, 0.8 + vz * k); m.rotation.set(vr * k, vr * k * 0.7, vr * k * 0.3); });
      b.rotation.y = 0.4 * Math.sin(t * 1.6); b.position.y = 0.05 * Math.sin(t * 6);
      rig(t, { orb0: -0.3, orb: 0.08, drift: 0.04, push: 0.5, ty: 2.6, tx: 0, lift: 1.0, shake: [tB, 0.1] });
    };
  },
  async hc(ctx, d) {   // regalo de Navidad que se abre y salta una calculadora; nieve
    const { scene } = ctx; scene.background = L.gradientTexture(xmas); table(scene); const g = gift(1.25); g.position.set(0, 0, 0.3); scene.add(g);
    const calc = calculator(1.1); scene.add(calc); const tex = lcdTex('$ ?'); calc.userData.disp.material.map = tex; const snow = snowFX(scene, 140, 8); const rig = camRig(ctx); const fx = burstFX(scene, 34, 23, [C.yel, 0xffffff, C.red]);
    return t => {
      const o = clamp((t - 0.45) / 0.35); g.userData.lid.position.set(-2.4 * easeOut(o), 1.36 + 0.9 * Math.sin(Math.PI * o), 0.6 * easeOut(o)); g.userData.lid.rotation.z = 1.4 * easeOut(o);
      const p = back(clamp((t - 0.6) / 0.5)); calc.visible = t > 0.6; calc.position.set(0, 1.0 + 2.5 * p, 0.3); calc.rotation.set(-0.3, 0.5 * Math.sin(t * 2), 0.1 * Math.sin(t * 4)); calc.scale.setScalar(1.1 * Math.max(0.01, p));
      g.rotation.y = 0.2 * Math.sin(t * 1.5); fx(t, 0.65, 0, 2.6, 0.3); snow(t);
      rig(t, { orb0: 0.3, orb: 0.07, drift: -0.04, push: 0.5, ty: 2.7, tx: 0, lift: 1.1, shake: [0.5, 0.08] });
    };
  },
  async hd(ctx, d) {   // a la izquierda cae un frasco por mes (una fila que crece); a la derecha sube UNA sola piedra
    const { scene } = ctx; scene.background = L.gradientTexture(mint); table(scene, 9, 4); const bots = Array.from({ length: 12 }, (_, i) => { const b = bottle(i, 0.75); b.position.set(-2.15 + (i % 4) * 0.5, Math.floor(i / 4) * 1.0, -0.2 + Math.floor(i / 4) * 0.15); scene.add(b); return b; });
    const ped = pedestal(C.teal, '1 AÑO'); ped.position.set(1.0, 0, 0.4); scene.add(ped); const geo = await L.makeGeoda(2.1); geo.position.set(1.0, 0.56, 0.4); scene.add(geo);
    const rg = ring(scene, C.teal); const rig = camRig(ctx); const step = Math.max(0.12, (d - 1.0) / 12);
    return t => {
      bots.forEach((b, i) => { const t0 = 0.1 + i * step; const u = clamp((t - t0) / 0.22); b.visible = t >= t0; b.position.y = Math.floor(i / 4) * 1.0 + 3 * (1 - u) ** 2; b.rotation.z = (1 - u) * 0.8; });
      const s = back(clamp((t - 0.25) / 0.6)); geo.scale.setScalar(Math.max(1e-3, s)); ped.scale.setScalar(Math.max(1e-3, s)); geo.rotation.y = -0.3 + 0.3 * Math.sin(t * 1.3);
      const w = clamp((t - 0.8) / 0.7); rg.visible = w > 0 && w < 1; rg.position.set(1.0, 1.6, 0.4); rg.rotation.x = Math.PI / 2; rg.scale.setScalar(0.5 + 2.2 * w); rg.material.opacity = 1 - w;
      rig(t, { orb0: 0.05, orb: 0.03, drift: 0.0, push: 0.3, ty: 1.9, tx: -0.45, lift: 1.0, dist: 13.5 });
    };
  },
  async b1(ctx, d) {   // la calculadora se enciende: visor apagado -> 0 -> 'HAZ LA CUENTA' y las teclas se iluminan en ola
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const calc = calculator(1.6); scene.add(calc);
    const off = lcdTex('', false), t0 = lcdTex('0'), t1 = lcdTex('$ ?'); const rig = camRig(ctx); const fx = burstFX(scene, 24, 61, [C.teal, 0xffffff, C.yel]);
    const glow = new THREE.MeshPhysicalMaterial({ color: 0xbfe6ff, emissive: 0x5fb8ff, emissiveIntensity: 0.8, roughness: 0.4 }), km = calc.userData.keys.map(k => k.material);
    return t => {
      calc.position.set(0, 1.9, 0.3); calc.rotation.set(-0.45 + 0.04 * Math.sin(t * 2), -0.25 + 0.3 * ease(t / d), 0);
      calc.userData.disp.material.map = t < 0.45 ? off : t < 1.0 ? t0 : t1;
      calc.userData.keys.forEach((k, i) => { const on = t > 0.45 + i * 0.05 && t < 0.45 + i * 0.05 + 0.25; k.material = on ? glow : km[i]; k.position.z = on ? 0.09 : 0.13; });
      fx(t, 0.5, 0, 2.6, 0.6); rig(t, { orb0: -0.3, orb: 0.07, drift: 0.05, push: 0.55, ty: 2.6, tx: 0, lift: 1.2 });
    };
  },
  async b2(ctx, d) {   // tu desodorante con su etiqueta '$ ____' (el cursor parpadea: pon tu número)
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const b = bottle(3, 2.0); b.position.set(-1.25, 0, 0.2); scene.add(b);
    const tg = tag('$ ____'); scene.add(tg); const texA = tg.userData.mk('$ ____'), texB = tg.userData.mk('$ ____|'); const rig = camRig(ctx);
    const str = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.2, 6), new THREE.MeshBasicMaterial({ color: 0x8a8f96 })); scene.add(str);
    return t => {
      const s = back(clamp((t - 0.25) / 0.5)); tg.scale.setScalar(Math.max(1e-3, s)); tg.position.set(0.55, 2.5 + 0.08 * Math.sin(t * 2.4), 0.6); tg.rotation.set(0, -0.3 + 0.15 * Math.sin(t * 1.7), 0.12 * Math.sin(t * 2.1));
      tg.userData.face.material.map = Math.floor(t * 2.5) % 2 ? texB : texA; str.position.set(-0.45, 2.85, 0.4); str.rotation.z = 1.0; str.visible = s > 0.5;
      b.rotation.y = 0.5 * Math.sin(t * 1.2); rig(t, { orb0: 0.25, orb: 0.07, drift: -0.03, push: 0.5, ty: 2.3, tx: -0.2, lift: 1.1, dist: 13.0 });
    };
  },
  async b3(ctx, d) {   // '× ___ al año': el × 3D cae, la casilla parpadea y 12 meses giran en fila
    const { scene } = ctx; scene.background = L.gradientTexture(mint); const x = L.text3D('×', 1.2, C.navy); scene.add(x);
    const box = tag('___'); scene.add(box); const ta = box.userData.mk('___'), tb = box.userData.mk('_?_');
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); M.forEach((m, i) => { m.position.set(-2.55 + (i % 6) * 1.02, 0.3 - Math.floor(i / 6) * 0.62, 0.6); scene.add(m); });
    const rig = camRig(ctx);
    return t => {
      x.position.set(-1.15, 2.9 + 2.5 * (1 - back(clamp(t / 0.35))), 0.5); x.rotation.y = 0.4 * Math.sin(t * 3);
      popIn(box, t, 0.2, 0.3, 1); box.position.set(0.95, 2.9 + 0.06 * Math.sin(t * 4), 0.5); box.scale.multiplyScalar(0.8); box.userData.face.material.map = Math.floor(t * 3) % 2 ? tb : ta;
      M.forEach((m, i) => { flipIn(m, t, 0.15 + i * 0.06, 0.3); m.userData.set(t > 0.25 + i * 0.06); });
      rig(t, { orb0: -0.15, orb: 0.05, drift: 0.03, push: 0.5, ty: 2.0, tx: -0.1, lift: 0.9, dist: 13.5 });
    };
  },
  async b4(ctx, d) {   // '= ?': un signo de pregunta gigante sale de la pila de frascos del año
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene, 9, 4); const r = seeded(88);
    const bots = Array.from({ length: 12 }, (_, i) => { const b = bottle(i, 0.8); b.position.set((r() - 0.5) * 3.6, 0, (r() - 0.5) * 1.6); b.rotation.set(Math.PI / 2, r() * 6, 0); b.position.y = 0.25 + Math.floor(i / 5) * 0.35; scene.add(b); return b; });
    const eq = L.text3D('=', 1.2, C.navy), q = L.text3D('?', 2.2, C.red); scene.add(eq, q); const fx = burstFX(scene, 30, 33, [C.red, C.yel, 0xffffff]); const rig = camRig(ctx);
    return t => {
      popIn(eq, t, 0.05, 0.3); eq.position.set(-1.4, 2.8, 0.6); const s = back(clamp((t - 0.25) / 0.45)); q.scale.setScalar(Math.max(1e-3, s)); q.position.set(0.8, 1.0 + 2.0 * s, 0.6); q.rotation.y = 0.5 * Math.sin(t * 2.5);
      bots.forEach((b, i) => { b.position.y = (0.25 + Math.floor(i / 5) * 0.35) + 0.4 * Math.max(0, Math.sin((t - 0.25) * 12 + i)) * clamp(1 - (t - 0.25) * 2); });
      fx(t, 0.4, 0.8, 2.6, 0.6); rig(t, { orb0: 0.3, orb: 0.07, drift: -0.05, push: 0.5, ty: 2.4, tx: -0.1, lift: 1.1, shake: [0.32, 0.1] });
    };
  },
  async b5(ctx, d) {   // ahora GEODA: una sola piedra para todo el año (sube al pedestal con cristales y luz)
    const { scene } = ctx; scene.background = L.gradientTexture(mint); const ped = pedestal(C.teal, '1 AÑO'); scene.add(ped); const g = await L.makeGeoda(2.6); g.position.y = 0.56; scene.add(g);
    const r = seeded(5); const cr = Array.from({ length: 9 }, (_, i) => { const c = L.crystal3D(0.35 + r() * 0.2); scene.add(c); c.userData.a = i / 9 * Math.PI * 2; c.userData.h = 0.8 + r() * 2.6; return c; });
    const rg = ring(scene, C.teal); const fx = burstFX(scene, 36, 9, [C.teal, C.yel, 0xffffff]); const upd = L.floaters(scene, 16, 21); const rig = camRig(ctx);
    return t => {
      const s = back(clamp(t / 0.5)); g.position.y = 0.56 - 3 * (1 - s); g.rotation.y = -0.35 + 0.35 * Math.sin(t * 1.1); ped.scale.setScalar(Math.max(1e-3, back(clamp(t / 0.35))));
      cr.forEach(c => { const a = c.userData.a + t * 1.4; c.position.set(Math.sin(a) * 1.9, c.userData.h + 0.15 * Math.sin(t * 3 + a), Math.cos(a) * 1.9); c.rotation.set(t, t * 1.3, 0); c.visible = t > 0.35; });
      const w = clamp((t - 0.5) / 0.7); rg.visible = w > 0 && w < 1; rg.position.set(0, 1.8, 0); rg.rotation.x = Math.PI / 2; rg.scale.setScalar(0.6 + 2.4 * w); rg.material.opacity = 1 - w;
      fx(t, 0.55, 0, 3.0, 0.4); upd(t); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.35, ty: 2.7, tx: 0, lift: 1.0 });
    };
  },
  async b6(ctx, d) {   // '÷ 12': la piedra al centro y un anillo de 12 meses que se va marcando (sin cifras de precio)
    const { scene } = ctx; scene.background = L.gradientTexture(mint); const ped = pedestal(C.teal); scene.add(ped); const g = await L.makeGeoda(2.4); g.position.y = 0.56; scene.add(g);
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); const rg = new THREE.Group(); rg.position.y = 3.5; scene.add(rg);
    M.forEach((m, i) => { const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 1.6, 0, Math.cos(a) * 1.6); m.rotation.y = a; rg.add(m); }); rg.rotation.x = 0.28;
    const dv = L.text3D('÷ 12', 0.75, C.navy); scene.add(dv); const fx = burstFX(scene, 34, 14, [C.green, C.yel, 0xffffff]); const rig = camRig(ctx);
    return t => {
      rg.rotation.y = -t * 1.4; const n = Math.floor(clamp((t - 0.3) / (d - 0.7)) * 12 + 1e-6); M.forEach((m, i) => m.userData.set(i < n)); rg.scale.setScalar(Math.max(1e-3, back(t / 0.4)));
      popIn(dv, t, 0.2, 0.35); dv.position.set(0, 5.0 + 0.08 * Math.sin(t * 3), 0.6); dv.rotation.y = 0.3 * Math.sin(t * 1.5); g.rotation.y = 0.35 * Math.sin(t * 1.1);
      fx(t, d - 0.45, 0, 3.6, 0.4); rig(t, { orb0: 0.3, orb: 0.1, drift: 0.05, push: 0.35, tx: 0, ty: 3.0 });
    };
  },
  async b7(ctx, d) {   // paga 2, lleva 3: tres GEODA caen en tres pedestales; la tercera llega con moño de regalo
    const { scene } = ctx; scene.background = L.gradientTexture(['#fff3d6', '#ffffff', '#e6f5f1']); const xs = [-1.45, 0, 1.45];
    const peds = xs.map((x, i) => { const p = pedestal(i === 2 ? C.red : C.teal); p.position.set(x, 0, 0); p.scale.setScalar(0.72); scene.add(p); return p; });
    const gs = await Promise.all(xs.map(() => L.makeGeoda(1.7))); gs.forEach((g, i) => { g.position.set(xs[i], 0.41, 0); scene.add(g); });
    const bow = gift(0.35); scene.add(bow); const fx = burstFX(scene, 40, 77, [C.yel, C.red, C.teal, 0xffffff]); const upd = L.floaters(scene, 14, 31); const rig = camRig(ctx);
    return t => {
      gs.forEach((g, i) => { const t0 = 0.15 + i * 0.38; const u = clamp((t - t0) / 0.4); g.visible = t >= t0; g.position.y = 0.41 + 4 * (1 - easeOut(u)) * (1 - u); g.rotation.y = -0.3 + 0.3 * Math.sin(t * 1.4 + i); });
      popIn(bow, t, 1.15, 0.35, 0.35); bow.position.set(xs[2] + 0.45, 1.85 + 0.06 * Math.sin(t * 4), 0.5); bow.rotation.y = 0.4 * Math.sin(t * 2);
      fx(t, 1.2, xs[2], 2.4, 0.4); upd(t); rig(t, { orb0: -0.2, orb: 0.06, drift: 0.03, push: 0.4, ty: 2.0, tx: 0, lift: 1.1, dist: 14.5, shake: [1.15, 0.08] });
    };
  },
  async b8(ctx, d) {   // compara: dos barras suben, la de los frascos (alta, con un frasco arriba) y la de la piedra (baja, con la GEODA)
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene, 7, 3.5); const bl = bar(1, C.red), br = bar(1, C.teal); bl.position.set(-1.2, 0, 0); br.position.set(1.2, 0, 0); scene.add(bl, br);
    const b = bottle(1, 0.9); scene.add(b); const g = await L.makeGeoda(1.1); scene.add(g); const rig = camRig(ctx);
    return t => {
      const hl = 0.05 + 2.6 * easeOut(clamp((t - 0.1) / 0.8)), hr = 0.05 + 0.8 * easeOut(clamp((t - 0.25) / 0.6)); bl.scale.y = hl; br.scale.y = hr;
      b.position.set(-1.2, hl, 0); g.position.set(1.2, hr, 0); b.rotation.y = 0.5 * Math.sin(t * 2); g.rotation.y = -0.3 + 0.3 * Math.sin(t * 1.5);
      rig(t, { orb0: 0.25, orb: 0.07, drift: -0.04, push: 0.45, ty: 2.0, tx: 0, lift: 1.0, dist: 12.5 });
    };
  },
  async k7bg(ctx, d) {   // fondo del cierre (cámara QUIETA para componer la GEODA real a la derecha): frascos que se tachan uno a uno
    const { scene, camera } = ctx; scene.background = L.gradientTexture(mint); const ped = pedestal(C.teal); ped.position.set(0.75, 0, 0.3); ped.scale.setScalar(0.95); scene.add(ped);
    const bots = [], xs = []; for (let i = 0; i < 6; i++) { const b = bottle(i, 0.95); b.position.set(-1.95 + (i % 3) * 0.58, Math.floor(i / 3) * 1.25, -0.3 - Math.floor(i / 3) * 0.2); scene.add(b); bots.push(b); const x = L.cross3D(0.2); scene.add(x); xs.push(x); }
    const upd = L.floaters(scene, 14, 72);
    return t => {
      bots.forEach((b, i) => { b.rotation.y = 0.2 * Math.sin(t * 2 + i); const x = xs[i]; popIn(x, t, 0.4 + i * 0.3, 0.25, 0.2); x.position.set(b.position.x, b.position.y + 0.55, b.position.z + 0.45); x.rotation.y = 0.3 * Math.sin(t * 3 + i); });
      upd(t); camera.position.set(-0.3, 3.3, 12.4); camera.lookAt(-0.3, 2.3, 0);
    };
  },
};
