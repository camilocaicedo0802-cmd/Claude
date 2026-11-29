// A3-05 v2 · motion graphics 3D (Three.js). Cada escena: async (ctx, d) => (t) => {...}. Cámara siempre en movimiento.
// Zonas de pantalla: arriba (250-600 px) libre para títulos y subtítulos; acción 3D de 600 px hacia abajo.
import * as L from './lib.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, elastic, clamp, seeded } = L;

// ---------------------------------------------------------------- utilidades
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
const hex = n => '#' + n.toString(16).padStart(6, '0');
function fitText(g, txt, maxw, size, weight = 900) { let s = size; do { g.font = `${weight} ${s}px GeodaFont`; s -= 2; } while (g.measureText(txt).width > maxw && s > 10); }

// tarjeta 3D: cuerpo con grosor + cara con texto (canvas)
function card(w, h, text, color = C.navy, opts = {}) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(w, h, 0.14, 5, 0.1), new THREE.MeshPhysicalMaterial({ color, roughness: 0.35, clearcoat: 1 }));
  body.castShadow = true; g.add(body);
  const tex = canvasTex(Math.round(w * 300), Math.round(h * 300), (c, W, H) => {
    c.fillStyle = '#ffffff'; rr(c, 14, 14, W - 28, H - 28, 46); c.fill();
    c.fillStyle = opts.fg || hex(color); c.textAlign = 'center'; c.textBaseline = 'middle';
    const lines = text.split('\n'); const size = opts.size || (lines.length > 1 ? H * 0.3 : H * 0.36);
    lines.forEach((ln, i) => { fitText(c, ln, W - 90, size); c.fillText(ln, W / 2, H / 2 + (i - (lines.length - 1) / 2) * size * 1.05 + 4); });
  });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.96, h * 0.92), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.6, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 0.25 }));
  face.position.z = 0.075; g.add(face); return g;
}
function pedestal(color, label) {
  const g = new THREE.Group();
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.86, 0.5, 64), new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 1 }));
  cyl.position.y = 0.25; cyl.castShadow = cyl.receiveShadow = true; g.add(cyl);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.82, 0.82, 0.06, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, clearcoat: 1 }));
  top.position.y = 0.53; top.receiveShadow = true; g.add(top);
  if (label) {
    const tex = canvasTex(512, 128, (c, W, H) => { c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, label, W - 40, 84); c.fillText(label, W / 2, H / 2 + 4); });
    const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.865, 0.865, 0.3, 64, 1, true, -0.7, 1.4), new THREE.MeshBasicMaterial({ map: tex, transparent: true }));
    lab.position.y = 0.25; g.add(lab);
  }
  return g;
}
function camRig(ctx, base) {   // cámara con entrada rápida, órbita suave y sacudón
  return (t, o = {}) => {
    const { camera } = ctx; const inT = o.inT ?? 0.35; const k = easeOut(t / inT);
    const orb = (o.orb0 ?? -0.25) * (1 - k) + (o.orb ?? 0.12) * Math.sin(t * (o.orbF ?? 0.7)) + (o.drift ?? 0) * t;
    const dist = (o.dist ?? 12.5) * (1 + (o.push0 ?? 0.25) * (1 - k)) - (o.push ?? 0.25) * t;
    const tx = (o.tx ?? -0.15), ty = (o.ty ?? 3.06);
    let sx = 0, sy = 0; if (o.shake) { const [t0, a] = o.shake; const u = t - t0; if (u > 0 && u < 0.4) { const f = a * (1 - u / 0.4) ** 2; sx = f * Math.sin(u * 90); sy = f * Math.cos(u * 70); } }
    camera.position.set(tx + Math.sin(orb) * dist + sx, ty + (o.lift ?? 0.6) + 0.15 * Math.sin(t * 1.1) + sy, Math.cos(orb) * dist);
    camera.lookAt(tx + sx * 0.5, ty + sy * 0.5, 0);
  };
}
function inst(n, geo, mat) { const m = new THREE.InstancedMesh(geo, mat, n); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; return m; }
const _o = new THREE.Object3D();
function setInst(m, i, x, y, z, s, rx = 0, ry = 0) { _o.position.set(x, y, z); _o.rotation.set(rx, ry, 0); _o.scale.setScalar(Math.max(1e-4, s)); _o.updateMatrix(); m.setMatrixAt(i, _o.matrix); }
function burstFX(scene, n = 40, seed = 3, cols = [C.yel, C.teal, 0xffffff, C.red]) {   // confeti de cristales
  const m = inst(n, new THREE.OctahedronGeometry(0.09, 0), new THREE.MeshPhysicalMaterial({ roughness: 0.2, clearcoat: 1 }));
  const r = seeded(seed), P = []; for (let i = 0; i < n; i++) { const a = r() * 6.28, b = (r() - 0.3) * 2.2; P.push([Math.cos(a) * (2 + r() * 3), 2 + r() * 4, Math.sin(a) * 2, r() * 10]); m.setColorAt(i, new THREE.Color(cols[i % cols.length])); }
  scene.add(m);
  return (t, t0, cx, cy, cz = 0.5) => { for (let i = 0; i < n; i++) { const u = Math.max(0, t - t0); const [vx, vy, vz, sp] = P[i]; setInst(m, i, cx + vx * u, cy + vy * u - 4.9 * u * u, cz + vz * u, u > 0 ? 1 : 0, sp * u, sp * u * 0.6); } m.instanceMatrix.needsUpdate = true; };
}
function snowFX(scene, n = 120, seed = 5) {
  const m = inst(n, new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(m);
  const r = seeded(seed), P = []; for (let i = 0; i < n; i++) P.push([(r() - 0.5) * 7, r() * 9, -3 + r() * 5, 0.4 + r() * 0.7, r() * 6]);
  return t => { P.forEach(([x, y, z, v, ph], i) => setInst(m, i, x + 0.2 * Math.sin(t + ph), ((y - t * v) % 9 + 9) % 9 - 0.5, z, 1)); m.instanceMatrix.needsUpdate = true; };
}
function mistFX(scene, n = 90, color = 0xd5e6f7, opacity = 0.35, seed = 9, sp0 = 2.5, spr = 2.5, sz = 2.4) {
  const m = inst(n, new THREE.SphereGeometry(0.16, 12, 10), new THREE.MeshStandardMaterial({ color, transparent: true, opacity, roughness: 1, depthWrite: false })); scene.add(m);
  const r = seeded(seed), P = []; for (let i = 0; i < n; i++) P.push([r(), (r() - 0.5) * 0.7, (r() - 0.5) * 0.7, sp0 + r() * spr]);
  return (t, t0, origin, dir) => {
    P.forEach(([ph, a, b, sp], i) => {
      const u = t < t0 ? -1 : ((t - t0) * 0.9 + ph) % 1; if (u < 0) { setInst(m, i, 0, -50, 0, 0); return; }
      const d = u * sp; setInst(m, i, origin.x + dir.x * d + a * d * 0.6, origin.y + dir.y * d + b * d * 0.6 + 0.3 * u, origin.z + dir.z * d + a * d * 0.3, 0.4 + sz * u);
    }); m.instanceMatrix.needsUpdate = true;
  };
}
function flash(ctx) {   // destello blanco a pantalla completa (plano pegado a la cámara)
  const m = new THREE.Mesh(new THREE.PlaneGeometry(20, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthTest: false }));
  m.renderOrder = 999; ctx.camera.add(m); m.position.z = -2; ctx.scene.add(ctx.camera); return a => { m.material.opacity = a; };
}
function ring(scene, color = C.yel) { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.05, 12, 80), new THREE.MeshBasicMaterial({ color, transparent: true })); scene.add(m); return m; }
function cloud(color = 0xf6c2dc, op = 0.9) {
  const g = new THREE.Group(); const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.6, transparent: true, opacity: op });
  [[0, 0, 0, 0.45], [0.42, 0.08, 0, 0.36], [-0.42, 0.05, 0, 0.34], [0.18, 0.3, -0.05, 0.32], [-0.2, 0.28, 0, 0.3]].forEach(([x, y, z, r]) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), mat); s.position.set(x, y, z); g.add(s); });
  return g;
}
function padlock(s = 1) {
  const g = new THREE.Group(); const gold = new THREE.MeshPhysicalMaterial({ color: 0xf2b630, metalness: 0.6, roughness: 0.25, clearcoat: 1 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.75, 0.35, 5, 0.12), gold); body.castShadow = true; g.add(body);
  const sh = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.08, 12, 32, Math.PI), new THREE.MeshPhysicalMaterial({ color: 0xb8c0cc, metalness: 0.9, roughness: 0.2 }));
  sh.position.y = 0.37; g.add(sh); const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.4, 16), new THREE.MeshStandardMaterial({ color: 0x3a2a10 }));
  hole.rotation.x = Math.PI / 2; hole.position.y = -0.05; g.add(hole); g.scale.setScalar(s); return g;
}
function warnSign(s = 1) {
  const sh = new THREE.Shape(); sh.moveTo(0, 0.62); sh.lineTo(0.62, -0.45); sh.lineTo(-0.62, -0.45); sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 3 }); geo.center();
  const g = new THREE.Group(); const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: C.yel, roughness: 0.3, clearcoat: 1 })); m.castShadow = true; g.add(m);
  const ex = L.text3D('!', 0.62, C.navy); ex.position.set(0, -0.06, 0.16); g.add(ex); g.scale.setScalar(s); return g;
}
function magnifier(s = 1) {
  const g = new THREE.Group(); const dark = new THREE.MeshPhysicalMaterial({ color: 0x2d3440, roughness: 0.3, metalness: 0.4, clearcoat: 1 });
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.11, 20, 64), dark); g.add(rim);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.97, 0.97, 0.04, 64), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, roughness: 0, transparent: true, opacity: 0.18, clearcoat: 1 }));
  glass.rotation.x = Math.PI / 2; g.add(glass);
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 1.5, 24), dark); handle.position.set(0.95, -0.95, 0); handle.rotation.z = Math.PI / 4; g.add(handle);
  g.traverse(o => o.castShadow = true); g.scale.setScalar(s); return g;
}
function gift(s = 1) {
  const g = new THREE.Group(); const red = new THREE.MeshPhysicalMaterial({ color: 0xd42a35, roughness: 0.35, clearcoat: 1 }), yel = new THREE.MeshPhysicalMaterial({ color: C.yel, roughness: 0.3, clearcoat: 1, metalness: 0.2 });
  const box = new THREE.Mesh(new RoundedBoxGeometry(1.6, 1.3, 1.6, 4, 0.06), red); box.position.y = 0.65; g.add(box);
  [[0.24, 1.32, 1.64], [1.64, 1.32, 0.24]].forEach(([x, y, z]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x, y, z), yel); b.position.y = 0.65; g.add(b); });
  const lid = new THREE.Group(); const lb = new THREE.Mesh(new RoundedBoxGeometry(1.78, 0.32, 1.78, 4, 0.06), red); lid.add(lb);
  [[0.26, 0.34, 1.82], [1.82, 0.34, 0.26]].forEach(([x, y, z]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x, y, z), yel); lid.add(b); });
  [-0.6, 0.6].forEach(a => { const bow = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.08, 12, 32), yel); bow.position.set(0, 0.35, 0); bow.rotation.set(0, a, Math.PI / 2.4 * Math.sign(a)); lid.add(bow); });
  lid.position.y = 1.36; g.add(lid); g.userData.lid = lid; g.traverse(o => o.castShadow = true); g.scale.setScalar(s); return g;
}
function shower(s = 1) {
  const g = new THREE.Group(); const chrome = new THREE.MeshPhysicalMaterial({ color: 0xc9d1da, metalness: 0.9, roughness: 0.18 });
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.2, 16), chrome); pipe.rotation.z = Math.PI / 2; pipe.position.set(-0.5, 0.4, 0); g.add(pipe);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.4, 16), chrome); neck.position.set(0.1, 0.22, 0); g.add(neck);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.25, 0.18, 32), chrome); head.position.set(0.1, 0, 0); g.add(head);
  g.scale.setScalar(s); return g;
}
function truck(s = 1) {
  const g = new THREE.Group(); const w = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 1 }), tl = new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.3, clearcoat: 1 });
  const cargo = new THREE.Mesh(new RoundedBoxGeometry(1.5, 0.9, 0.8, 4, 0.08), w); cargo.position.set(-0.2, 0.75, 0); g.add(cargo);
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.52, 0.16, 0.82), tl); stripe.position.set(-0.2, 0.62, 0); g.add(stripe);
  const cab = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.7, 0.78, 4, 0.1), tl); cab.position.set(0.85, 0.65, 0); g.add(cab);
  const win = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.26, 0.8), new THREE.MeshPhysicalMaterial({ color: 0x9fd6ff, roughness: 0.05, metalness: 0.3 })); win.position.set(0.95, 0.8, 0); g.add(win);
  const tire = new THREE.MeshStandardMaterial({ color: 0x222831, roughness: 0.7 });
  [[-0.65, 0.4], [-0.65, -0.4], [0.75, 0.4], [0.75, -0.4]].forEach(([x, z]) => { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.14, 24), tire); wh.rotation.x = Math.PI / 2; wh.position.set(x, 0.2, z); g.add(wh); });
  g.traverse(o => o.castShadow = true); g.scale.setScalar(s); return g;
}
function monthTile(m) {
  const tex = (on) => canvasTex(256, 200, (c, W, H) => { c.fillStyle = on ? '#dff5e6' : '#ffffff'; rr(c, 6, 6, W - 12, H - 12, 30); c.fill(); c.fillStyle = on ? '#1e7a46' : '#9aa0a8'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 70px GeodaFont'; c.fillText(m, W / 2, on ? 72 : H / 2);
    if (on) { c.strokeStyle = '#28aa5a'; c.lineWidth = 16; c.lineCap = 'round'; c.beginPath(); c.moveTo(92, 140); c.lineTo(118, 166); c.lineTo(170, 118); c.stroke(); } });
  const off = tex(false), on = tex(true);
  const g = new THREE.Group(); const body = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.48, 0.1, 4, 0.06), new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.3, clearcoat: 1 })); g.add(body);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.46), new THREE.MeshBasicMaterial({ map: off, transparent: true })); face.position.z = 0.056; g.add(face);
  g.userData.set = v => { face.material.map = v ? on : off; face.material.needsUpdate = true; }; return g;
}
function towel(s = 1) {
  const tex = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#f6d98a'; c.fillRect(0, 0, W, H); c.fillStyle = '#ffffff'; for (let y = 30; y < H; y += 70) c.fillRect(0, y, W, 22); });
  const m = new THREE.Mesh(new RoundedBoxGeometry(1.1, 0.8, 0.18, 4, 0.08), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })); m.castShadow = true; m.scale.setScalar(s); return m;
}

