// Alat dasar: material toon, outline, bentuk 3D, dan kanvas tekstur.
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export { T };
export const TINTA = '#1b1626';
export const FONT = '"Arial Black","Archivo Black","Inter",sans-serif';

const gradasi = new T.DataTexture(new Uint8Array([150, 205, 246, 255]), 4, 1, T.RedFormat);
gradasi.minFilter = gradasi.magFilter = T.LinearFilter; gradasi.needsUpdate = true;

// Tebal garis konstan di layar: digeser di ruang kamera, sebanding dengan jarak.
export const bahanGaris = new T.ShaderMaterial({
  side: T.BackSide, uniforms: { tebal: { value: 0.0021 }, warna: { value: new T.Color(TINTA) } },
  vertexShader: `uniform float tebal; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.);
    mv.xyz+=normalize(normalMatrix*normal)*tebal*-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 warna; void main(){ gl_FragColor=vec4(warna,1.);\n#include <colorspace_fragment>\n}`,
});

const simpanan = new Map();
const ingat = (k, f) => { if (!simpanan.has(k)) simpanan.set(k, f()); return simpanan.get(k); };

export function gelap(c, f = 0.75) { return '#' + new T.Color(c).multiplyScalar(f).getHexString(); }
export function terang(c, f = 0.3) { const h = {}; new T.Color(c).getHSL(h, T.SRGBColorSpace); return '#' + new T.Color().setHSL(h.h, h.s, h.l + (1 - h.l) * f, T.SRGBColorSpace).getHexString(); }

export function bahan(c, o = {}) {
  if (c?.isMaterial || Array.isArray(c)) return c;
  if (c?.isTexture) return new T.MeshToonMaterial({ map: c, gradientMap: gradasi, transparent: !!o.tembus, side: o.dua ? T.DoubleSide : T.FrontSide });
  return ingat(`m${c}${o.nyala || ''}${o.bening || ''}${o.dua || ''}`, () => o.nyala
    ? new T.MeshBasicMaterial({ color: c })
    : new T.MeshToonMaterial({ color: c, gradientMap: gradasi, transparent: !!o.bening, opacity: o.bening || 1, depthWrite: !o.bening, side: o.dua ? T.DoubleSide : T.FrontSide }));
}

const hull = new WeakMap();
function geoGaris(g) {
  if (!hull.has(g)) {
    let h = new T.BufferGeometry(); h.setAttribute('position', g.attributes.position.clone());
    if (g.index) h.setIndex(g.index.clone());
    h = mergeVertices(h, 1e-4); h.computeVertexNormals(); hull.set(g, h);
  }
  return hull.get(g);
}
export function pasang(p, geo, c, x = 0, y = 0, z = 0, o = {}) {
  const m = new T.Mesh(geo, bahan(c, o));
  m.position.set(x, y, z);
  if (o.rot) m.rotation.set(...o.rot);
  if (o.skala) m.scale.set(...o.skala);
  const kaca = o.bening || (m.material.transparent && m.material.opacity < 1); m.castShadow = !kaca; m.receiveShadow = true; if (kaca) m.renderOrder = 2; // kaca digambar setelah panel wajah
  if (o.garis !== false && !kaca) { const g = new T.Mesh(geoGaris(geo), bahanGaris); g.name = 'garis'; m.add(g); }
  p.add(m); return m;
}
export function grup(p, x = 0, y = 0, z = 0, rot) { const g = new T.Group(); g.position.set(x, y, z); if (rot) g.rotation.set(...rot); p?.add(g); return g; }

// o.tirus: >0 mengecil ke bawah, <0 mengecil ke atas.
export function kotak(p, w, h, d, c, x, y, z, o = {}) {
  const r = Math.min(o.r ?? 0.06, w / 2.02, h / 2.02, d / 2.02), t = o.tirus || 0;
  const g = ingat(`k${w},${h},${d},${r},${t}`, () => {
    const g = new RoundedBoxGeometry(w, h, d, 4, r);
    if (t) { const a = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < a.count; i++) { const k = a.getY(i) / h + 0.5, s = t > 0 ? 1 - t * (1 - k) : 1 + t * k; a.setX(i, a.getX(i) * s); a.setZ(i, a.getZ(i) * s); u.setX(i, .5 + (u.getX(i) - .5) * s); } g.computeVertexNormals(); }
    return g;
  });
  return pasang(p, g, c, x, y, z, o);
}
export const bola = (p, rx, ry, rz, c, x, y, z, o = {}) => pasang(p, ingat('bola', () => new T.SphereGeometry(1, 28, 20)), c, x, y, z, { ...o, skala: [rx, ry, rz] });
export function tabung(p, ra, rb, h, c, x, y, z, o = {}) {
  const b = Math.min(o.b ?? 0.03, h / 2.1, Math.max(ra, rb) / 2);
  const g = ingat(`t${ra},${rb},${h},${b},${o.seg}`, () => {
    const q = [new T.Vector2(0, -h / 2)], B = Math.min(b, rb * 0.9 || 0), A = Math.min(b, ra * 0.9 || 0);
    for (let i = 0; i <= 4; i++) { const a = i / 4 * Math.PI / 2; q.push(new T.Vector2(rb - B + Math.sin(a) * B, -h / 2 + B - Math.cos(a) * B)); }
    for (let i = 0; i <= 4; i++) { const a = i / 4 * Math.PI / 2; q.push(new T.Vector2(ra - A + Math.cos(a) * A, h / 2 - A + Math.sin(a) * A)); }
    q.push(new T.Vector2(0, h / 2)); return new T.LatheGeometry(q, o.seg || 28);
  });
  return pasang(p, g, c, x, y, z, o);
}
export const cincin = (p, R, t, c, x, y, z, o = {}) => pasang(p, ingat(`c${R},${t},${o.busur}`, () => new T.TorusGeometry(R, t, 12, 36, o.busur || Math.PI * 2)), c, x, y, z, o);
export const kapsul = (p, r, l, c, x, y, z, o = {}) => pasang(p, ingat(`p${r},${l}`, () => new T.CapsuleGeometry(r, l, 6, 14)), c, x, y, z, o);
// Bentuk 2D (daftar titik [x,y], atau fungsi yang mengisi T.Shape) diberi ketebalan.
export function keping(p, titik, tebal, c, x, y, z, o = {}) {
  const s = new T.Shape();
  if (typeof titik === 'function') titik(s); else { titik.forEach(([a, b], i) => i ? s.lineTo(a, b) : s.moveTo(a, b)); s.closePath(); }
  const b = o.b ?? 0.015, g = new T.ExtrudeGeometry(s, { depth: tebal, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 3, curveSegments: 18 });
  g.translate(0, 0, -tebal / 2); return pasang(p, g, c, x, y, z, o);
}
export function panel(p, w, h, tex, x, y, z, o = {}) {
  const m = new T.Mesh(new T.PlaneGeometry(w, h), o.nyala ? new T.MeshBasicMaterial({ map: tex, transparent: true }) : bahan(tex, { tembus: true, dua: o.dua }));
  m.position.set(x, y, z); if (o.rot) m.rotation.set(...o.rot); m.receiveShadow = true; m.renderOrder = 1; p.add(m); return m;
}

