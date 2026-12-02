// A4-06 (UGC avatar · Paga 2 lleva 3) · escena 3D local del Hook B: un dedo presiona un botón gigante '2 = 3' (frame 1)
// y salen dos GEODA + una tercera de regalo con destello. Sin precios.
import * as L from './lib.js';
import { canvasTex, fitText, camRig, burstFX, popIn, ring } from './a305.js';
const { THREE, RoundedBoxGeometry, C, ease, easeOut, back, clamp } = L;

function bigButton() {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new RoundedBoxGeometry(3.4, 0.7, 3.4, 6, 0.25), new THREE.MeshPhysicalMaterial({ color: C.teal, roughness: 0.35, clearcoat: 1 }));
  base.position.y = 0.35; base.castShadow = true; base.receiveShadow = true; g.add(base);
  const ringM = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.25, 64), new THREE.MeshPhysicalMaterial({ color: 0xf4f4f4, roughness: 0.3, metalness: 0.2, clearcoat: 1 }));
  ringM.position.y = 0.8; g.add(ringM);
  const cap = new THREE.Group(); cap.position.y = 0.95; g.add(cap);
  const capM = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.3, 0.55, 64), new THREE.MeshPhysicalMaterial({ color: C.red, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1 }));
  capM.position.y = 0.27; capM.castShadow = true; cap.add(capM);
  const tex = canvasTex(512, 512, (c, W, H) => {
    c.fillStyle = '#e22e2e'; c.beginPath(); c.arc(W / 2, H / 2, W / 2, 0, 7); c.fill();
    c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle'; fitText(c, '2 = 3', 400, 190); c.fillText('2 = 3', W / 2, H / 2 + 10);
  });
  const top = new THREE.Mesh(new THREE.CircleGeometry(1.24, 64), new THREE.MeshBasicMaterial({ map: tex })); top.rotation.x = -Math.PI / 2; top.position.y = 0.552; cap.add(top);
  g.userData.cap = cap; return g;
}
function finger() {
  const g = new THREE.Group(); const skin = new THREE.MeshPhysicalMaterial({ color: 0xd9a27f, roughness: 0.55, sheen: 0.4 });
  const f = new THREE.Mesh(new THREE.CapsuleGeometry(0.34, 2.4, 10, 24), skin); f.position.y = 1.5; f.castShadow = true; g.add(f);
  const nail = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xf3d6cc, roughness: 0.2, clearcoat: 1 }));
  nail.scale.set(0.85, 0.35, 1.0); nail.position.set(0, 0.42, 0.24); g.add(nail);
  const knuckle = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.03, 8, 32, Math.PI), skin); knuckle.position.set(0, 1.35, 0.2); knuckle.rotation.y = Math.PI / 2; g.add(knuckle);
  return g;   // la punta del dedo está en y≈0 del grupo
}

export const S = {
  async hb(ctx, d) {
    const { scene } = ctx; scene.background = L.gradientTexture(['#fff3d6', '#ffffff', '#e6f5f1']);
    const btn = bigButton(); btn.position.set(0, 0, 0.6); scene.add(btn);
    const fg = finger(); scene.add(fg);
    const T = [[-1.45, 2.3, 0.3], [0, 2.6, 0.0], [1.45, 2.3, 0.3]];
    const geos = []; for (let i = 0; i < 3; i++) { const g = await L.makeGeoda(1.4); scene.add(g); geos.push(g); }
    const fx = burstFX(scene, 40, 46, [C.yel, C.teal, 0xffffff, C.red]); const rg = ring(scene, C.yel); const upd = L.floaters(scene, 14, 61);
    const rig = camRig(ctx); const tP = 0.18;   // momento del clic
    return t => {
      // dedo: ya está sobre el botón en el frame 1, presiona y se va hacia arriba
      const press = t < tP ? ease(t / tP) : t < tP + 0.22 ? 1 : 1 - easeOut((t - tP - 0.22) / 0.3);
      const away = 7 * ease(clamp((t - tP - 0.3) / 0.5));
      fg.position.set(0.3, 1.3 + 0.75 * (1 - press) + away, 0.85); fg.rotation.set(0.35, 0, -0.35);
      btn.userData.cap.position.y = 0.95 - 0.26 * press;
      // GEODA: salen del botón y se acomodan en fila arriba; la tercera (de regalo) un instante después, con destello
      geos.forEach((g, i) => {
        const t0 = tP + 0.12 + (i === 2 ? 0.4 : i * 0.12); const u = clamp((t - t0) / 0.45); g.visible = t >= t0;
        const k = back(u), [x, y, z] = T[i];
        g.position.set(x * k, 1.0 + (y - 1.0) * k + 0.06 * Math.sin(t * 3 + i) - 0.7, z * k + 0.6 * (1 - k));
        g.scale.setScalar(Math.max(1e-3, 0.3 + 0.7 * easeOut(u))); g.rotation.set(0, -0.2 + 0.25 * Math.sin(t * 1.4 + i) + (1 - u) * 3, 0);
      });
      const w = clamp((t - tP - 0.75) / 0.6); rg.visible = w > 0 && w < 1; rg.position.set(1.45, 2.3, 0.3); rg.scale.setScalar(0.4 + 1.6 * w); rg.material.opacity = 1 - w;
      fx(t, tP + 0.05, 0, 1.6, 0.6); upd(t);
      rig(t, { orb0: 0.25, orb: 0.06, drift: -0.03, push: 0.4, push0: 0.15, ty: 1.9, tx: 0, lift: 2.6, dist: 13.5, shake: [tP, 0.12] });
    };
  },
};