// arena Frasco vs Piedra (lado izquierdo líquido, derecho GEODA real)
const XL = -1.0, XR = 0.7;
async function arena(ctx) {
  const { scene } = ctx;
  const pl = pedestal(0x7d8aa0, 'FRASCO'), pr = pedestal(C.teal, 'PIEDRA'); pl.position.x = XL; pr.position.x = XR; scene.add(pl, pr);
  const bottle = L.makeRollon(2.2); bottle.position.set(XL, 0.56, 0); scene.add(bottle);
  const geoda = await L.makeGeoda(2.35); geoda.position.set(XR, 0.56, 0); scene.add(geoda);
  return { pl, pr, bottle, geoda };
}
function rise(objs, t, t0 = 0, dur = 0.45) { const u = back((t - t0) / dur); objs.forEach((o, i) => { o.position.y = (o.userData.y0 ?? (o.userData.y0 = o.position.y)) - 4 * (1 - u); }); }
function popIn(o, t, t0, dur = 0.35, s1 = 1) { const u = clamp((t - t0) / dur); o.visible = t >= t0; o.scale.setScalar(Math.max(1e-3, s1 * back(u))); }
function flipIn(o, t, t0, dur = 0.45) { const u = clamp((t - t0) / dur); o.visible = t >= t0; o.rotation.x = (1 - easeOut(u)) * -Math.PI * 0.9; o.scale.setScalar(Math.max(1e-3, 0.4 + 0.6 * easeOut(u))); }