// ---------- kanvas ----------
export function kanvas(W, H, f) {
  const v = document.createElement('canvas'); v.width = W; v.height = H; f(v.getContext('2d'), W, H);
  const t = new T.CanvasTexture(v); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const isi = (x, c, a, b, w, h) => { x.fillStyle = c; x.fillRect(a, b, w, h); };
export function bulat(x, c, a, b, w, h, r = 16, garis) { x.beginPath(); x.roundRect(a, b, w, h, r); if (c) { x.fillStyle = c; x.fill(); } if (garis) { x.strokeStyle = garis; x.stroke(); } }
export const titik = (x, c, a, b, r, ry = r) => { x.fillStyle = c; x.beginPath(); x.ellipse(a, b, r, ry, 0, 0, 7); x.fill(); };
export function garis(x, c, l, ...q) { x.strokeStyle = c; x.lineWidth = l; x.lineCap = x.lineJoin = 'round'; x.beginPath(); q.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.stroke(); }
export function poli(x, c, ...q) { x.fillStyle = c; x.beginPath(); q.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); x.fill(); }
export function teks(x, s, a, b, u, c, o = {}) {
  x.font = `900 ${u}px ${FONT}`; x.textAlign = o.rata || 'center'; x.textBaseline = 'middle';
  if (o.maks) { const l = x.measureText(s).width; if (l > o.maks) x.font = `900 ${u * o.maks / l}px ${FONT}`; }
  if (o.tepi) { x.lineJoin = 'round'; x.lineWidth = u * 0.16; x.strokeStyle = o.tepi; x.strokeText(s, a, b); }
  x.fillStyle = c; x.fillText(s, a, b);
}
export const IKON = {
  hati: x => { x.moveTo(0, 90); x.bezierCurveTo(-150, -10, -90, -120, 0, -45); x.bezierCurveTo(90, -120, 150, -10, 0, 90); },
  petir: x => [[20, -110], [-70, 20], [-8, 20], [-30, 110], [70, -30], [8, -30], [45, -110]].forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)),
  bintang: x => { for (let i = 0; i < 10; i++) { const r = i % 2 ? 45 : 105, a = i * Math.PI / 5 - Math.PI / 2; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } },
  api: x => { x.moveTo(0, -115); x.bezierCurveTo(20, -50, 85, -30, 75, 40); x.bezierCurveTo(65, 105, -65, 105, -75, 40); x.bezierCurveTo(-78, 5, -50, -15, -45, -45); x.bezierCurveTo(-25, -35, -15, -20, -14, -5); x.bezierCurveTo(5, -40, 5, -80, 0, -115); },
  kucing: x => { x.moveTo(-80, -100); x.lineTo(-35, -55); x.lineTo(35, -55); x.lineTo(80, -100); x.bezierCurveTo(120, 60, 60, 90, 0, 90); x.bezierCurveTo(-60, 90, -120, 60, -80, -100); },
  daun: x => { x.moveTo(-80, 90); x.bezierCurveTo(-110, -40, 0, -110, 100, -100); x.bezierCurveTo(100, 10, 30, 100, -80, 90); },
};
export function ikon(x, n, a, b, s, c, mata = TINTA) {
  x.save(); x.translate(a, b); x.scale(s, s); x.beginPath(); (IKON[n] || IKON.bintang)(x); x.closePath(); x.fillStyle = c; x.fill();
  if (n === 'kucing') { titik(x, mata, -34, 5, 10, 14); titik(x, mata, 34, 5, 10, 14); garis(x, mata, 7, [-14, 38], [0, 28], [14, 38]); }
  x.restore();
}
export function acakan(b) { let s = typeof b === 'number' ? b : [...String(b)].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), 2166136261); return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
