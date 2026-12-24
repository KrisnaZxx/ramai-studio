import { T, kotak, grup, kanvas, isi, bahan, panel, gelap } from './inti.js';
import { BAJU } from './baju.js'; import { CELANA } from './celana.js'; import { SEPATU } from './sepatu.js';
import { RAMBUT } from './rambut.js'; import { TOPI } from './topi.js'; import { AKSESORIS } from './aksesoris.js'; import { BARANG } from './barang.js';
import { POLA } from './pola.js'; import { kain } from './kain.js'; import { teksturWajah } from './wajah.js';

export const LACI = { baju: BAJU, celana: CELANA, sepatu: SEPATU, rambut: RAMBUT, topi: TOPI, aksesoris: AKSESORIS, barang: BARANG };
export const KULIT = { terang: '#fbe0bd', kuning: '#f6d3a0', sawo: '#dba673', cokelat: '#a9713f', gelap: '#6f4527' };

// 'hoodie' | {id:'hoodie', warna:['#f00'], pola:'camo', teks:'ITB', ...}
export function pilih(laci, s) {
  if (!s) return null; const o = typeof s === 'string' ? { id: s } : s, d = LACI[laci][o.id];
  if (!d) throw new Error(`${laci} tidak ada: "${o.id}". Pilihan: ${Object.keys(LACI[laci]).join(', ')}`);
  const w = o.warna ? [].concat(o.warna) : [], C = [].concat(d.warna).map((c, i) => w[i] || c); w.slice(C.length).forEach(c => C.push(c));
  return { d, o, C };
}
const rok = (p, tinggi, bhn, garis = true) => kotak(p, 1.3, tinggi, .84, bhn, 0, -tinggi / 2 + .06, 0, { r: .07, tirus: -.18, garis });

export function buatBarang(s) {
  const q = pilih('barang', s), g = new T.Group(); g.name = q.o.id; q.d.buat(g, q.C, q.o);
  g.traverse(m => { if (m.name === 'baling') g.userData.baling = m; }); if (q.o.skala) g.scale.setScalar(q.o.skala); return g;
}