// fila de la tabla: dos tarjetas que giran al entrar + íconos/animaciones propias
async function rowScene(ctx, d, row, intro) {
  const { scene } = ctx; const A = await arena(ctx); const off = intro ? 0.45 : 0;
  const rig = camRig(ctx); const upd = L.floaters(scene, 18, 3 + row);
  const vals = [['LÍQUIDO', 'SÓLIDA'], ['PUEDE\nREGARSE', 'NO SE\nRIEGA'], ['DEPENDE\nDEL FRASCO', 'NO\nLLEVA'], ['SE\nROCÍA', 'MOJAR\nY PASAR'], ['???', '???']][row];
  const cols = [[0x2f86d6, C.teal], [C.red, C.green], [0x5d6678, C.green], [0x2f6fb8, C.teal], [0x4a4f5a, 0x4a4f5a]][row];
  const cl = card(1.5, 0.95, vals[0], cols[0]), cr = card(1.5, 0.95, vals[1], cols[1]); cl.position.set(XL, 3.5, 0.2); cr.position.set(XR + 0.05, 3.5, 0.2); scene.add(cl, cr);
  const tL = off + 0.32 * d, tR = off + 0.62 * d;
  let extra = () => {};
  if (row === 0) {   // gota que late vs cristal que gira
    const dr = L.drop3D(0.32); dr.position.set(XL - 0.62, 4.0, 0.5); scene.add(dr);
    const cy = L.crystal3D(0.3, 0xffffff, 0.85); cy.position.set(XR + 0.6, 4.02, 0.5); scene.add(cy);
    extra = t => { popIn(dr, t, tL, 0.35, 0.32); dr.rotation.y = t * 2; dr.position.y = 4.05 + 0.06 * Math.sin(t * 7);
      popIn(cy, t, tR, 0.35, 0.3); cy.rotation.set(t * 1.4, t * 2.1, 0); };
  }
  if (row === 1) {   // el frasco se cae y riega un charco; la piedra sigue firme + ✓
    const pud = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshPhysicalMaterial({ color: 0xbfe0f5, roughness: 0.05, transparent: true, opacity: 0.85, clearcoat: 1 }));
    pud.rotation.x = -Math.PI / 2; pud.position.set(XL - 0.3, 0.57, 0.15); scene.add(pud);
    const ck = L.check3D(0.34); ck.position.set(XR + 0.6, 4.02, 0.5); scene.add(ck);
    const drops = inst(8, new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshPhysicalMaterial({ color: 0x8cc6ee, roughness: 0.05, clearcoat: 1 })); scene.add(drops);
    extra = t => { const u = ease((t - tL + 0.1) / 0.5); A.bottle.rotation.z = u * 1.35; A.bottle.position.x = XL + u * -0.05;
      const p = clamp((t - tL - 0.25) / 0.9); pud.scale.set(0.05 + 0.75 * easeOut(p), 0.05 + 0.5 * easeOut(p), 1); pud.visible = p > 0;
      for (let i = 0; i < 8; i++) { const v = ((t - tL) * 1.3 + i / 8) % 1; setInst(drops, i, XL - 0.85 - 0.05 * i, 0.55 - v * 0.6, 0.35, t > tL + 0.4 ? 1 : 0); } drops.instanceMatrix.needsUpdate = true;
      popIn(ck, t, tR, 0.35, 0.34); ck.rotation.y = 0.3 * Math.sin(t * 3); };
  }
  if (row === 2) {   // nube de perfume que sale del frasco vs nube tachada
    const cL = cloud(); cL.position.set(XL, 3.0, 0.3); scene.add(cL);
    const cR = cloud(0xf6c2dc, 0.75); cR.scale.setScalar(0.5); cR.position.set(XR + 0.6, 4.02, 0.45); scene.add(cR);
    const x = L.cross3D(0.3); x.position.set(XR + 0.6, 4.02, 0.75); scene.add(x);
    extra = t => { const u = clamp((t - tL + 0.2) / 0.9); cL.visible = u > 0; cL.scale.setScalar(0.2 + 0.8 * easeOut(u)); cL.position.set(XL - 0.35 * u, 2.7 + 1.3 * u, -0.55); cL.rotation.z = 0.2 * Math.sin(t * 2);
      cL.traverse(o => { if (o.material) o.material.opacity = 0.9 * (1 - 0.6 * u); });
      popIn(cR, t, tR - 0.1, 0.3, 0.5); popIn(x, t, tR + 0.05, 0.3, 0.3); x.rotation.z = 0.15 * Math.sin(t * 6); };
  }
  if (row === 3) {   // aparece un spray que rocía (izq.) / una gota cae sobre la piedra (der.)
    const can = L.makeCan(1.6, 0x8fb3d6); can.position.set(XL - 0.75, 0.56, 0.6); can.rotation.z = -0.25; scene.add(can);
    const mist = mistFX(scene, 55, 0x8fc0ea, 0.42, 9, 0.7, 0.7, 1.5);
    const dr = L.drop3D(0.22); scene.add(dr); const rg = ring(scene, 0x8cc6ee);
    extra = t => { const u = back((t - tL + 0.25) / 0.35); can.visible = t > tL - 0.25; can.scale.setScalar(Math.max(1e-3, u));
      mist(t, tL, new THREE.Vector3(XL - 0.55, 2.15, 0.6), new THREE.Vector3(1, 0.12, 0.35).normalize());
      const v = clamp((t - tR + 0.3) / 0.45); dr.visible = v > 0 && v < 1; dr.position.set(XR, 4.4 - v * 1.45, 0.05);
      const w = clamp((t - tR + 0.3 - 0.45) / 0.4); rg.visible = w > 0 && w < 1; rg.position.set(XR, 2.95, 0); rg.rotation.x = Math.PI / 2; rg.scale.setScalar(0.1 + 0.6 * w); rg.material.opacity = 1 - w;
      A.geoda.rotation.z = t > tR + 0.2 ? 0.12 * Math.sin((t - tR - 0.2) * 9) * Math.exp(-(t - tR - 0.2) * 2) : 0; };
  }
  if (row === 4) {   // candados que tiemblan + luz baja (suspenso)
    const kl = padlock(0.42), kr = padlock(0.42); kl.position.set(XL - 0.6, 4.02, 0.5); kr.position.set(XR + 0.6, 4.02, 0.5); scene.add(kl, kr);
    extra = t => { popIn(kl, t, tL - 0.3, 0.3, 0.42); popIn(kr, t, tL - 0.1, 0.3, 0.42); kl.rotation.z = 0.25 * Math.sin(t * 22); kr.rotation.z = 0.25 * Math.sin(t * 22 + 1);
      ctx.key.intensity = 2.2 - 1.2 * ease(t / d); ctx.scene.environmentIntensity = 0.9 - 0.45 * ease(t / d); };
  }
  const fl = flash(ctx);
  return t => {
    if (intro) { rise([A.pl, A.pr, A.bottle, A.geoda], t, 0, 0.5); fl(0); }
    flipIn(cl, t, tL); flipIn(cr, t, tR);
    cl.position.y = 3.5 + 0.04 * Math.sin(t * 2.4); cr.position.y = 3.5 + 0.04 * Math.sin(t * 2.4 + 1);
    if (row !== 1) A.bottle.rotation.y = 0.5 * Math.sin(t * 1.3);
    A.geoda.rotation.y = 0.35 * Math.sin(t * 0.9 + 0.5);
    extra(t); upd(t);
    const camO = [{ orb: 0.1, drift: 0.05 }, { orb: 0.08, drift: -0.06, push: 0.35 }, { orb: 0.12, drift: 0.04 }, { orb: 0.1, drift: -0.05, push: 0.3 }, { orb: 0.03, drift: 0.0, push: 0.6 }][row];
    rig(t, { ...camO, orb0: row % 2 ? 0.3 : -0.3 });
  };
}

