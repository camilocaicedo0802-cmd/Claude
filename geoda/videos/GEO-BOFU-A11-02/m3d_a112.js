// A11-02 (UGC familia, BOFU) · insertos 3D (regla 49): hook A y B1 (cinco piedras, una con el nombre de cada uno),
// B2 (paga 3, lleva 5), B3 (cada piedra dura un año), B4b (sello de 14 días, como el del A3-07 pero con la GEODA
// más al centro para que la etiqueta no se corte) y hook D (cinco regalos de Navidad que se abren).
// Las GEODA giran máx. ~17° para que la etiqueta real se lea siempre. Acción de ~600 px hacia abajo.
import * as L from './lib.js';
import { canvasTex, fitText, card, pedestal, camRig, burstFX, snowFX, gift, monthTile, popIn } from './a305.js';
const { THREE, RoundedBoxGeometry, C, easeOut, back, clamp } = L;
const bath = ['#e6f4f1', '#ffffff', '#f4eee4'];
const NAMES = ['PAPÁ', 'MAMÁ', 'SAMU', 'SOFI', 'ABUE'], COLS = [0x2f6fb8, 0xe07a9a, C.teal, 0xf2b53a, 0x8e6fd1];
const POS = [[-1.3, 0, 0.75], [0, 0, 0.75], [1.3, 0, 0.75], [-0.65, 0.95, -0.55], [0.65, 0.95, -0.55]];   // 3 adelante y 2 atrás, sobre un escalón
const hop = (t, t0) => t > t0 ? 0.12 * Math.abs(Math.sin((t - t0) * 10)) * Math.exp(-(t - t0) * 5) : 0;

function stepBox(scene, color = 0xffffff) {
  const s = new THREE.Mesh(new RoundedBoxGeometry(3.3, 0.95, 1.15, 4, 0.08), new THREE.MeshPhysicalMaterial({ color, roughness: 0.35, clearcoat: 0.6 }));
  s.position.set(0, 0.475, -0.55); s.castShadow = s.receiveShadow = true; scene.add(s); return s;
}
async function family(scene, h = 1.5) {
  stepBox(scene); const G = [], P = [];
  for (let i = 0; i < 5; i++) { const p = pedestal(COLS[i], NAMES[i]); p.scale.setScalar(0.6); p.position.set(...POS[i]); scene.add(p); P.push(p); const g = await L.makeGeoda(h); scene.add(g); G.push(g); }
  return { G, P };
}

