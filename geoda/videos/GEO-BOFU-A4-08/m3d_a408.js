// A4-08 (POV · tu único desodorante del año) · escena 3D local: 'Pasa febrero… pasa junio… pasa octubre…'
// Un calendario de pared pasa las hojas (FEBRERO, JUNIO, OCTUBRE) y la GEODA sigue en su pedestal. Sin cifras.
import * as L from './lib.js';
import { canvasTex, fitText, pedestal, camRig, burstFX, popIn } from './a305.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp } = L;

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
};