// ---------------------------------------------------------------- escenas
export const S = {
  async ha(ctx, d) {   // la piedra real y un frasco chocan en el centro: destello, onda y 'VS' que cae
    const { scene } = ctx; const geo = await L.makeGeoda(2.6); const bot = L.makeRollon(2.4); scene.add(geo, bot);
    const vs = L.text3D('VS', 0.8, C.yel, null, C.navy); scene.add(vs); const rg = ring(scene); const fx = burstFX(scene); const fl = flash(ctx);
    const upd = L.floaters(scene, 22, 2); const rig = camRig(ctx); const hit = 0.42;
    return t => {
      const u = easeOut(t / hit);
      let xg = -1.75 + (1.75 - 0.55) * (t < hit ? t / hit : 1) ** 1.6, xb = 1.6 - (1.6 - 0.4) * (t < hit ? t / hit : 1) ** 1.6;
      if (t > hit) { const v = easeOut((t - hit) / 0.4); xg = -0.55 - 0.55 * v; xb = 0.4 + 0.5 * v; }
      geo.position.set(xg, 0, 0.2); bot.position.set(xb, 0, 0); geo.rotation.y = t > hit ? 0.3 * Math.sin((t - hit) * 2) : 0.25; bot.rotation.y = -0.4 + t * 0.6;
      geo.rotation.z = t > hit ? -0.12 * Math.exp(-(t - hit) * 5) * Math.sin((t - hit) * 20) : 0; bot.rotation.z = t > hit ? 0.25 * Math.exp(-(t - hit) * 4) * Math.sin((t - hit) * 18) : -0.05;
      const w = t - hit; fl(w > 0 && w < 0.25 ? 0.85 * (1 - w / 0.25) : 0);
      rg.visible = w > 0 && w < 0.6; rg.position.set(-0.1, 1.4, 0.4); rg.scale.setScalar(0.2 + 1.9 * easeOut(w / 0.6)); rg.material.opacity = 1 - clamp(w / 0.6);
      vs.visible = w > 0.05; vs.position.set(-0.1, 3.02 + 3 * (1 - back((w - 0.05) / 0.4)), 0.9); vs.rotation.set(0.15 * Math.sin(t * 3), 0.35 * Math.sin(t * 2.2), -0.08);
      fx(t, hit, -0.1, 1.5, 0.6); upd(t);
      rig(t, { orb0: 0, inT: 0.01, orb: 0.14, orbF: 0.9, drift: 0.04, push: 0.35, shake: [hit, 0.25], ty: 2.3, tx: -0.1 });
    };
  },
  async hb(ctx, d) {   // lupa gigante sobre la etiqueta genérica 'ALUMBRE' + señal de alerta
    const { scene } = ctx; const bot = L.makeRollon(3.4); bot.position.set(-0.2, -0.1, 0); scene.add(bot);
    const mg = magnifier(0.62); scene.add(mg); const ws = warnSign(0.62); scene.add(ws); const upd = L.floaters(scene, 20, 4); const rig = camRig(ctx);
    return t => {
      const u = easeOut(t / 0.75); mg.position.set(2.6 - 2.85 * u + 0.12 * Math.sin(t * 2.4), 1.08 + 0.1 * Math.sin(t * 1.9), 1.3); mg.rotation.set(0.15 * Math.sin(t * 1.5), -0.25 + 0.2 * Math.sin(t), 0);
      bot.rotation.y = 0.15 * Math.sin(t * 1.4); popIn(ws, t, 0.85, 0.35, 0.62); ws.position.set(1.0, 2.95 + 0.06 * Math.sin(t * 5), 0.8); ws.rotation.z = t > 0.85 ? 0.2 * Math.sin((t - 0.85) * 16) * Math.exp(-(t - 0.85) * 2) : 0; ws.rotation.y = 0.3 * Math.sin(t * 2);
      upd(t); rig(t, { orb0: 0.35, orb: 0.08, drift: -0.05, push: 0.45, ty: 2.15, tx: 0 });
    };
  },
  async hc(ctx, d) {   // regalo que cae, tiembla, se abre la tapa y salta un '?' (Navidad)
    const { scene } = ctx; scene.background = L.gradientTexture(['#0f3b33', '#1b5a4b', '#2d7a5f']); ctx.floor.material.opacity = 0.35;
    const gf = gift(1.15); scene.add(gf); const q = L.text3D('?', 1.4, C.yel, null, C.navy); scene.add(q); const sn = snowFX(scene); const fx = burstFX(scene, 36, 8, [C.yel, 0xffffff, 0xd42a35]);
    const rig = camRig(ctx); const op = 0.85;
    return t => {
      const fall = clamp(t / 0.35); gf.position.set(-0.1, 1.2 * (1 - fall * fall), 0); gf.rotation.y = 0.4 + 0.3 * Math.sin(t * 1.2);
      const sq = t > 0.35 && t < 0.6 ? 1 - 0.12 * Math.sin((t - 0.35) / 0.25 * Math.PI) : 1; gf.scale.set(1.15 / Math.sqrt(sq), 1.15 * sq, 1.15 / Math.sqrt(sq));
      gf.rotation.z = t > 0.5 && t < op ? 0.08 * Math.sin(t * 50) : 0;
      const lu = clamp((t - op) / 0.5); const lid = gf.userData.lid; lid.position.set(-1.4 * easeOut(lu), 1.36 + 2.2 * easeOut(lu) - 2.5 * lu * lu * 0.4, 0.3 * lu); lid.rotation.set(0, 0, 1.8 * easeOut(lu));
      q.visible = t > op + 0.05; const qu = back((t - op - 0.05) / 0.45); q.position.set(-0.1, 1.9 + 1.1 * qu, 0.4); q.scale.setScalar(Math.max(1e-3, qu)); q.rotation.y = 0.6 * Math.sin(t * 2.5); q.rotation.z = 0.15 * Math.sin(t * 3);
      fx(t, op + 0.05, -0.1, 1.9, 0.2); sn(t);
      rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.4, ty: 2.4, tx: -0.1, shake: [0.35, 0.12] });
    };
  },
  async hd(ctx, d) {   // spray genérico 'ALUMBRE' que rocía una nube + '?'
    const { scene } = ctx; const can = L.makeCan(3.0); can.position.set(-1.0, 0, 0); can.rotation.z = -0.22; scene.add(can);
    const mist = mistFX(scene, 110, 0x8fc0ea, 0.42); const q = L.text3D('?', 1.1, C.yel, null, C.navy); scene.add(q); const upd = L.floaters(scene, 18, 6); const rig = camRig(ctx);
    return t => {
      can.rotation.y = 0.4 * Math.sin(t * 1.2); const tip = new THREE.Vector3(-1.0 + Math.sin(0.22) * 3.0 * 0.95, 3.0 * 0.95 * Math.cos(0.22), 0.1);
      mist(t, 0.1, tip, new THREE.Vector3(0.9, 0.1, 0.3).normalize());
      q.visible = t > 0.9; const qu = back((t - 0.9) / 0.4); q.position.set(1.05, 1.3 + 0.12 * Math.sin(t * 3), 0.6); q.scale.setScalar(Math.max(1e-3, qu)); q.rotation.y = 0.5 * Math.sin(t * 2); q.rotation.z = -0.15;
      upd(t); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.06, push: 0.5, ty: 2.2, tx: -0.1 });
    };
  },
  async b1(ctx, d) {   // tres empaques genéricos 'ALUMBRE' caen en una plataforma que gira; ninguno es piedra (X 3D)
    const { scene } = ctx; const plat = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.2, 0.25, 64), new THREE.MeshPhysicalMaterial({ color: C.navy, roughness: 0.3, clearcoat: 1 }));
    plat.position.y = 0.12; plat.receiveShadow = plat.castShadow = true; scene.add(plat);
    const items = [L.makeCan(2.0), L.makeRollon(1.9), L.makeTube(1.9)]; const xs = [-1.2, 0, 1.2]; const grp = new THREE.Group(); grp.position.y = 0.25; scene.add(grp);
    items.forEach((o, i) => { o.position.x = xs[i]; grp.add(o); });
    const X = items.map(() => { const x = L.cross3D(0.26); scene.add(x); return x; }); const upd = L.floaters(scene, 16, 9); const rig = camRig(ctx);
    return t => {
      grp.rotation.y = 0.25 * Math.sin(t * 0.9); plat.rotation.y = grp.rotation.y;
      items.forEach((o, i) => { const t0 = 0.05 + i * 0.22; const u = clamp((t - t0) / 0.35); o.position.y = 5 * (1 - u) ** 2 + (u >= 1 ? 0.1 * Math.max(0, Math.sin((t - t0 - 0.35) * 14)) * Math.exp(-(t - t0 - 0.35) * 6) : 0); o.visible = t >= t0; o.rotation.y = -0.3 + 0.2 * Math.sin(t * 2 + i); });
      X.forEach((x, i) => { const p = new THREE.Vector3(xs[i], 2.55, 0.2).applyAxisAngle(new THREE.Vector3(0, 1, 0), grp.rotation.y); x.position.set(p.x, p.y + 0.25, p.z + 0.4); popIn(x, t, 1.25 + i * 0.18, 0.3, 0.26); x.rotation.y = 0.4 * Math.sin(t * 3 + i); });
      upd(t); rig(t, { orb0: 0.35, orb: 0.1, drift: -0.05, push: 0.4, ty: 2.25, tx: 0 });
    };
  },
  async b2(ctx, d) {   // la arena Frasco vs Piedra sube del piso (sin tarjetas aún)
    const { scene } = ctx; const A = await arena(ctx); const upd = L.floaters(scene, 18, 10); const rig = camRig(ctx); const fx = burstFX(scene, 30, 12);
    return t => { rise([A.pl, A.pr, A.bottle, A.geoda], t, 0, 0.5); A.geoda.rotation.y = 0.35 * Math.sin(t * 2); A.bottle.rotation.y = -0.4 * Math.sin(t * 2); fx(t, 0.5, -0.15, 2.5, 0.3); upd(t); rig(t, { orb0: -0.4, inT: 0.5, orb: 0.06, push: 0.3 }); };
  },
  b3: (ctx, d) => rowScene(ctx, d, 0, false), b3i: (ctx, d) => rowScene(ctx, d, 0, true),
  b4: (ctx, d) => rowScene(ctx, d, 1, false), b5: (ctx, d) => rowScene(ctx, d, 2, false),
  b6: (ctx, d) => rowScene(ctx, d, 3, false), b7: (ctx, d) => rowScene(ctx, d, 4, false),
  async b8(ctx, d) {   // GEODA real en el centro y un anillo de 12 meses que gira y se va marcando
    const { scene } = ctx; const ped = pedestal(C.teal); scene.add(ped); const geo = await L.makeGeoda(2.5); geo.position.y = 0.56; scene.add(geo);
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); const ringG = new THREE.Group(); ringG.position.y = 3.55; scene.add(ringG);
    M.forEach((m, i) => { const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 1.55, 0, Math.cos(a) * 1.55); m.rotation.y = a; ringG.add(m); });
    ringG.rotation.x = 0.28; const upd = L.floaters(scene, 18, 11); const rig = camRig(ctx); const fx = burstFX(scene, 34, 14, [C.green, C.yel, 0xffffff]);
    return t => {
      ringG.rotation.y = -t * 1.6; const n = Math.floor(clamp((t - 0.2) / (d - 0.55)) * 12 + 1e-6); M.forEach((m, i) => { m.userData.set(i < n); m.position.y = i < n ? 0.04 * Math.sin(t * 6 + i) : 0; });
      ringG.scale.setScalar(Math.max(1e-3, back(t / 0.4))); geo.rotation.y = 0.35 * Math.sin(t * 1.1);
      fx(t, d - 0.45, 0, 3.6, 0.4); upd(t); rig(t, { orb0: 0.3, orb: 0.1, drift: 0.05, push: 0.35, tx: 0, ty: 2.85 });
    };
  },
  async b9(ctx, d) {   // cuídala: la toalla seca las gotas; la ducha recibe una X roja; la piedra salta a una repisa seca
    const { scene } = ctx; const geo = await L.makeGeoda(2.2); scene.add(geo);
    const shelf = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.18, 1.1, 4, 0.05), new THREE.MeshPhysicalMaterial({ color: 0xd9b48a, roughness: 0.5, clearcoat: 0.6 })); shelf.position.set(0.75, 0.6, 0); shelf.castShadow = shelf.receiveShadow = true; scene.add(shelf);
    const legs = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.6, 0.8), new THREE.MeshPhysicalMaterial({ color: 0xc89c6e, roughness: 0.6 })); legs.position.set(0.75, 0.3, 0); legs.castShadow = true; scene.add(legs);
    const sh = shower(1.1); sh.position.set(-1.05, 3.6, 0.2); scene.add(sh); const X = L.cross3D(0.42); scene.add(X);
    const water = inst(30, new THREE.CylinderGeometry(0.02, 0.02, 0.22, 6), new THREE.MeshPhysicalMaterial({ color: 0x8cc6ee, roughness: 0.05, clearcoat: 1 })); scene.add(water);
    const drops = inst(16, new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshPhysicalMaterial({ color: 0x9fd2f2, roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.9 })); scene.add(drops);
    const tw = towel(1); scene.add(tw); const r = seeded(4); const DP = Array.from({ length: 16 }, () => [(r() - 0.5) * 0.7, 0.4 + r() * 1.6]);
    const tDry = 0.2 * d, tX = 0.5 * d, tJump = 0.72 * d; const upd = L.floaters(scene, 14, 13); const rig = camRig(ctx);
    return t => {
      const j = clamp((t - tJump) / 0.45); const gx = -0.75 + 1.5 * ease(j), gy = 0.0 + 0.7 * j + 1.4 * Math.sin(Math.PI * j);
      geo.position.set(gx, gy, 0.15); geo.rotation.z = -0.5 * Math.sin(Math.PI * j); geo.rotation.y = 0.3 * Math.sin(t * 1.3);
      const dry = clamp((t - tDry - 0.2) / 0.45); DP.forEach(([x, y], i) => setInst(drops, i, gx + x * 0.8, gy + y, 0.62, (1 - dry) * (1 + 0.1 * Math.sin(t * 5 + i)))); drops.instanceMatrix.needsUpdate = true;
      const tu = clamp((t - tDry) / 0.6); tw.visible = tu > 0 && tu < 1; tw.position.set(-2.6 + 3.8 * tu, 1.5 + 0.3 * Math.sin(tu * 9), 0.75); tw.rotation.set(0.2, 0.3, 0.3 * Math.sin(tu * 12));
      for (let i = 0; i < 30; i++) { const v = (t * 1.6 + i / 30) % 1; setInst(water, i, -0.95 + ((i * 37) % 10 - 5) * 0.06, 3.45 - v * 2.0, 0.2 + ((i * 13) % 7 - 3) * 0.05, t < tX + 0.4 ? 1 : 1 - clamp((t - tX - 0.4) / 0.3)); } water.instanceMatrix.needsUpdate = true;
      popIn(X, t, tX, 0.3, 0.42); X.position.set(-0.95, 3.5, 0.9); X.rotation.y = 0.3 * Math.sin(t * 4);
      upd(t); rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.3, tx: -0.1, ty: 2.8 });
    };
  },
  async k6(ctx, d) {   // mapa 3D de Colombia: pines que caen en las ciudades, camión que recorre y GEODA real al frente
    const { scene } = ctx; const data = await (await fetch('assets/colombia.json')).json(); const [bx, by, bw, bh] = data.bbox; const sc = 3.4 / bh;
    const toXY = (x, y) => [(x - bx - bw / 2) * sc, -(y - by - bh / 2) * sc];
    const shp = new THREE.Shape(data.pts.map(([x, y]) => new THREE.Vector2(...toXY(x, y))));
    const map = new THREE.Mesh(new THREE.ExtrudeGeometry(shp, { depth: 0.22, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.04, bevelSegments: 2, curveSegments: 4 }),
      [new THREE.MeshPhysicalMaterial({ color: 0x9fd8cf, roughness: 0.45, clearcoat: 0.6 }), new THREE.MeshPhysicalMaterial({ color: 0x2f8c80, roughness: 0.5 })]);
    map.castShadow = map.receiveShadow = true; const mg = new THREE.Group(); mg.add(map); mg.rotation.x = -1.05; mg.position.set(-0.7, 1.35, -0.6); scene.add(mg);
    const pins = data.cities.map(([n, x, y], i) => { const g = new THREE.Group(); const head = new THREE.Mesh(new THREE.SphereGeometry(0.11, 20, 14), new THREE.MeshPhysicalMaterial({ color: C.red, roughness: 0.25, clearcoat: 1 }));
      head.position.y = 0.32; const tip = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.26, 16), head.material); tip.rotation.x = Math.PI; tip.position.y = 0.16; g.add(head, tip);
      const [px, py] = toXY(x, y); g.position.set(px, py, 0.27); g.rotation.x = Math.PI / 2; g.userData.t0 = 0.25 + i * 0.12; g.traverse(o => o.castShadow = true); mg.add(g); return g; });
    const tr = truck(0.38); mg.add(tr); const route = [[250, 190], [179, 414], [291, 538], [123, 638]].map(([x, y]) => new THREE.Vector3(...toXY(x, y), 0.27));
    const curve = new THREE.CatmullRomCurve3(route); const geo = await L.makeGeoda(2.3); geo.position.set(0.62, 0, 1.0); scene.add(geo);
    const upd = L.floaters(scene, 14, 15); const rig = camRig(ctx);
    return t => {
      mg.scale.setScalar(Math.max(1e-3, back(t / 0.45))); mg.rotation.z = 0.08 * Math.sin(t * 0.8);
      pins.forEach(p => { const u = clamp((t - p.userData.t0) / 0.3); p.visible = t > p.userData.t0; p.position.z = 0.27 + 1.6 * (1 - u) ** 2; p.scale.setScalar(0.7 + 0.3 * back(u)); });
      const v = clamp((t - 0.3) / (d - 0.4)); const p = curve.getPointAt(v), q = curve.getTangentAt(v); tr.position.copy(p); tr.position.z = 0.3; tr.rotation.set(Math.PI / 2, 0, 0); tr.rotation.y = 0; tr.rotateOnWorldAxis(new THREE.Vector3(0, 0, 1), 0);
      tr.rotation.set(Math.PI / 2, Math.atan2(q.y, q.x), 0, 'XZY');
      geo.rotation.y = -0.3 + 0.35 * Math.sin(t * 1.2); upd(t);
      rig(t, { orb0: 0.3, orb: 0.07, drift: -0.04, push: 0.3, tx: 0, ty: 2.2, lift: 1.2 });
    };
  },
};

// piezas reutilizables por otros módulos de escenas (A3-07, A3-09…)
export { canvasTex, rr, fitText, card, pedestal, camRig, inst, setInst, burstFX, snowFX, mistFX, flash, ring, cloud, padlock, warnSign, magnifier, gift, shower, truck, monthTile, towel, arena, rise, popIn, flipIn, XL, XR };