export const S = {
  async ha(ctx, d) {   // cinco GEODA caen una por una en su pedestal con nombre: una piedra para cada uno
    const { scene } = ctx; scene.background = L.gradientTexture(bath); const { G, P } = await family(scene);
    const fx = G.map((_, i) => burstFX(scene, 14, 60 + i, [COLS[i], C.yel, 0xffffff])); const rig = camRig(ctx);
    const T0 = [0.04, 0.2, 0.36, 0.56, 0.72];
    return t => {
      G.forEach((g, i) => { const [x, y, z] = POS[i]; const u = clamp((t - T0[i]) / 0.3); g.visible = t >= T0[i];
        g.position.set(x, y + 0.34 + 4.2 * (1 - u) ** 2 + hop(t, T0[i] + 0.3), z); g.rotation.y = -0.1 + 0.18 * Math.sin(t * 1.5 + i);
        fx[i](t, T0[i] + 0.3, x, y + 0.6, z + 0.3); P[i].position.y = y + (t > T0[i] + 0.27 && t < T0[i] + 0.45 ? -0.05 : 0); });
      rig(t, { orb0: -0.32, orb: 0.07, drift: 0.04, push: 0.3, ty: 2.0, tx: 0, lift: 1.1, dist: 13.2 });
    };
  },
  async b1(ctx, d) {   // las cinco ya están: saltan en ola, una por una (la cámara entra por el otro lado)
    const { scene } = ctx; scene.background = L.gradientTexture(bath); const { G } = await family(scene);
    const fx = burstFX(scene, 30, 71, [C.teal, C.yel, 0xffffff]); const rig = camRig(ctx);
    return t => {
      G.forEach((g, i) => { const [x, y, z] = POS[i]; const w = Math.max(0, Math.sin((t - 0.15 - i * 0.22) * 6.5)); const on = t > 0.15 + i * 0.22 && t < 0.15 + i * 0.22 + Math.PI / 6.5;
        g.position.set(x, y + 0.34 + (on ? 0.42 * w : 0), z); g.rotation.y = 0.1 + 0.18 * Math.sin(t * 1.6 + i); });
      fx(t, 1.35, 0, 1.4, 0.4); rig(t, { orb0: 0.34, orb: 0.07, drift: -0.045, push: 0.32, ty: 2.0, tx: 0, lift: 1.1, dist: 13.2 });
    };
  },
  async b2(ctx, d) {   // paga 3, lleva 5: tres GEODA al centro y, en 'lleva cinco', caen dos más a los lados
    const { scene } = ctx; scene.background = L.gradientTexture(bath);
    const xs = [-1.36, -0.68, 0, 0.68, 1.36], G = []; for (let i = 0; i < 5; i++) { const g = await L.makeGeoda(1.3); scene.add(g); G.push(g); }
    const base = new THREE.Mesh(new RoundedBoxGeometry(3.7, 0.3, 1.3, 4, 0.08), new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.3, clearcoat: 1 })); base.position.set(0, 0.15, 0); base.castShadow = base.receiveShadow = true; scene.add(base);
    // tarjetas 3D: el texto 3D (text3D) deja en blanco las letras con hueco (P, A)
    const t3 = card(2.3, 0.78, 'PAGA 3', C.navy, { size: 150 }), t5 = card(2.6, 0.86, 'LLEVA 5', C.teal, { size: 165 }); scene.add(t3); scene.add(t5);
    const fx = [burstFX(scene, 20, 81, [C.yel, C.teal, 0xffffff]), burstFX(scene, 20, 82, [C.yel, C.teal, 0xffffff])]; const rig = camRig(ctx);
    const T1 = Math.max(1.0, d * 0.58);   // 'lleva cinco'
    return t => {
      G.forEach((g, i) => { const mid = i >= 1 && i <= 3; const t0 = mid ? 0.05 + (i - 1) * 0.1 : T1 + (i === 0 ? 0 : 0.14); const u = clamp((t - t0) / (mid ? 0.25 : 0.3)); g.visible = t >= t0;
        g.position.set(xs[i], 0.3 + (mid ? 0 : 4.0 * (1 - u) ** 2) + hop(t, t0 + 0.3), 0.1); g.scale.setScalar(mid ? Math.max(1e-3, back(u)) : 1); g.rotation.y = -0.1 + 0.16 * Math.sin(t * 1.6 + i); });
      popIn(t3, t, 0.12, 0.25); t3.visible = t >= 0.12 && t < T1; t3.position.set(0, 2.35, 0.3); t3.rotation.y = 0.15 * Math.sin(t * 2.5);
      popIn(t5, t, T1, 0.25); t5.position.set(0, 2.35, 0.3); t5.rotation.y = 0.15 * Math.sin(t * 2.5);
      fx[0](t, T1 + 0.3, xs[0], 0.9, 0.4); fx[1](t, T1 + 0.44, xs[4], 0.9, 0.4);
      rig(t, { orb0: -0.28, orb: 0.06, drift: 0.035, push: 0.28, ty: 1.7, tx: 0, lift: 1.0, dist: 13.6, shake: [T1 + 0.3, 0.1] });
    };
  },
  async b3(ctx, d) {   // cada piedra te dura un año: la GEODA en su pedestal '1 AÑO' y un anillo de 12 meses que gira
    const { scene } = ctx; scene.background = L.gradientTexture(['#e6f5f1', '#ffffff', '#fff3d6']);
    const ped = pedestal(C.teal, '1 AÑO'); scene.add(ped); const g = await L.makeGeoda(2.3); scene.add(g);
    const M = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC'].map(monthTile); const rg = new THREE.Group(); scene.add(rg);
    M.forEach((m, i) => { const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 1.75, 0, Math.cos(a) * 1.75); m.rotation.y = a; m.scale.setScalar(0.82); m.userData.set(true); rg.add(m); }); rg.rotation.x = 0.12;
    const fx = burstFX(scene, 30, 91, [C.yel, C.teal, 0xffffff]); const rig = camRig(ctx);
    return t => {
      const u = clamp((t - 0.03) / 0.3); g.position.set(0, 0.56 + 1.6 * (1 - u) ** 2 + hop(t, 0.33), 0); g.rotation.y = -0.1 + 0.18 * Math.sin(t * 1.4);
      const ru = clamp((t - 0.25) / 0.4); rg.visible = t > 0.25; rg.scale.setScalar(Math.max(1e-3, back(ru))); rg.position.set(0, 0.42, 0); rg.rotation.y = -t * 1.6;
      fx(t, 0.33, 0, 1.6, 0.5); rig(t, { orb0: 0.28, orb: 0.07, drift: -0.04, push: 0.35, ty: 1.9, tx: 0, lift: 1.0 });
    };
  },
  async b4(ctx, d) {   // sello de 14 días que gira y se clava junto a la GEODA (etiqueta completa en cuadro)
    // v2 (Camilo): la cara del sello es plana, fondo aguamarina con '14' y 'DÍAS DE GARANTÍA' en blanco (text3D dejaba el 4
    // con huecos de otro color) y sin confeti por delante del número.
    const { scene } = ctx; scene.background = L.gradientTexture(bath); const ped = pedestal(C.teal); ped.position.x = 0.72; scene.add(ped); const g = await L.makeGeoda(2.2); g.position.set(0.72, 0.56, 0); scene.add(g);
    const AQUA = '#19b8ae';
    const seal = new THREE.Group(); const disc = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.24, 64), new THREE.MeshStandardMaterial({ color: AQUA, roughness: 0.6 }));
    disc.rotation.x = Math.PI / 2; seal.add(disc); const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 16, 64), new THREE.MeshPhysicalMaterial({ color: C.yel, metalness: 0.4, roughness: 0.25, clearcoat: 1 })); seal.add(rim);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.95, 64), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 1024, (c, W, H) => {
      c.fillStyle = AQUA; c.fillRect(0, 0, W, H); c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = '900 500px GeodaFont'; c.fillText('14', W / 2, H * 0.42); fitText(c, 'DÍAS DE GARANTÍA', W * 0.74, 96); c.fillText('DÍAS DE GARANTÍA', W / 2, H * 0.745); }) }));
    face.position.z = 0.125; seal.add(face); seal.traverse(o => o.castShadow = true); scene.add(seal);
    const upd = L.floaters(scene, 14, 53); const rig = camRig(ctx);
    return t => {
      const u = clamp((t - 0.05) / 0.45); seal.scale.setScalar(Math.max(1e-3, 0.86 * (0.35 + 0.65 * back(u)))); seal.rotation.set(0.12 * Math.sin(t * 2), (1 - easeOut(u)) * Math.PI * 2 + 0.2 * Math.sin(t * 1.6), 0.06 * Math.sin(t * 2.5));
      seal.position.set(-0.78, 2.3 + 0.08 * Math.sin(t * 2.2), 0.6); g.rotation.y = -0.08 + 0.16 * Math.sin(t * 1.2);
      upd(t); rig(t, { orb0: 0.25, orb: 0.06, drift: -0.03, push: 0.3, ty: 2.3, tx: 0, lift: 0.7, dist: 13.6, shake: [0.45, 0.1] });
    };
  },
  async hd(ctx, d) {   // Navidad: cinco regalos se abren uno por uno y de cada uno sube una GEODA
    const { scene } = ctx; scene.background = L.gradientTexture(['#0f3b33', '#1b5a4b', '#2d7a5f']); ctx.floor.material.opacity = 0.35;
    stepBox(scene, 0xf3ede3); const GF = [], G = [];
    for (let i = 0; i < 5; i++) { const gf = gift(0.5); gf.position.set(...POS[i]); gf.rotation.y = 0.25 * (i % 2 ? 1 : -1); scene.add(gf); GF.push(gf); const g = await L.makeGeoda(1.25); scene.add(g); G.push(g); }
    const sn = snowFX(scene); const fx = G.map((_, i) => burstFX(scene, 12, 100 + i, [C.yel, 0xffffff, C.teal])); const rig = camRig(ctx);
    const T0 = [0.55, 0.8, 1.05, 1.3, 1.55];
    return t => {
      GF.forEach((gf, i) => { const [x, y, z] = POS[i]; const lid = gf.userData.lid; const lu = clamp((t - T0[i]) / 0.3); const sgn = i % 2 ? 1 : -1;
        gf.position.y = y + 0.04 * Math.abs(Math.sin(t * 9 + i)) * (t < T0[i] ? 1 : 0);
        lid.position.set(sgn * 1.5 * easeOut(lu), 1.36 + 1.9 * easeOut(lu) - 2.4 * lu * lu, -0.6 * lu); lid.rotation.z = -sgn * 1.9 * easeOut(lu);
        const g = G[i]; const gu = clamp((t - T0[i] - 0.1) / 0.4); g.visible = t > T0[i] + 0.1; g.position.set(x, y + 0.1 + 0.62 * back(gu) + hop(t, T0[i] + 0.5), z); g.rotation.y = -0.1 + 0.18 * Math.sin(t * 1.5 + i);
        fx[i](t, T0[i] + 0.15, x, y + 1.0, z + 0.3); });
      sn(t); rig(t, { orb0: -0.3, orb: 0.07, drift: 0.04, push: 0.3, ty: 2.0, tx: 0, lift: 1.1, dist: 13.2 });
    };
  },
};