export function buatKarakter(c = {}) {
  const kulit = KULIT[c.kulit] || c.kulit || KULIT.kuning, akar = new T.Group(); akar.name = c.nama || 'karakter';
  const pinggang = grup(akar, 0, 1.2, 0), atas = grup(pinggang), badan = grup(atas, 0, .58, 0), kepala = grup(atas, 0, 1.2, 0);
  const kaki = [-1, 1].map(s => grup(pinggang, s * .25, 0, 0)), lengan = [-1, 1].map(s => grup(atas, s * .745, 1.08, 0));
  const genggam = lengan.map(l => grup(l, 0, -.88, 0)), telapak = kaki.map(k => grup(k, 0, -1.2, 0)); telapak.forEach(t => t.scale.x = .93);
  const isiLaci = { baju: [], celana: [], sepatu: [], rambut: [], topi: [], aksesoris: [], ki: [], ka: [] };
  // Catat objek yang ditambahkan f supaya bisa dilepas saat ganti pakaian.
  const catat = (nama, induk, f) => { const n = induk.map(i => i.children.length); f(); induk.forEach((i, j) => isiLaci[nama].push(...i.children.slice(n[j]))); };
  const lepas = nama => { isiLaci[nama].forEach(o => o.removeFromParent()); isiLaci[nama] = []; };

  kotak(kepala, 1, .92, .9, kulit, 0, .46, 0, { r: .13 }); kotak(atas, .4, .2, .36, gelap(kulit, .86), 0, 1.18, 0, { r: .05, garis: false });
  lengan.forEach(l => { kotak(l, .37, .8, .41, kulit, 0, -.36, 0, { r: .08 }); kotak(l, .39, .32, .43, kulit, 0, -.88, 0, { r: .1 }); });
  kaki.forEach(k => kotak(k, .4, 1.1, .43, kulit, 0, -.52, 0, { r: .06 }));
  const muka = panel(kepala, .84, .84, teksturWajah('netral'), 0, .43, .4535, { nyala: true });
  const w = { ekspresi: c.ekspresi || 'netral', lirik: [0, 0], cewek: c.cewek, pipi: c.pipi, iris: c.iris };

  const pakai = {
    baju(s) {
      const q = pilih('baju', s); if (!q) return; const { d, C } = q, o = { ...q.o, kulit }, pola = o.pola || d.pola;
      const muka4 = ['kanan', 'kiri', null, null, 'depan', 'belakang'].map(sisi => {
        if (!sisi) return bahan(d.sampingKulit ? kulit : C[0]);
        return bahan(kanvas(512, 600, (x, W, H) => { isi(x, C[0], 0, 0, W, H); if (pola) POLA[pola](x, W, H, C); d.lukis?.(x, W, H, sisi, C, o); if (d.sampingKulit && (sisi === 'kanan' || sisi === 'kiri')) isi(x, kulit, 0, 0, W, H * d.sampingKulit); }));
      });
      const bhn = kain(C[0], C[1], pola, C[2]), lgn = d.warnaLengan ? C[d.warnaLengan] : bhn;
      catat('baju', [badan, pinggang, ...lengan], () => {
        kotak(badan, 1.05, 1.2, .6, muka4, 0, 0, 0, { r: .09 });
        if (d.lengan === 'panjang') lengan.forEach(l => kotak(l, .42, .82, .46, lgn, 0, -.33, 0, { r: .1 }));
        if (d.lengan === 'pendek') lengan.forEach(l => kotak(l, .44, .46, .48, lgn, 0, -.14, 0, { r: .1 }));
        if (d.rok) rok(pinggang, d.rok, bhn);
        d.tambah?.({ badan, lengan, pinggang }, C, o, bhn);
      });
    },
    celana(s) {
      const q = pilih('celana', s); if (!q) return; const { d, C } = q, o = { ...q.o, kulit }, pola = o.pola || d.pola;
      const lukis = sisi => (pola || d.lukis) ? bahan(kanvas(512, 600, (x, W, H) => { isi(x, C[0], 0, 0, W, H); if (pola) POLA[pola](x, W, H, C); d.lukis?.(x, W, H, C, o, sisi); })) : bahan(C[0]);
      catat('celana', [pinggang, ...kaki], () => {
        if (d.panjang) { const t = 1.04 * d.panjang, l = d.tipis ? .42 : .47, dalam = lukis('dalam'), luar = lukis('luar'), dpn = lukis('depan');
          kaki.forEach((k, i) => kotak(k, l, t, l + .04, [i ? luar : dalam, i ? dalam : luar, dalam, dalam, dpn, dalam], 0, .04 - t / 2, 0, { r: .06 })); }
        kotak(pinggang, 1, .2, .56, C[0], 0, 0, 0, { r: .06 });
        if (d.rok) rok(pinggang, d.rok, lukis('depan'));
        d.tambah?.({ kaki, pinggang }, C, o);
      });
    },
    sepatu(s) {
      const q = pilih('sepatu', s || 'nyeker');
      catat('sepatu', [...telapak, ...kaki], () => telapak.forEach((t, i) => {
        if (q.d.telanjang) kotak(t, .42, .15, .54, kulit, 0, .1 + (q.o.id === 'nyeker' ? -.02 : .04), .05, { r: .06 });
        if (q.d.kaoskaki) kotak(kaki[i], .45, .5, .48, q.d.kaoskaki, 0, -.82, 0, { r: .05 });
        q.d.buat(t, q.C, i ? 1 : -1, q.o);
      }));
    },
    kepala() { // rambut + topi saling bergantung
      lepas('rambut'); lepas('topi'); const r = pilih('rambut', c.rambut), t = pilih('topi', c.topi);
      if (r) catat('rambut', [kepala], () => { const a = grup(kepala), b = grup(kepala); r.d.buat(a, b, r.C[0], r.o.aksen || r.d.aksen); a.visible = !t || !!t.d.rambutAtas; if (t && !r.d.hijab) { b.visible = !t.d.tutup; b.scale.set(.96, 1, .975); b.position.y = -.07; } }); // poni turun dan rapat: terlihat di bawah topi, tidak menembusnya
      if (t) catat('topi', [kepala], () => { const g = grup(kepala); t.d.buat(g, t.C, t.o); if (r?.d.hijab) { g.scale.setScalar(1.1); g.position.y = -.02; } });
    },
    aksesoris(a) { (a || []).forEach(s => { const q = pilih('aksesoris', s), induk = { kepala: [kepala], badan: [badan], lenganKi: [lengan[0]], lenganKa: [lengan[1]], keduaLengan: lengan }[q.d.di]; catat('aksesoris', induk, () => induk.forEach(i => q.d.buat(grup(i), q.C, q.o))); }); },
    tangan(sisi, s) { if (s) catat(sisi, [genggam[sisi === 'ki' ? 0 : 1]], () => genggam[sisi === 'ki' ? 0 : 1].add(buatBarang(s))); },
  };
  const POSE = { // [sumbuX, sumbuZ keluar]
    diam: [0, .06], pegang: [-1.05, .08], tunjuk: [-1.5, .05], angkat: [-2.95, .12], lambai: [-2.7, .45], telepon: [-2.35, -.22], pinggang: [.25, .55], jinjing: [-.12, .14],
  };
  const api = {
    grup: akar, akar, pinggang, atas, badan, kepala, kaki, lengan, genggam, data: c,
    // sisi: 'ki'|'ka'. Barang di tangan dijaga tetap tegak.
    pose(sisi, p) { const i = sisi === 'ki' ? 0 : 1, [x, z] = Array.isArray(p) ? p : POSE[p] || POSE.diam, s = i ? 1 : -1; lengan[i].rotation.set(x, 0, s * z); genggam[i].quaternion.copy(lengan[i].quaternion).invert(); return api; },
    wajah(o) { Object.assign(w, typeof o === 'string' ? { ekspresi: o, mulut: undefined } : o); const t = teksturWajah(w.ekspresi, w); if (muka.material.map !== t) muka.material.map = t; return api; },
    // Ganti satu slot saat animasi berjalan: ganti('topi','helm-ojol'), ganti('ka',{id:'hp'}), ganti('topi',null)
    ganti(slot, s) { c[slot] = s; if (slot === 'rambut' || slot === 'topi') pakai.kepala(); else if (slot === 'ki' || slot === 'ka') { lepas(slot); pakai.tangan(slot, s); } else { lepas(slot); pakai[slot](s); } return api; },
  };
  pakai.baju(c.baju || 'kaos-polos'); pakai.celana(c.celana || 'jeans'); pakai.sepatu(c.sepatu); pakai.kepala(); pakai.aksesoris(c.aksesoris); pakai.tangan('ki', c.ki); pakai.tangan('ka', c.ka);
  api.pose('ki', c.poseKi || (c.ki ? 'pegang' : 'diam')).pose('ka', c.poseKa || (c.ka ? 'pegang' : 'diam')).wajah({});
  if (c.tinggi) akar.scale.setScalar(c.tinggi);
  return api;
}
