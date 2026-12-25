// Halaman render untuk scripts/lemari.cjs (dibundel esbuild, jalan di Chromium).
import * as L from '../assets/lemari/index.js';
const { T } = L, r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
function panggung(latar) {
  const s = new T.Scene(); s.background = new T.Color(latar); s.add(new T.HemisphereLight('#fff6e8', '#9a8fc0', 2));
  const l = new T.DirectionalLight('#ffe9c8', 2.1); l.position.set(-3, 7, 7); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); Object.assign(l.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); l.shadow.normalBias = .03; l.shadow.radius = 3; s.add(l, l.target); l.target.position.y = 1;
  const f = new T.Mesh(new T.CircleGeometry(30, 40), new T.MeshToonMaterial({ color: latar })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; s.add(f); return s;
}
// Bingkai otomatis ke objek (abaikan lantai).
function foto(obj, W, H, { putar = -.35, naik = .16, latar = '#e9e4da', kotak, isi = .88 } = {}) {
  const s = panggung(latar); s.add(obj); s.updateMatrixWorld(true);
  const b = kotak || new T.Box3().setFromObject(obj), c = b.getCenter(new T.Vector3()), k = new T.PerspectiveCamera(24, W / H, .1, 200), d = new T.Vector3(Math.sin(-putar) * Math.cos(naik), Math.sin(naik), Math.cos(putar) * Math.cos(naik));
  k.position.copy(c).add(d); k.lookAt(c); k.updateMatrixWorld(); let m = 0; const t = Math.tan(12 * Math.PI / 180);
  for (let i = 0; i < 8; i++) { const p = new T.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(c), x = Math.abs(p.dot(new T.Vector3().setFromMatrixColumn(k.matrix, 0))), y = Math.abs(p.dot(new T.Vector3().setFromMatrixColumn(k.matrix, 1))), z = p.dot(d); m = Math.max(m, y / t / isi + z, x / (t * W / H) / isi + z); }
  k.position.copy(c).addScaledVector(d, m); r.setSize(W, H); r.render(s, k); return r.domElement;
}
// Latar difoto dengan bingkai video 9:16 + dua tokoh sebagai ukuran.
export function fotoLatar(o, W, H, { tokoh = true, kam = [0, 3.1, 16.5], ke = [0, 2.3, 0], t = .8 } = {}) {
  const s = new T.Scene(), l = L.buatLatar(o).pasang(s).gerak(t), k = new T.PerspectiveCamera(28, W / H, .1, 100);
  if (tokoh) ['mahasiswa', 'mahasiswi'].forEach((c, i) => { const q = L.buatKarakter({ ...L.STELAN[c], ka: null }).grup; q.position.x = i ? 1 : -1; q.rotation.y = i ? -.4 : .4; s.add(q); });
  k.position.set(...kam); k.lookAt(...ke); r.setSize(W, H); r.render(s, k); return r.domElement;
}
const B = (x0, y0, z0, x1, y1, z1) => new T.Box3(new T.Vector3(x0, y0, z0), new T.Vector3(x1, y1, z1));
const MANEKIN = { kulit: '#e8d3b5', baju: { id: 'kaos-polos', warna: ['#cfc8ba'] }, celana: { id: 'chino', warna: ['#b9b1a2'] }, sepatu: 'nyeker' };
const orang = c => L.buatKarakter({ ...MANEKIN, ...c }).grup;
const KEPALA = B(-.8, 2.2, -.5, .8, 3.95, .5);
const naikkan = o => { o.position.y = -new T.Box3().setFromObject(o).min.y; return o; };
export const CARA = {
  baju: id => [orang({ baju: id }), { kotak: B(-1.05, .5, -.5, 1.05, 2.9, .5) }],
  celana: id => [orang({ celana: id }), { kotak: B(-.75, 0, -.5, .75, 1.55, .5) }],
  sepatu: id => [orang({ sepatu: id, celana: 'pendek' }), { kotak: B(-.6, 0, -.4, .6, .85, .5), putar: -.6, naik: .3 }],
  rambut: id => [orang({ rambut: id }), { kotak: KEPALA }],
  topi: id => [orang({ topi: id, rambut: 'acak' }), { kotak: KEPALA }],
  aksesoris: id => { const d = L.LACI.aksesoris[id].di, lk = ['ransel', 'sayap', 'jubah'].includes(id); return [orang({ aksesoris: [id], ...(d === 'kepala' && { rambut: 'cepak' }) }), { kotak: d === 'kepala' ? KEPALA : d === 'badan' ? B(-1.05, .9, -.7, 1.05, 2.8, .5) : B(-1.1, .9, -.4, 1.1, 2.5, .4), putar: lk ? 2.7 : d === 'lenganKi' ? .9 : -.35 }]; },
  barang: id => [naikkan(L.buatBarang({ id, layarKeDepan: true })), { putar: id === 'laptop' ? 2.7 : id === 'motor' ? -1 : id === 'hp' ? -.3 : id === 'kucing-oren' ? -.4 : -.45, naik: ['kasur', 'gorengan', 'seblak', 'wajan'].includes(id) ? .5 : .2, isi: .78 }],
  pola: id => [L.buatKarakter({ ...MANEKIN, baju: { id: 'kaos-polos', pola: id, warna: ['#2f6fd6', '#f7f4ee', '#ffd23f'] } }).grup, { kotak: B(-1.05, 1.1, -.5, 1.05, 2.6, .5) }],
  ekspresi: id => [orang({ rambut: 'acak', ekspresi: id }), { kotak: KEPALA, putar: 0 }],
  stelan: id => [L.buatKarakter(L.STELAN[id]).grup, { kotak: B(-1.25, 0, -.6, 1.25, 4.1, 1.2) }],
};
const SUMBER = { ...L.LACI, pola: L.POLA, ekspresi: L.EKSPRESI, stelan: L.STELAN, latar: L.LATAR };
window.daftar = () => Object.fromEntries(Object.entries(SUMBER).map(([k, v]) => [k, Object.entries(v).map(([id, d]) => ({ id, nama: d.nama || '', tag: d.tag || [], dalam: d.dalam, waktu: d.waktu, varian: k === 'latar' ? d.warna.length : 0, teks: d.teks, warna: [].concat(d.warna || []), di: d.di, besar: d.besar }))]));
window.katalog = (laci, { kolom = 6, w = 300 } = {}) => {
  const ids = Object.keys(SUMBER[laci]), h = laci === 'latar' ? w * 1.6 | 0 : laci === 'stelan' ? w * 1.35 | 0 : w, t = 46, n = Math.ceil(ids.length / kolom), v = document.createElement('canvas'); v.width = kolom * w; v.height = n * (h + t); const x = v.getContext('2d'); x.fillStyle = '#fbf8f2'; x.fillRect(0, 0, v.width, v.height); const gagal = [];
  ids.forEach((id, i) => { const a = i % kolom * w, b = (i / kolom | 0) * (h + t); try { if (laci === 'latar') x.drawImage(fotoLatar(id, w, h), a, b); else { const [o, f] = CARA[laci](id); x.drawImage(foto(o, w, h, { latar: (i % kolom + (i / kolom | 0)) % 2 ? '#e3ddd0' : '#ece7dc', ...f }), a, b); } } catch (e) { gagal.push(id + ': ' + e.message); } L.teks(x, id, a + w / 2, b + h + t / 2, 21, '#23202b', { maks: w - 16 }); });
  return { url: v.toDataURL('image/jpeg', .86), gagal, jumlah: ids.length };
};
window.latar = (d, { w = 540, h = 960, kolom = 4, tokoh = true } = {}) => { const n = Math.min(kolom, d.length), v = document.createElement('canvas'); v.width = n * w; v.height = Math.ceil(d.length / n) * h; const x = v.getContext('2d'); d.forEach((o, i) => x.drawImage(fotoLatar(o, w, h, { tokoh }), i % n * w, (i / n | 0) * h)); return v.toDataURL('image/jpeg', .9); };
// Lembar kartu tokoh: [{config, judul, sub, teks}]
window.kartu = (l, judul, kolom = 5) => { const w = 400, h = 560, t = 170, j = 26, a = judul ? 110 : j, v = document.createElement('canvas'), n = Math.min(kolom, l.length); v.width = n * (w + j) + j; v.height = a + Math.ceil(l.length / n) * (h + t + j); const x = v.getContext('2d'); x.fillStyle = '#f7f3ea'; x.fillRect(0, 0, v.width, v.height); const W = ['#cfe6ea', '#ffe3bd', '#e2d8f3', '#d5ead0', '#f8d3cd', '#fbe9a9', '#cfdcf5', '#ead9c5']; if (judul) L.teks(x, judul, v.width / 2, 62, 50, '#23202b');
  const tulis = (s, cx, y, u, c, maks) => { x.font = `600 ${u}px Inter, sans-serif`; x.fillStyle = c; x.textAlign = 'center'; const b = ['']; for (const k of (s || '').split(' ')) { const q = (b[b.length - 1] + ' ' + k).trim(); if (x.measureText(q).width > w - 24 && b[b.length - 1]) b.push(k); else b[b.length - 1] = q; } b.slice(0, maks).forEach((q, i) => x.fillText(q, cx, y + i * u * 1.3)); };
  l.forEach((o, i) => { const px = j + i % n * (w + j), py = a + (i / n | 0) * (h + t + j); x.save(); x.beginPath(); x.roundRect(px, py, w, h, 22); x.clip(); x.drawImage(foto(L.buatKarakter(o.config).grup, w, h, { latar: W[i % W.length], kotak: B(-1.25, 0, -.6, 1.25, 4.05, 1.1), putar: -.3 }), px, py); x.restore(); x.strokeStyle = '#23202b'; x.lineWidth = 4; x.beginPath(); x.roundRect(px, py, w, h, 22); x.stroke(); L.teks(x, o.judul, px + w / 2, py + h + 36, 32, '#23202b', { maks: w - 10 }); if (o.sub) tulis(o.sub, px + w / 2, py + h + 72, 22, '#e23b3b', 1); tulis(o.teks, px + w / 2, py + h + (o.sub ? 106 : 74), 21, '#6b6475', 2); }); return v.toDataURL('image/jpeg', .9); };
