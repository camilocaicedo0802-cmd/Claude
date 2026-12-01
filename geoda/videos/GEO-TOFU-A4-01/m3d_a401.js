// A4-01 (Duración / báscula) · escenas 3D. La báscula NUNCA muestra gramos (no hay cifras reales): el visor dice 'DÍA 1' / 'DÍA 30'.
import * as L from './lib.js';
import { canvasTex, fitText, card, pedestal, camRig, inst, setInst, burstFX, snowFX, ring, gift, monthTile, popIn, flipIn } from './a305.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp, seeded } = L;
const warm = ['#f4efe6', '#fbf8f2', '#efe4d2'];

function table(scene, w = 7.5, d = 3.6) {
  const tex = canvasTex(512, 256, (c, W, H) => { c.fillStyle = '#d8d3cc'; c.fillRect(0, 0, W, H); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(90,90,90,${0.05 + 0.08 * Math.random()})`; c.fillRect(Math.random() * W, Math.random() * H, 2, 2); } });
  const top = new THREE.Mesh(new RoundedBoxGeometry(w, 0.18, d, 4, 0.05), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, metalness: 0.05 }));
  top.position.y = -0.09; top.receiveShadow = true; scene.add(top); return top;
}
function lcdTex(text, on = true) {
  return canvasTex(512, 160, (c, W, H) => { c.fillStyle = on ? '#bfe6ff' : '#5c6b78'; c.fillRect(0, 0, W, H); c.fillStyle = on ? '#0d2a44' : '#3a4650';
    c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, text, W - 40, 104); c.fillText(text, W / 2, H / 2 + 4); });
}
function scale(s = 1) {   // báscula de cocina: base, plato de acero y visor
  const g = new THREE.Group();
  const base = new THREE.Mesh(new RoundedBoxGeometry(2.4, 0.28, 2.4, 6, 0.12), new THREE.MeshPhysicalMaterial({ color: 0x2f343b, roughness: 0.35, clearcoat: 0.8 })); base.position.y = 0.14; g.add(base);
  const plate = new THREE.Mesh(new RoundedBoxGeometry(2.1, 0.06, 2.1, 6, 0.03), new THREE.MeshPhysicalMaterial({ color: 0xd6dbe0, metalness: 0.85, roughness: 0.22 })); plate.position.y = 0.31; g.add(plate);
  const lcd = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.3), new THREE.MeshBasicMaterial({ map: lcdTex('- - -', false) })); lcd.position.set(0, 0.15, 1.205); g.add(lcd);
  g.traverse(o => { o.castShadow = true; o.receiveShadow = true; }); g.scale.setScalar(s); g.userData.lcd = lcd; g.userData.top = 0.34 * s; return g;
}
function calculator(s = 1) {
  const g = new THREE.Group(); const body = new THREE.Mesh(new RoundedBoxGeometry(1.6, 2.3, 0.22, 6, 0.12), new THREE.MeshPhysicalMaterial({ color: 0x3a4250, roughness: 0.35, clearcoat: 1 })); g.add(body);
  const disp = new THREE.Mesh(new THREE.PlaneGeometry(1.36, 0.5), new THREE.MeshBasicMaterial({ map: lcdTex('$') })); disp.position.set(0, 0.78, 0.115); g.add(disp);
  const keys = []; const km = new THREE.MeshPhysicalMaterial({ color: 0xeef1f4, roughness: 0.4, clearcoat: 0.6 }), ko = new THREE.MeshPhysicalMaterial({ color: 0xf2a33a, roughness: 0.4, clearcoat: 0.6 });
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) { const k = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.28, 0.1, 3, 0.05), c === 3 ? ko : km); k.position.set(-0.51 + c * 0.34, 0.25 - r * 0.34, 0.13); g.add(k); keys.push(k); }
  g.traverse(o => o.castShadow = true); g.scale.setScalar(s); g.userData.disp = disp; g.userData.keys = keys; return g;
}
function bill() {
  const tex = canvasTex(256, 128, (c, W, H) => { c.fillStyle = '#7cc47f'; c.fillRect(0, 0, W, H); c.strokeStyle = '#3f8f47'; c.lineWidth = 8; c.strokeRect(8, 8, W - 16, H - 16); c.fillStyle = '#2f6f36'; c.font = '900 84px GeodaFont'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('$', W / 2, H / 2 + 4); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.45), new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.8 })); m.castShadow = true; return m;
}
function wallet() {
  const g = new THREE.Group(); const lea = new THREE.MeshPhysicalMaterial({ color: 0x6b4226, roughness: 0.55, clearcoat: 0.3 });
  const bottom = new THREE.Mesh(new RoundedBoxGeometry(2.0, 0.16, 1.3, 4, 0.06), lea); bottom.position.y = 0.08; g.add(bottom);
  const lid = new THREE.Group(); const lm = new THREE.Mesh(new RoundedBoxGeometry(2.0, 0.1, 1.3, 4, 0.05), lea); lm.position.z = -0.65; lid.add(lm); lid.position.set(0, 0.16, -0.65); g.add(lid);
  const inner = new THREE.Mesh(new RoundedBoxGeometry(1.84, 0.03, 1.16, 2, 0.01), new THREE.MeshStandardMaterial({ color: 0x8a5a36, roughness: 0.8 })); inner.position.y = 0.165; g.add(inner);
  const stack = new THREE.Mesh(new RoundedBoxGeometry(1.5, 0.14, 0.8, 2, 0.02), new THREE.MeshStandardMaterial({ color: 0x7cc47f, roughness: 0.7 })); stack.position.set(0, 0.24, 0.05); g.add(stack); g.userData.stack = stack;
  const clasp = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.06, 20), new THREE.MeshPhysicalMaterial({ color: 0xd9b24a, metalness: 0.8, roughness: 0.25 })); clasp.rotation.x = Math.PI / 2; clasp.position.set(0, 0.1, 0.66); g.add(clasp);
  g.traverse(o => o.castShadow = true); g.userData.lid = lid; return g;
}
function calPage(n, color = C.red) {
  return canvasTex(256, 300, (c, W, H) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#' + color.toString(16).padStart(6, '0'); c.fillRect(0, 0, W, 70);
    c.fillStyle = '#ffffff'; c.font = '900 44px GeodaFont'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('DÍA', W / 2, 38);
    c.fillStyle = '#14284b'; c.font = '900 150px GeodaFont'; c.fillText(String(n), W / 2, 190); });
}
function calendar(s = 1) {
  const g = new THREE.Group(); const body = new THREE.Mesh(new RoundedBoxGeometry(1.3, 1.5, 0.12, 4, 0.06), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.5 })); g.add(body);
  const page = new THREE.Mesh(new THREE.PlaneGeometry(1.22, 1.42), new THREE.MeshBasicMaterial({ map: calPage(1) })); page.position.z = 0.065; g.add(page);
  const pages = {}; g.userData.set = n => { if (!pages[n]) pages[n] = calPage(n); page.material.map = pages[n]; page.material.needsUpdate = true; };
  g.traverse(o => o.castShadow = true); g.scale.setScalar(s); return g;
}

export const S = {
  async ha(ctx, d) {   // una montaña de frascos vacíos cae sobre la mesa y salta una calculadora con '$'
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene);
    const N = 16, r = seeded(11), bots = [];
    for (let i = 0; i < N; i++) { const b = i % 3 === 0 ? L.makeCan(1.0, [0x8fb3d6, 0xf2b8c6, 0xbfe8d9][i % 3], 'FRASCO') : L.makeRollon(0.95, [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6][i % 4], 'FRASCO');
      b.userData.p = [(r() - 0.5) * 3.6, (r() - 0.5) * 1.4, r() * 0.6, (r() - 0.5) * 2, 0.15 * i + r() * 0.1]; scene.add(b); bots.push(b); }
    const calc = calculator(0.9); scene.add(calc); const fx = burstFX(scene, 30, 12, [C.yel, 0x7cc47f, 0xffffff]); const rig = camRig(ctx);
    return t => {
      bots.forEach((b, i) => { const [x, z, rz, ry, t0] = b.userData.p; const ts = t0 * 0.6 - 0.25; const u = clamp((t - ts) / 0.35); b.visible = t >= ts; b.position.set(x, 3.2 * (1 - u) ** 2 + (i > 9 ? 0.35 : 0), z); b.rotation.set(0, ry + (1 - u) * 2, rz * (u >= 1 ? 1 : 1) + Math.PI / 2 * (i % 2) * u); });
      const cu = clamp((t - 1.4) / 0.4); calc.visible = t > 1.4; calc.position.set(0.9, 2.2 + 0.6 * back(cu) + 0.06 * Math.sin(t * 3), 1.2); calc.rotation.set(-0.15, -0.35 + 0.15 * Math.sin(t * 1.5), 0.08); calc.scale.setScalar(Math.max(1e-3, 0.9 * back(cu)));
      fx(t, 1.45, 0.9, 2.6, 1.3); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.4, ty: 2.6, tx: 0, lift: 1.0 });
    };
  },
  async hb(ctx, d) {   // la billetera se abre y los billetes salen volando
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const w = wallet(); w.position.set(0, 0, 0.6); w.scale.setScalar(1.3); w.rotation.x = 0.0; scene.add(w);
    const N = 18, r = seeded(21), B = []; for (let i = 0; i < N; i++) { const b = bill(); b.userData.v = [(r() - 0.5) * 3.2, 2.5 + r() * 2.5, (r() - 0.2) * 1.5, r() * 6, r() * 0.9]; scene.add(b); B.push(b); }
    const rig = camRig(ctx);
    return t => {
      const lu = easeOut(clamp((t - 0.1) / 0.35)); w.userData.lid.rotation.x = -1.75 * lu; w.userData.stack.scale.y = Math.max(0.2, 1 - 0.8 * clamp((t - 0.4) / 1.6));
      B.forEach(b => { const [vx, vy, vz, sp, t0] = b.userData.v; const u = Math.max(0, t - 0.35 - t0 * 0.7); b.visible = u > 0; b.position.set(vx * u, 0.4 + vy * u - 1.6 * u * u + 0.2 * Math.sin(u * 6 + sp), 0.4 + vz * u); b.rotation.set(sp * u * 1.5, sp * u, Math.sin(u * 5 + sp) * 0.8); });
      rig(t, { orb0: 0.3, orb: 0.1, drift: -0.05, push: 0.5, ty: 2.4, tx: 0, lift: 1.2, shake: [0.35, 0.12] });
    };
  },
  async hc(ctx, d) {   // regalo navideño que se abre y sube la GEODA con un anillo de 12 meses
    const { scene } = ctx; scene.background = L.gradientTexture(['#0f3b33', '#1b5a4b', '#2d7a5f']); ctx.floor.material.opacity = 0.35;
    const gf = gift(1.1); scene.add(gf); const g = await L.makeGeoda(2.0); scene.add(g); const sn = snowFX(scene); const fx = burstFX(scene, 36, 31, [C.yel, 0xffffff, C.teal]);
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); const rg = new THREE.Group(); scene.add(rg);
    M.forEach((m, i) => { const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 1.55, 0, Math.cos(a) * 1.55); m.rotation.y = a; m.scale.setScalar(0.8); m.userData.set(true); rg.add(m); }); rg.rotation.x = 0.12;
    const rig = camRig(ctx);
    return t => {
      gf.rotation.y = 0.4 + 0.2 * Math.sin(t); const lid = gf.userData.lid; const lu = clamp((t - 0.3) / 0.35); lid.position.set(-1.2 * easeOut(lu), 1.36 + 1.6 * easeOut(lu), 0.2 * lu); lid.rotation.z = 1.6 * easeOut(lu);
      const gu = clamp((t - 0.55) / 0.5); g.visible = t > 0.55; g.position.set(0, 0.8 + 1.4 * back(gu), 0.2); g.rotation.y = 0.3 * Math.sin(t * 2);
      const ru = clamp((t - 1.1) / 0.45); rg.visible = t > 1.1; rg.scale.setScalar(Math.max(1e-3, back(ru))); rg.position.set(0, g.position.y + 0.15, 0.2); rg.rotation.y = -t * 1.5;
      fx(t, 1.0, 0, 3.0, 0.4); sn(t); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.35, ty: 2.75, tx: 0 });
    };
  },
  async hd(ctx, d) {   // calendario del próximo año: cada mes cae un frasco… y al final, una sola piedra
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene);
    const cal = new THREE.Group(); const cb = new THREE.Mesh(new RoundedBoxGeometry(1.5, 1.4, 0.12, 4, 0.06), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.5 })); cal.add(cb);
    const MES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(m => canvasTex(256, 240, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#e22e2e'; c.fillRect(0, 0, W, 64); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, 'PRÓXIMO AÑO', W - 24, 40); c.fillText('PRÓXIMO AÑO', W / 2, 34); c.fillStyle = '#14284b'; c.font = '900 110px GeodaFont'; c.fillText(m, W / 2, 158); }));
    const pg = new THREE.Mesh(new THREE.PlaneGeometry(1.42, 1.32), new THREE.MeshBasicMaterial({ map: MES[0] })); pg.position.z = 0.065; cal.add(pg); cal.position.set(-0.72, 2.55, 0.2); cal.scale.setScalar(0.85); cal.traverse(o => o.castShadow = true); scene.add(cal);
    const r = seeded(41), bots = []; for (let i = 0; i < 12; i++) { const b = L.makeRollon(0.75, [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6, 0x8fb3d6][i % 5], 'FRASCO'); b.userData.p = [0.2 + (i % 4) * 0.45, Math.floor(i / 4) * 0.78, (r() - 0.5) * 0.2]; scene.add(b); bots.push(b); }
    const g = await L.makeGeoda(1.8); scene.add(g); const uno = L.text3D('1', 0.8, C.teal, null, 0x0d6f6a); scene.add(uno); const fx = burstFX(scene, 34, 42, [C.teal, C.yel, 0xffffff]); const rig = camRig(ctx);
    const step = 0.17, tG = 0.2 + 12 * step + 0.15;
    return t => {
      const n = Math.min(11, Math.floor(clamp(t - 0.2, 0, 99) / step)); pg.material.map = MES[n]; cal.rotation.y = 0.25 + 0.05 * Math.sin(t * 3);
      bots.forEach((b, i) => { const t0 = 0.2 + i * step; const u = clamp((t - t0) / 0.2); const [x, y, z] = b.userData.p; b.visible = t >= t0; b.position.set(x, y + 3 * (1 - u) ** 2, z); b.rotation.z = (1 - u) * 1.5;
        if (t > tG) { const w = t - tG; b.position.x += 2.5 * w * (x - 0.9); b.position.y -= 4 * w * w; b.rotation.z += w * 3 * (i % 2 ? 1 : -1); } });
      const gu = clamp((t - tG) / 0.4); g.visible = t > tG; g.position.set(0.85, 3 * (1 - back(gu)) + 0.0, 0.5); g.rotation.y = 0.3 * Math.sin(t * 1.5);
      uno.visible = t > tG + 0.2; uno.scale.setScalar(Math.max(1e-3, back((t - tG - 0.2) / 0.3))); uno.position.set(-0.05, 1.05, 1.1); uno.rotation.y = -0.3 + 0.2 * Math.sin(t * 3);
      fx(t, tG + 0.4, 0.85, 1.2, 0.6); rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.35, ty: 2.55, tx: 0.2, lift: 0.9 });
    };
  },
  async b1(ctx, d) {   // repisa del baño que se llena de frascos vacíos, uno por mes
    const { scene } = ctx; scene.background = L.gradientTexture(['#e9f2f4', '#f8fbfb', '#e4eef0']);
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (c, W, H) => { c.fillStyle = '#eef3f4'; c.fillRect(0, 0, W, H); c.strokeStyle = '#d7e1e3'; c.lineWidth = 4; for (let x = 0; x <= W; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y <= H; y += 64) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } }), roughness: 0.6 }));
    wall.position.set(0, 3, -1.2); wall.receiveShadow = true; scene.add(wall);
    const wood = new THREE.MeshPhysicalMaterial({ color: 0xd2a679, roughness: 0.5, clearcoat: 0.4 });
    [0.9, 2.55].forEach(y => { const s = new THREE.Mesh(new RoundedBoxGeometry(4.6, 0.12, 0.9, 4, 0.04), wood); s.position.set(-0.1, y, -0.6); s.castShadow = s.receiveShadow = true; scene.add(s); });
    const bots = []; for (let i = 0; i < 12; i++) { const b = i % 3 === 1 ? L.makeCan(0.95, [0x8fb3d6, 0xf2b8c6, 0xbfe8d9][i % 3], 'VACÍO') : L.makeRollon(0.9, [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6][i % 4], 'VACÍO');
      const row = i < 6 ? 0 : 1; b.position.set(-1.95 + (i % 6) * 0.72, row ? 0.96 : 2.61, -0.6); scene.add(b); bots.push(b); }
    const rig = camRig(ctx); const step = (d - 0.4) / 12;
    return t => {
      bots.forEach((b, i) => { const t0 = 0.1 + i * step; const u = clamp((t - t0) / 0.22); b.visible = t >= t0; b.scale.setScalar(Math.max(1e-3, back(u))); b.rotation.y = 0.2 * Math.sin(t * 2 + i); });
      rig(t, { orb0: -0.25, orb: 0.06, drift: 0.04, push: 0.4, ty: 2.95, tx: -0.1, lift: 0.3 });
    };
  },
  async b2(ctx, d) {   // calculadora: el visor espera tu cifra '$ _ _ _' (no hay cifras inventadas)
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const calc = calculator(1.35); scene.add(calc);
    const texs = ['$ _', '$ _ _', '$ _ _ _', '$ _ _ _ _'].map(s => lcdTex(s)); const rig = camRig(ctx); const r = seeded(51);
    const presses = Array.from({ length: 6 }, (_, i) => [0.15 + i * 0.26, Math.floor(r() * 16)]);
    return t => {
      calc.position.set(0, 1.6, 0.3); calc.rotation.set(-0.5 + 0.05 * Math.sin(t * 2), -0.2 + 0.08 * Math.sin(t * 1.3), 0);
      const k = Math.min(3, Math.floor(t / 0.4)); calc.userData.disp.material.map = (Math.floor(t * 3) % 2 && k === 3) ? texs[2] : texs[k];
      calc.userData.keys.forEach(kk => kk.position.z = 0.13); presses.forEach(([t0, i]) => { if (t > t0 && t < t0 + 0.12) calc.userData.keys[i].position.z = 0.08; });
      rig(t, { orb0: 0.25, orb: 0.08, drift: -0.05, push: 0.6, ty: 2.5, tx: 0, lift: 1.4 });
    };
  },
  async b4(ctx, d) {   // la marca dice 1 año: la pongo en la báscula (el visor dice DÍA 1, sin gramos)
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const sc = scale(1.15); sc.position.set(0, 0, 0.3); scene.add(sc);
    const g = await L.makeGeoda(2.3); scene.add(g); const lcdOn = lcdTex('DÍA 1'), lcdOff = lcdTex('- - -', false); const rig = camRig(ctx); const fx = burstFX(scene, 24, 61, [C.teal, 0xffffff, C.yel]);
    const tD = Math.max(0.6, d - 1.05);   // 'La puse en la báscula'
    return t => {
      const u = ease((t - tD) / 0.45); g.position.set(0, sc.userData.top + 0.95 * (1 - u) + 0.06 * Math.sin(t * 2.2) * (1 - u), 0.3); g.rotation.y = -0.3 + 0.35 * Math.sin(t * 1.1);
      const on = t > tD + 0.45; sc.userData.lcd.material.map = on ? lcdOn : lcdOff; sc.position.y = t > tD + 0.42 && t < tD + 0.55 ? -0.03 : 0;
      fx(t, tD + 0.5, 0, 0.6, 1.0); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.5, ty: 2.7, tx: 0, lift: 1.5 });
    };
  },
  async b6(ctx, d) {   // día 30: el calendario corre del 1 al 30 y la piedra sigue en la báscula (sin gramos) ✓
    const { scene } = ctx; scene.background = L.gradientTexture(warm); table(scene); const sc = scale(1.05); sc.position.set(0.55, 0, 0.3); scene.add(sc);
    const g = await L.makeGeoda(2.1); g.position.set(0.55, sc.userData.top, 0.3); scene.add(g); const cal = calendar(0.95); cal.position.set(-1.25, 2.6, 0.4); scene.add(cal);
    const lcd30 = lcdTex('DÍA 30'), lcd1 = lcdTex('DÍA 1'); const ck = L.check3D(0.42); scene.add(ck); const rig = camRig(ctx); const fx = burstFX(scene, 30, 71, [C.green, C.yel, 0xffffff]);
    return t => {
      const n = Math.max(1, Math.min(30, Math.round(1 + 29 * ease(t / 0.7)))); cal.userData.set(n); cal.rotation.set(0.05 * Math.sin(t * 9) * (t < 0.7 ? 1 : 0), 0.3, 0);
      sc.userData.lcd.material.map = n >= 30 ? lcd30 : lcd1; g.rotation.y = -0.3 + 0.3 * Math.sin(t * 1.2);
      popIn(ck, t, 0.95, 0.3, 0.42); ck.position.set(-1.25, 1.35, 0.9); ck.rotation.y = 0.3 * Math.sin(t * 3); fx(t, 1.0, -1.25, 1.4, 0.9);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.45, ty: 2.25, tx: 0, lift: 1.3 });
    };
  },
  async k7(ctx, d) {   // 1 piedra = 1 año: la GEODA real al centro y los frascos genéricos se tachan uno a uno
    const { scene } = ctx; scene.background = L.gradientTexture(['#e6f5f1', '#ffffff', '#fff3d6']); const ped = pedestal(C.teal, '1 AÑO'); ped.position.set(-0.75, 0, 0.6); scene.add(ped);
    const g = await L.makeGeoda(2.5); g.position.set(-0.75, 0.56, 0.6); scene.add(g);
    const xs = [], bots = []; for (let i = 0; i < 6; i++) { const b = L.makeRollon(0.95, [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6, 0x8fb3d6, 0xd9c6ef][i], 'FRASCO'); b.position.set(0.55 + (i % 3) * 0.62, Math.floor(i / 3) * 1.25, -0.4 - Math.floor(i / 3) * 0.2); scene.add(b); bots.push(b);
      const x = L.cross3D(0.2); scene.add(x); xs.push(x); }
    const upd = L.floaters(scene, 16, 72); const rig = camRig(ctx);
    return t => {
      g.rotation.y = -0.3 + 0.35 * Math.sin(t * 1.0); bots.forEach((b, i) => { b.rotation.y = 0.2 * Math.sin(t * 2 + i); const x = xs[i]; popIn(x, t, 0.5 + i * 0.28, 0.25, 0.2); x.position.set(b.position.x, b.position.y + 0.55, b.position.z + 0.45); x.rotation.y = 0.3 * Math.sin(t * 3 + i);
        if (t > 0.5 + i * 0.28 + 0.3) b.traverse(o => { if (o.material && o.material.color && !o.userData.dim) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.45; o.userData.dim = 1; } }); });
      upd(t); rig(t, { orb0: -0.25, orb: 0.07, drift: 0.04, push: 0.35, ty: 2.25, tx: 0.1, lift: 1.0 });
    };
  },
};
export { table, lcdTex, scale, calculator, bill, wallet, calendar };
