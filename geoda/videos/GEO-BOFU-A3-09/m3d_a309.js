// A3-09 (BOFU extra, motion graphics 3D): 'La piedra de verdad, no un frasco'. Acción de ~600 px hacia abajo.
import * as L from './lib.js';
import { S as S305, canvasTex, fitText, card, pedestal, camRig, inst, setInst, burstFX, snowFX, flash, ring, cloud, gift, monthTile, popIn, flipIn } from './a305.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp, seeded } = L;

function stamp(text, color = C.red, w = 2.6, h = 0.8) {   // sello 3D que se clava
  const g = new THREE.Group(); const b = new THREE.Mesh(new RoundedBoxGeometry(w, h, 0.18, 5, 0.1), new THREE.MeshPhysicalMaterial({ color, roughness: 0.35, clearcoat: 1 })); b.castShadow = true; g.add(b);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.94, h * 0.86), new THREE.MeshBasicMaterial({ map: canvasTex(Math.round(w * 220), Math.round(h * 220), (c, W, H) => { c.strokeStyle = '#ffffff'; c.lineWidth = 10; c.strokeRect(12, 12, W - 24, H - 24); c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `900 ${Math.round(H * 0.5)}px GeodaFont`; c.fillText(text, W / 2, H / 2 + 4); }), transparent: true }));
  f.position.z = 0.1; g.add(f); return g;
}
function seal14() {
  const seal = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.24, 64), new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.3, clearcoat: 1 }));
  disc.rotation.x = Math.PI / 2; seal.add(disc); seal.add(new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 16, 64), new THREE.MeshPhysicalMaterial({ color: C.yel, metalness: 0.4, roughness: 0.25, clearcoat: 1 })));
  const n = L.text3D('14', 0.62, 0xffffff, 0.16, 0x0d6f6a); n.position.set(0, 0.12, 0.14); seal.add(n);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 0.42), new THREE.MeshBasicMaterial({ map: canvasTex(512, 144, (c, W, H) => { c.fillStyle = '#ffd23f'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, 'DÍAS DE GARANTÍA', W - 24, 70); c.fillText('DÍAS DE GARANTÍA', W / 2, H / 2 + 3); }), transparent: true }));
  face.position.set(0, -0.48, 0.14); seal.add(face); seal.traverse(o => o.castShadow = true); return seal;
}
function glassBottle(h = 2.6) {   // frasco genérico transparente con líquido adentro (nivel animable)
  const g = new THREE.Group(), r = h * 0.2;
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h * 0.7, 48), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.28, clearcoat: 1 })); shell.position.y = h * 0.35; g.add(shell);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.9, r * 0.9, h * 0.66, 48), new THREE.MeshPhysicalMaterial({ color: 0x7fb8ea, roughness: 0.1, transparent: true, opacity: 0.85 })); liq.geometry.translate(0, h * 0.33, 0); liq.position.y = h * 0.02; g.add(liq);
  const cap = new THREE.Mesh(new RoundedBoxGeometry(r * 1.2, h * 0.28, r * 1.2, 5, r * 0.25), new THREE.MeshPhysicalMaterial({ color: 0x6f7a8c, roughness: 0.35, clearcoat: 1 })); cap.position.y = h * 0.84; g.add(cap);
  g.traverse(o => o.castShadow = true); g.userData.liq = liq; return g;
}
function bow(s = 1) {
  const g = new THREE.Group(); const red = new THREE.MeshPhysicalMaterial({ color: 0xd42a35, roughness: 0.3, clearcoat: 1 });
  [-0.7, 0.7].forEach(a => { const l = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.1, 14, 36), red); l.position.x = 0.3 * Math.sign(a); l.rotation.set(0, 0, a); l.scale.set(1.2, 0.8, 1); g.add(l); });
  const k = new THREE.Mesh(new THREE.SphereGeometry(0.14, 20, 14), red); g.add(k);
  [-0.35, 0.35].forEach(x => { const t = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.6, 0.06, 3, 0.03), red); t.position.set(x * 0.6, -0.35, 0); t.rotation.z = x; g.add(t); });
  g.traverse(o => o.castShadow = true); g.scale.setScalar(s); return g;
}

