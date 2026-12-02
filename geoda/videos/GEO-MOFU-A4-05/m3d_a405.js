// A4-05 (Podcast · 1 piedra dura 1 año) · escena 3D local del cuidado n.º 4: 'que no se te caiga, porque se parte'.
// La GEODA cae en cámara lenta hacia el piso de baldosas, se congela a centímetros del piso (bullet time) y salta la señal de alerta.
// La piedra NO se rompe en pantalla (producto real intacto); solo se advierte.
import * as L from './lib.js';
import { canvasTex, camRig, warnSign, popIn } from './a305.js';
const { THREE, C, ease, easeOut, back, clamp, seeded } = L;

function tiles(scene) {   // piso de baldosas blancas de baño con juntas grises
  const tex = canvasTex(1024, 1024, (c, W, H) => {
    c.fillStyle = '#c9d3d6'; c.fillRect(0, 0, W, H); const n = 4, s = W / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const g = c.createLinearGradient(i * s, j * s, (i + 1) * s, (j + 1) * s); const v = 246 - ((i * 7 + j * 13) % 5) * 3;
      g.addColorStop(0, `rgb(${v},${v + 2},${v + 3})`); g.addColorStop(1, `rgb(${v - 10},${v - 7},${v - 5})`);
      c.fillStyle = g; c.fillRect(i * s + 6, j * s + 6, s - 12, s - 12);
    }
  });
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(20, 20);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true; scene.add(m); return m;
}

export const S = {
  async b6(ctx, d) {
    const { scene } = ctx; scene.background = L.gradientTexture(['#8fa7b1', '#c3d3d9', '#e9f0f2']); scene.environmentIntensity = 0.55; ctx.floor.visible = false; tiles(scene); scene.fog = new THREE.Fog(0xc9d7dc, 13, 34);
    const h = 2.3; const geo = await L.makeGeoda(h); geo.position.y = -h / 2; const g = new THREE.Group(); g.add(geo); scene.add(g);   // pivote en el centro
    const ws = warnSign(0.9); scene.add(ws);
    const rig = camRig(ctx); const tF = 1.2;   // momento en que queda 'congelada' a centímetros del piso
    return t => {
      // caída: rápida al inicio, cámara lenta al acercarse al piso, casi quieta desde tF (no toca el piso)
      const u = clamp(t / tF); const y = 7.2 - 5.4 * easeOut(u) - 0.05 * clamp((t - tF) / 2);
      g.position.set(0.85 - 0.35 * u, y, 0.3);
      const k = easeOut(u) + 0.03 * Math.max(0, t - tF);   // termina con la etiqueta hacia la cámara, inclinada
      g.rotation.set(0.15 + 0.9 * (1 - k), -2.6 * (1 - k) - 0.15, 0.55 * k - 0.6 * (1 - k));
      popIn(ws, t, tF + 0.1, 0.35, 0.75); ws.position.set(-0.85, 1.45 + 0.06 * Math.sin(t * 5), 0.9);
      ws.rotation.z = t > tF + 0.1 ? 0.22 * Math.sin((t - tF - 0.1) * 16) * Math.exp(-(t - tF - 0.1) * 2.2) : 0; ws.rotation.y = -0.3 + 0.2 * Math.sin(t * 2);
      // cámara: baja con la piedra y, al congelarse, órbita tipo bullet time
      rig(t, { orb0: -0.15, orb: 0.04, drift: t > tF ? 0.12 : 0.0, push: 0.3, push0: 0.08, ty: 2.25 + 2.4 * (1 - ease(u)), tx: 0.0, lift: 0.7, dist: 13.5, shake: [tF + 0.1, 0.07] });
    };
  },
};
