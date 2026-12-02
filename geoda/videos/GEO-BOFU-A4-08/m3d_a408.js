// A4-08 (POV · tu único desodorante del año) · escena 3D local: 'Pasa febrero… pasa junio… pasa octubre…'
// Un calendario de pared pasa las hojas (FEBRERO, JUNIO, OCTUBRE) y la GEODA sigue en su pedestal. Sin cifras.
import * as L from './lib.js';
import { canvasTex, fitText, pedestal, camRig, burstFX, popIn } from './a305.js';
const AQUA = 0x16a596;   // aguamarina del sello (Camilo, 2-dic)
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp } = L; const back_ = back;

function pageTex(month, color) {
  return canvasTex(512, 560, (c, W, H) => {
    c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(0, 0, W, H, 36); c.fill();
    c.fillStyle = color; c.beginPath(); c.roundRect(0, 0, W, 150, [36, 36, 0, 0]); c.fill();
    c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, month, W - 60, 92); c.fillText(month, W / 2, 80);
    c.fillStyle = '#c9ced6'; for (let r = 0; r < 5; r++) for (let k = 0; k < 7; k++) { c.beginPath(); c.roundRect(34 + k * 64, 190 + r * 70, 44, 44, 10); c.fill(); }
  });
}
function page(month, color) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 2.3), new THREE.MeshStandardMaterial({ map: pageTex(month, color), roughness: 0.6, side: THREE.DoubleSide }));
  m.position.y = -1.15; m.castShadow = true; g.add(m); return g;   // pivote arriba (la hoja cae desde la argolla)
}

export const S = {
  async b2(ctx, d) {
    const { scene } = ctx; scene.background = L.gradientTexture(['#e6f5f1', '#ffffff', '#fff3d6']);
    const board = new THREE.Mesh(new RoundedBoxGeometry(2.3, 2.6, 0.12, 4, 0.08), new THREE.MeshPhysicalMaterial({ color: C.navy, roughness: 0.4, clearcoat: 1 }));
    board.position.set(-0.5, 2.75, -0.4); board.scale.setScalar(0.85); board.castShadow = true; scene.add(board);
    const months = [['FEBRERO', '#14a6a0'], ['JUNIO', '#e8a33c'], ['OCTUBRE', '#e2572e']].map(([m, c]) => { const p = page(m, c); p.position.set(-0.5, 3.85, -0.3); p.scale.setScalar(0.85); scene.add(p); return p; });
    const ped = pedestal(C.teal, '1 AÑO'); ped.position.set(1.15, 0, 0.5); ped.scale.setScalar(0.85); scene.add(ped);
    const g = await L.makeGeoda(1.9); g.position.set(1.15, 0.47, 0.5); scene.add(g);
    const fx = burstFX(scene, 30, 52, [C.yel, C.teal, 0xffffff]); const upd = L.floaters(scene, 14, 64); const rig = camRig(ctx);
    const T = [0.0, 1.05, 2.1];   // hojas: 'febrero', 'junio', 'octubre' (voz B2)
    return t => {
      months.forEach((p, i) => { const u = clamp((t - T[i]) / 0.35); p.visible = t >= T[i] - 0.01; p.rotation.x = -Math.PI * 0.55 * (1 - easeOut(u)); p.position.z = -0.3 + 0.02 * i; });
      g.rotation.y = -0.3 + 0.3 * Math.sin(t * 1.2); g.position.y = 0.47 + 0.04 * Math.sin(t * 2.4);
      const k = T.filter(x => t >= x).length - 1; fx(t, T[Math.max(0, k)] + 0.25, 1.15, 2.3, 0.6);
      upd(t); rig(t, { orb0: -0.25, orb: 0.07, drift: 0.03, push: 0.35, ty: 2.3, tx: 0.3, lift: 0.7, dist: 12.0 });
    };
  },
  async sello(ctx, d) {   // sello '14 días de garantía' (A4-08 v2): '14' en blanco sólido sobre fondo aguamarina (el 3D del A3-07 dejaba el 4 hueco)
    const { scene } = ctx; const ped = pedestal(C.teal); ped.position.x = 0.85; scene.add(ped); const g = await L.makeGeoda(2.3); g.position.set(0.85, 0.56, 0); scene.add(g);
    const seal = new THREE.Group();
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.24, 64), new THREE.MeshPhysicalMaterial({ color: AQUA, roughness: 0.35, clearcoat: 1 }));
    disc.rotation.x = Math.PI / 2; seal.add(disc);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 16, 64), new THREE.MeshPhysicalMaterial({ color: C.yel, metalness: 0.4, roughness: 0.25, clearcoat: 1 })); seal.add(rim);
    const num = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.95), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(768, 486, (c, W, H) => {
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 380px GeodaFont';
      c.fillStyle = 'rgba(10,90,84,0.55)'; c.fillText('14', W / 2 + 12, H / 2 + 26);   // sombra
      c.fillStyle = '#ffffff'; c.fillText('14', W / 2, H / 2 + 12); }) }));
    num.position.set(0, 0.16, 0.125); seal.add(num);
    const face = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 0.42), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(512, 144, (c, W, H) => {
      c.fillStyle = '#ffd23f'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, 'DÍAS DE GARANTÍA', W - 24, 70); c.fillText('DÍAS DE GARANTÍA', W / 2, H / 2 + 4); }) }));
    face.position.set(0, -0.5, 0.125); seal.add(face);
    const back = num.clone(); back.rotation.y = Math.PI; back.position.z = -0.125; seal.add(back);   // también se ve al girar
    seal.traverse(o => o.castShadow = true); seal.position.set(-0.62, 2.4, 0.6); scene.add(seal);
    const fx = burstFX(scene, 34, 51, [C.yel, AQUA, 0xffffff]); const rig = camRig(ctx);
    return t => {
      const u = clamp((t - 0.05) / 0.45); seal.scale.setScalar(Math.max(1e-3, 0.35 + 0.65 * back_(u))); seal.rotation.set(0.2 * Math.sin(t * 2), (1 - easeOut(u)) * Math.PI * 2 + 0.3 * Math.sin(t * 1.6), 0.08 * Math.sin(t * 2.5));
      seal.position.y = 2.4 + 0.08 * Math.sin(t * 2.2); fx(t, 0.45, -0.62, 2.4, 0.8); g.rotation.y = 0.3 * Math.sin(t * 1.2);
      rig(t, { orb0: 0.3, orb: 0.08, drift: -0.04, push: 0.35, ty: 2.5, tx: -0.1, lift: 0.7 });
    };
  },
};