window.tokoh = (daftar, { w = 420, h = 620, putar } = {}) => {
  const v = document.createElement('canvas'), P = putar || [-.35]; v.width = w * Math.max(daftar.length * P.length, 1); v.height = h; const x = v.getContext('2d');
  daftar.forEach((c, i) => P.forEach((p, j) => { const k = typeof c === 'string' ? L.STELAN[c] : typeof c === 'number' ? L.karakterAcak(c) : c; x.drawImage(foto(L.buatKarakter(k).grup, w, h, { putar: p, kotak: B(-1.25, 0, -.6, 1.25, 4.1, 1.2) }), (i * P.length + j) * w, 0); })); return v.toDataURL('image/png');
};
// Gambar tekstur datar (PNG) untuk dipakai di program lain.
window.tekstur = () => { const o = {}; for (const id in L.POLA) { const v = document.createElement('canvas'); v.width = 512; v.height = 600; const x = v.getContext('2d'), C = ['#2f6fd6', '#f7f4ee', '#ffd23f']; L.isi(x, C[0], 0, 0, 512, 600); L.POLA[id](x, 512, 600, C); o['pola-' + id] = v.toDataURL(); }
  for (const id in L.LACI.baju) for (const s of ['depan', 'belakang']) { const d = L.LACI.baju[id], v = document.createElement('canvas'); v.width = 512; v.height = 600; const x = v.getContext('2d'); L.isi(x, d.warna[0], 0, 0, 512, 600); if (d.pola) L.POLA[d.pola](x, 512, 600, d.warna); d.lukis?.(x, 512, 600, s, d.warna, { kulit: '#f6d3a0' }); o[`baju-${id}-${s}`] = v.toDataURL(); } return o; };
window.siap = true;
