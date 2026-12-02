// A11-01 (UGC mamá) · cierre K7 '1 piedra = 1 año' en 3D: la misma escena del A4-01, pero la GEODA casi no gira
// (máx. ~18°) para que la etiqueta se lea completa durante todo el cierre.
import * as L from './lib.js';
import { pedestal, camRig, popIn } from './a305.js';
const { C } = L;
export const S = {
  async k7(ctx, d) {   // la GEODA real al centro-izquierda y los frascos genéricos se tachan uno a uno
    const { scene } = ctx; scene.background = L.gradientTexture(['#e6f5f1', '#ffffff', '#fff3d6']);
    const ped = pedestal(C.teal, '1 AÑO'); ped.position.set(-0.75, 0, 0.6); scene.add(ped);
    const g = await L.makeGeoda(2.5); g.position.set(-0.75, 0.56, 0.6); scene.add(g);
    const xs = [], bots = [];
    for (let i = 0; i < 6; i++) {
      const b = L.makeRollon(0.95, [0xd9c6ef, 0xf6d98a, 0xbfe8d9, 0xf2b8c6, 0x8fb3d6, 0xd9c6ef][i], 'FRASCO');
      b.position.set(0.55 + (i % 3) * 0.62, Math.floor(i / 3) * 1.25, -0.4 - Math.floor(i / 3) * 0.2); scene.add(b); bots.push(b);
      const x = L.cross3D(0.2); scene.add(x); xs.push(x);
    }
    const upd = L.floaters(scene, 16, 72); const rig = camRig(ctx);
    return t => {
      g.rotation.y = -0.12 + 0.2 * Math.sin(t * 1.1);
      bots.forEach((b, i) => {
        b.rotation.y = 0.2 * Math.sin(t * 2 + i); const x = xs[i]; popIn(x, t, 0.5 + i * 0.28, 0.25, 0.2);
        x.position.set(b.position.x, b.position.y + 0.55, b.position.z + 0.45); x.rotation.y = 0.3 * Math.sin(t * 3 + i);
        if (t > 0.5 + i * 0.28 + 0.3) b.traverse(o => { if (o.material && o.material.color && !o.userData.dim) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.45; o.userData.dim = 1; } });
      });
      upd(t); rig(t, { orb0: -0.25, orb: 0.07, drift: 0.04, push: 0.35, ty: 2.25, tx: 0.1, lift: 1.0 });
    };
  },
};