export const S = {
  async ha(ctx, d) {   // si se riega, no es piedra: el roll-on se cae, riega y cae un sello 'NO ES PIEDRA'
    const { scene } = ctx; const ped = pedestal(0x7d8aa0); scene.add(ped); const b = L.makeRollon(2.4); b.position.set(0, 0.56, 0); scene.add(b);
    const pud = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshPhysicalMaterial({ color: 0xbfe0f5, roughness: 0.05, transparent: true, opacity: 0.85, clearcoat: 1 })); pud.rotation.x = -Math.PI / 2; pud.position.set(-0.6, 0.57, 0.2); scene.add(pud);
    const st = stamp('NO ES PIEDRA'); scene.add(st); const fl = flash(ctx); const rig = camRig(ctx); const fx = burstFX(scene, 30, 61, [C.red, 0xffffff, C.yel]); const upd = L.floaters(scene, 20, 62);
    return t => {
      upd(t); const u = ease(t / 0.5); b.rotation.z = u * 1.35 + 0.05 * Math.sin(t * 9) * (1 - u); b.position.x = -0.05 * u; const p = clamp((t - 0.45) / 0.8); pud.visible = p > 0; pud.scale.set(0.05 + 1.0 * easeOut(p), 0.05 + 0.65 * easeOut(p), 1);
      const w = t - 1.05; st.visible = w > 0; st.position.set(0.1, 2.8 + 3 * (1 - back(w / 0.3)), 1.0); st.rotation.set(0, 0, -0.12 + 0.05 * Math.sin(t * 4)); st.scale.setScalar(w < 0.3 ? 1.5 - 0.5 * clamp(w / 0.3) : 1);
      fl(w > 0.28 && w < 0.45 ? 0.5 * (1 - (w - 0.28) / 0.17) : 0); fx(t, 1.33, 0.1, 2.8, 1.0);
      rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.4, ty: 2.45, tx: -0.2, lift: 0.8, shake: [1.33, 0.2] });
    };
  },
  async hb(ctx, d) {   // el frasco se vacía en un mes; la piedra sigue intacta
    const { scene } = ctx; const pl = pedestal(0x7d8aa0, 'FRASCO'), pr = pedestal(C.teal, 'PIEDRA'); pl.position.x = -1.0; pr.position.x = 0.7; scene.add(pl, pr);
    const gb = glassBottle(2.4); gb.position.set(-1.0, 0.56, 0); scene.add(gb); const g = await L.makeGeoda(2.35); g.position.set(0.7, 0.56, 0); scene.add(g);
    const mes = card(1.35, 0.7, '1 MES', C.red); mes.position.set(-1.0, 3.75, 0.3); scene.add(mes); const ck = L.check3D(0.36); ck.position.set(0.7, 3.75, 0.4); scene.add(ck);
    const rig = camRig(ctx);
    return t => {
      const u = ease((t - 0.2) / 1.5); gb.userData.liq.scale.y = Math.max(0.02, 1 - 0.97 * u); gb.rotation.y = 0.4 * Math.sin(t * 1.3);
      flipIn(mes, t, 0.3); popIn(ck, t, 1.4, 0.35, 0.36); ck.rotation.y = 0.3 * Math.sin(t * 3); g.rotation.y = 0.35 * Math.sin(t * 1.1);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.35 });
    };
  },
  async hc(ctx, d) {   // regalo que se abre: sale un frasco con X, cae, y sube la GEODA
    const { scene } = ctx; scene.background = L.gradientTexture(['#0f3b33', '#1b5a4b', '#2d7a5f']); ctx.floor.material.opacity = 0.35;
    const gf = gift(1.1); scene.add(gf); const b = L.makeRollon(1.5); scene.add(b); const X = L.cross3D(0.4); scene.add(X); const g = await L.makeGeoda(1.9); scene.add(g);
    const sn = snowFX(scene); const fx = burstFX(scene, 40, 71, [C.yel, 0xffffff, C.teal]); const rig = camRig(ctx);
    return t => {
      gf.position.set(0, 0, 0); gf.rotation.y = 0.4 + 0.2 * Math.sin(t); const lid = gf.userData.lid; const lu = clamp((t - 0.3) / 0.35); lid.position.set(-1.2 * easeOut(lu), 1.36 + 1.6 * easeOut(lu), 0.2 * lu); lid.rotation.z = 1.6 * easeOut(lu);
      const bu = clamp((t - 0.45) / 0.4); b.visible = t > 0.45 && t < 1.75; b.position.set(0, 0.9 + 1.7 * back(bu) - (t > 1.35 ? 6 * (t - 1.35) ** 2 : 0), 0.2); b.rotation.z = t > 1.35 ? (t - 1.35) * 4 : 0;
      popIn(X, t, 0.95, 0.25, 0.4); X.visible = t > 0.95 && t < 1.4; X.position.set(0, 2.75, 0.9);
      const gu = clamp((t - 1.55) / 0.5); g.visible = t > 1.55; g.position.set(0, 1.0 + 1.55 * back(gu), 0.2); g.rotation.y = 0.3 * Math.sin(t * 2); fx(t, 1.9, 0, 3.4, 0.4); sn(t);
      rig(t, { orb0: -0.3, orb: 0.1, drift: 0.05, push: 0.35, ty: 2.55, tx: 0 });
    };
  },
  async hd(ctx, d) {   // torre de frascos con moño que se derrumba: que no sea otro frasco
    const { scene } = ctx; const N = 10, r = seeded(81), tw = [];
    for (let i = 0; i < N; i++) { const b = i % 2 ? L.makeCan(1.05, [0x8fb3d6, 0xf2b8c6, 0xbfe8d9][i % 3], 'FRASCO') : L.makeRollon(1.0, [0xd9c6ef, 0xf6d98a, 0xbfe8d9][i % 3], 'FRASCO');
      const row = [0, 0, 0, 0, 1, 1, 1, 2, 2, 3][i], col = [0, 1, 2, 3, 0, 1, 2, 0, 1, 0][i]; const n = [4, 3, 2, 1][row];
      b.userData.p = [(col - (n - 1) / 2) * 0.66, row * 1.08]; b.userData.v = [(r() - 0.5) * 6, 2 + r() * 4, (r() - 0.2) * 3, (r() - 0.5) * 14]; scene.add(b); tw.push(b); }
    const bw = bow(1.1); scene.add(bw); const rig = camRig(ctx); const T = 1.15; const fx = burstFX(scene, 30, 82); const upd = L.floaters(scene, 20, 83);
    const gd = await L.makeGeoda(2.3); scene.add(gd); const bw2 = bow(0.5); scene.add(bw2); const fx2 = burstFX(scene, 36, 84, [C.yel, C.teal, 0xffffff]);
    return t => {
      tw.forEach((b, i) => { const [x, y] = b.userData.p; const w = Math.max(0, t - T - (3 - Math.floor(y / 1.08)) * 0.05); const [vx, vy, vz, sp] = b.userData.v;
        b.position.set(x + vx * w, y + vy * w - 9.8 * w * w, vz * w); b.rotation.set(sp * w * 0.3, 0, (t < T ? 0.03 * Math.sin(t * 20 + i) * clamp((t - 0.6) / 0.5) : sp * w)); b.visible = b.position.y > -4; });
      const w = Math.max(0, t - T); bw.position.set(0.3 * w * 3, 4.35 + 2 * w - 9 * w * w, 0.3); bw.rotation.z = -w * 5; fx(t, T, 0, 2.5, 0.5); upd(t);
      const gu = clamp((t - 1.75) / 0.35); gd.visible = t > 1.75; gd.position.set(0, 4 * (1 - gu) ** 2 + (gu >= 1 ? 0.12 * Math.abs(Math.sin((t - 2.1) * 9)) * Math.exp(-(t - 2.1) * 4) : 0), 0.3); gd.rotation.y = -0.3 + 0.35 * Math.sin(t * 1.4);
      bw2.visible = gd.visible; bw2.position.set(gd.position.x + 0.05, gd.position.y + 2.38, 0.85); bw2.rotation.y = gd.rotation.y; fx2(t, 2.1, 0, 1.5, 0.6);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.3, ty: 3.3, tx: 0, dist: 14, shake: [T, 0.2] });
    };
  },
  async b1(ctx, d) {   // tres frascos con su problema: se riega (charco), se acaba (medidor vacío), perfume (nube)
    const { scene } = ctx; const xs = [-1.2, 0, 1.2]; const bots = [L.makeRollon(1.9), glassBottle(1.9), L.makeCan(2.0)]; bots.forEach((b, i) => { b.position.x = xs[i]; scene.add(b); });
    const pud = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshPhysicalMaterial({ color: 0xbfe0f5, roughness: 0.05, transparent: true, opacity: 0.85, clearcoat: 1 })); pud.rotation.x = -Math.PI / 2; pud.position.set(-1.45, 0.01, 0.4); scene.add(pud);
    const cl = cloud(); scene.add(cl); const tags = ['SE RIEGA', 'SE ACABA', 'PERFUME'].map((s, i) => { const c = card(1.05, 0.5, s, [C.red, 0xe08a1e, 0xd0528a][i]); c.position.set(xs[i], 3.05, 0.4); scene.add(c); return c; });
    const T = [0.75, 1.85, 2.9]; const rig = camRig(ctx); const upd = L.floaters(scene, 20, 85);
    return t => {
      const u = ease((t - T[0] + 0.15) / 0.4); bots[0].rotation.z = u * 1.3; const p = clamp((t - T[0]) / 0.7); pud.visible = p > 0; pud.scale.set(0.05 + 0.6 * easeOut(p), 0.05 + 0.4 * easeOut(p), 1);
      bots[1].userData.liq.scale.y = Math.max(0.03, 1 - 0.97 * ease((t - T[1] + 0.1) / 0.7)); bots[1].rotation.y = 0.3 * Math.sin(t * 1.5);
      const c = clamp((t - T[2] + 0.1) / 0.6); cl.visible = c > 0; cl.scale.setScalar(0.1 + 0.6 * easeOut(c)); cl.position.set(1.2 + 0.2 * c, 2.1 + 0.4 * c, -0.3); bots[2].rotation.y = 0.4 * Math.sin(t * 1.2);
      tags.forEach((tg, i) => flipIn(tg, t, T[i])); upd(t); bots.forEach((b, i) => { if (i) b.position.y = 0.06 * Math.abs(Math.sin(t * 3 + i)); });
      rig(t, { orb0: 0.3, orb: 0.1, drift: -0.05, push: 0.4, ty: 2.35, tx: 0, lift: 0.8 });
    };
  },
  async b2(ctx, d) {   // GEODA, la piedra de verdad: sube con cristales girando alrededor y luz de estudio
    const { scene } = ctx; scene.background = L.gradientTexture(['#dff3ef', '#ffffff', '#e6f4fb']); const ped = pedestal(C.teal, 'PIEDRA'); scene.add(ped); const g = await L.makeGeoda(2.6); scene.add(g);
    const cr = []; for (let i = 0; i < 10; i++) { const c = L.crystal3D(0.16 + 0.06 * (i % 3), 0xffffff, 0.8); scene.add(c); cr.push(c); }
    const rg = ring(scene, C.teal); const fx = burstFX(scene, 40, 91, [C.teal, C.yel, 0xffffff]); const rig = camRig(ctx); const upd = L.floaters(scene, 20, 92);
    return t => {
      const u = back(clamp((t - 0.05) / 0.55)); g.position.set(0, 0.56 - 3 * (1 - u), 0); g.rotation.y = -0.35 + 0.7 * Math.sin(t * 0.9) * 0.5;
      cr.forEach((c, i) => { const a = t * 1.3 + i * 0.628; c.position.set(Math.sin(a) * 1.45, 1.3 + 0.18 * i + 0.1 * Math.sin(t * 2 + i), Math.cos(a) * 1.45); c.rotation.set(t * 2 + i, t * 1.5, 0); c.visible = t > 0.4; });
      const w = clamp((t - 0.55) / 0.6); rg.visible = w > 0 && w < 1; rg.position.set(0, 0.6, 0); rg.rotation.x = Math.PI / 2; rg.scale.setScalar(0.5 + 2.2 * w); rg.material.opacity = 1 - w;
      fx(t, 0.6, 0, 3.2, 0.3); upd(t); rig(t, { orb0: -0.3, orb: 0.16, orbF: 0.9, drift: 0.06, push: 0.55, ty: 2.55, tx: 0 });
    };
  },
  async b3(ctx, d) {   // un año: anillo de 12 meses + sello de 14 días de garantía
    const { scene } = ctx; const ped = pedestal(C.teal); ped.position.x = 0.35; scene.add(ped); const g = await L.makeGeoda(2.4); g.position.set(0.35, 0.56, 0); scene.add(g);
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); const ringG = new THREE.Group(); ringG.position.set(0.35, 3.5, 0); scene.add(ringG);
    M.forEach((m, i) => { const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 1.5, 0, Math.cos(a) * 1.5); m.rotation.y = a; ringG.add(m); }); ringG.rotation.x = 0.28;
    const se = seal14(); se.scale.setScalar(0.62); scene.add(se); const fx = burstFX(scene, 30, 93, [C.yel, C.teal, 0xffffff]); const rig = camRig(ctx); const tS = 2.2;
    return t => {
      ringG.rotation.y = -t * 1.7; const n = Math.floor(clamp((t - 0.15) / 1.8) * 12 + 1e-6); M.forEach((m, i) => m.userData.set(i < n)); ringG.scale.setScalar(Math.max(1e-3, back(t / 0.35)));
      const u = clamp((t - tS) / 0.45); se.visible = t > tS; se.position.set(-1.1, 1.8, 1.0); se.scale.setScalar(Math.max(1e-3, 0.62 * back(u))); se.rotation.set(0.1 * Math.sin(t * 2), (1 - easeOut(u)) * Math.PI * 2 + 0.25 * Math.sin(t * 1.6), 0);
      g.rotation.y = 0.3 * Math.sin(t * 1.2); fx(t, tS + 0.4, -1.1, 1.8, 1.0);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.35, tx: 0, ty: 2.8 });
    };
  },
  k6: (ctx, d) => S305.k6(ctx, d),
  async k2(ctx, d) {   // Navidad: GEODA con moño rojo entre regalos, nieve y luces
    const { scene } = ctx; scene.background = L.gradientTexture(['#0f3b33', '#1b5a4b', '#2d7a5f']); ctx.floor.material.opacity = 0.35;
    const g = await L.makeGeoda(2.4); g.position.set(0.55, 0, 0.6); scene.add(g); const bw = bow(0.55); scene.add(bw);
    const gifts = [[-1.2, 0, -0.4, 0.75], [-0.35, 0, -1.0, 0.6], [1.5, 0, -0.8, 0.55]].map(([x, y, z, s]) => { const gf = gift(s); gf.position.set(x, y, z); gf.rotation.y = (x * 0.7); scene.add(gf); return gf; });
    const lights = inst(26, new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffe08a })); scene.add(lights);
    const sn = snowFX(scene, 140, 95); const rig = camRig(ctx);
    return t => {
      g.rotation.y = -0.3 + 0.35 * Math.sin(t * 1.1); bw.position.set(0.55 + 0.1, 2.05, 1.15); bw.rotation.set(0, g.rotation.y, 0.05 * Math.sin(t * 3));
      gifts.forEach((gf, i) => { gf.position.y = 0.04 * Math.abs(Math.sin(t * 3 + i)); });
      for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2; setInst(lights, i, -0.2 + Math.sin(a + t * 0.4) * 2.4, 3.3 + 0.35 * Math.sin(a * 3), -1.6 + Math.cos(a + t * 0.4) * 0.6, 0.7 + 0.5 * Math.abs(Math.sin(t * 4 + i))); } lights.instanceMatrix.needsUpdate = true;
      sn(t); rig(t, { orb0: -0.25, orb: 0.08, drift: 0.04, push: 0.35, ty: 2.3, tx: 0, lift: 0.9 });
    };
  },
};
