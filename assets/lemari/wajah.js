// Wajah 2D di kepala. ekspresi + bukaan mulut (0-1) + lirikan [x,y] + kedip.
import { kanvas, titik, garis, TINTA } from './inti.js';
// mata: titik|lebar|malas|senyum|silang ; alis [miring, naik] ; mulut: bentuk saat diam (-1 sedih .. 1 senyum)
export const EKSPRESI = {
  netral: { mata: 'titik', alis: [0, 0], mulut: 0 }, senang: { mata: 'titik', alis: [-.1, 8], mulut: 1 }, tertawa: { mata: 'senyum', alis: [-.1, 14], mulut: 1, buka: .7 },
  kaget: { mata: 'lebar', alis: [-.1, 26], mulut: 0, buka: .75 }, bingung: { mata: 'lebar', alis: [0, 8], mulut: -.6, selisih: 20 }, marah: { mata: 'titik', alis: [.42, -14], mulut: -.9 },
  sedih: { mata: 'titik', alis: [-.42, 4], mulut: -1 }, malas: { mata: 'malas', alis: [0, -8], mulut: 0 }, licik: { mata: 'malas', alis: [.25, -4], mulut: .8 },
  malu: { mata: 'titik', alis: [-.25, 8], mulut: .7, pipi: true }, panik: { mata: 'lebar', alis: [-.4, 20], mulut: -.8, buka: .4, kecil: true }, pingsan: { mata: 'silang', alis: [0, 0], mulut: -.3 },
};
const simpan = new Map();
export function teksturWajah(e = 'netral', o = {}) {
  const E = EKSPRESI[e]; if (!E) throw new Error(`Ekspresi tidak ada: ${e}. Pilihan: ${Object.keys(EKSPRESI).join(', ')}`);
  const m = Math.round((o.mulut ?? E.buka ?? 0) * 5) / 5, [lx, ly] = o.lirik || [0, 0], k = [e, m, lx.toFixed(1), ly.toFixed(1), !!o.kedip, !!o.cewek, o.iris].join();
  if (simpan.has(k)) return simpan.get(k);
  const t = kanvas(512, 512, x => {
    [-1, 1].forEach(s => {
      const cx = 256 + s * 108, cy = 226, X = cx + lx * 24, Y = cy + ly * 20;
      if (o.kedip || E.mata === 'senyum') { x.strokeStyle = TINTA; x.lineWidth = 11; x.lineCap = 'round'; x.beginPath(); x.arc(cx, cy + 16, 34, Math.PI * 1.15, Math.PI * 1.85); x.stroke(); }
      else if (E.mata === 'silang') { garis(x, TINTA, 12, [cx - 26, cy - 26], [cx + 26, cy + 26]); garis(x, TINTA, 12, [cx + 26, cy - 26], [cx - 26, cy + 26]); }
      else if (E.mata === 'malas') { titik(x, '#fff', cx, cy, 44, 44); x.lineWidth = 7; x.strokeStyle = TINTA; x.stroke(); titik(x, o.iris || TINTA, X, cy + 10, 20); x.clearRect(cx - 54, cy - 54, 108, 52); garis(x, TINTA, 11, [cx - 48, cy - 2], [cx + 48, cy - 2]); }
      else if (E.mata === 'lebar' || o.iris) { titik(x, '#fff', cx, cy, 46, 54); x.lineWidth = 7; x.strokeStyle = TINTA; x.stroke(); if (o.iris) titik(x, o.iris, X, Y, 32, 38); titik(x, TINTA, X, Y, E.kecil ? 12 : 21, E.kecil ? 13 : 25); titik(x, '#fff', X - 8, Y - 10, E.kecil ? 4 : 8); }
      else { titik(x, TINTA, X, Y, 25, 38); titik(x, '#fff', X - 7, Y - 14, 8, 10); }
      if (o.cewek) [0, 1, 2].forEach(i => garis(x, TINTA, 7, [cx + s * (30 + i * 5), cy - 34 + i * 13], [cx + s * (52 + i * 6), cy - 52 + i * 16]));
      const a = E.alis[0], ay = 152 - E.alis[1] - (s > 0 ? E.selisih || 0 : 0); garis(x, '#2f2430', 12, [cx - 40, ay + s * a * 42], [cx + 40, ay - s * a * 42]);
      if (E.pipi || o.pipi) [-16, 4, 24].forEach(d => garis(x, 'rgba(232,90,100,.75)', 7, [cx + s * 26 + d - 6, 312], [cx + s * 26 + d + 6, 292]));
    });
    const y = 366; x.strokeStyle = TINTA; x.lineWidth = 9; x.lineCap = x.lineJoin = 'round';
    if (m < .15) { x.beginPath(); x.moveTo(204, y - E.mulut * 9); x.quadraticCurveTo(256, y + E.mulut * 34, 308, y - E.mulut * 9); x.stroke(); }
    else { const h = 14 + m * 58, w = 70 - (E.mulut <= 0 ? m * 14 : 0), q = new Path2D(); if (E.mulut > .3) { q.moveTo(256 - w, y - 14); q.quadraticCurveTo(256, y - 4, 256 + w, y - 14); q.bezierCurveTo(256 + w, y + h, 256 - w, y + h, 256 - w, y - 14); } else q.ellipse(256, y + 4, w * .85, h * .62, 0, 0, 7); q.closePath(); x.fillStyle = '#5b1a26'; x.fill(q); x.save(); x.clip(q); titik(x, '#ec6a78', 256, y + h * .66, w * .6, h * .34); if (E.mulut > .3) { x.fillStyle = '#fff'; x.fillRect(256 - w, y - 20, w * 2, 18); } x.restore(); x.stroke(q); }
  });
  simpan.set(k, t); return t;
}
