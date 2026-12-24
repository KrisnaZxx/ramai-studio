// Celana. Kaki: pangkal di y=0 turun ke -1.03; lebar .47. panjang: bagian kaki yang tertutup kain (0..1).
// tambah({kaki:[ki,ka], pinggang}, C, o, kain); rok: satu blok yang menutup dua kaki.
import { kotak, kapsul, isi, garis, bulat, titik, poli, gelap, terang } from './inti.js';
const P = '#f7f4ee';
const ujung = (k, c, y = -.94, h = .12) => k.kaki.forEach(l => kotak(l, .5, h, .54, c, 0, y, 0, { r: .04 }));
const pinggang = (k, c) => kotak(k.pinggang, 1.06, .13, .62, c, 0, .02, 0, { r: .05 });
const jahit = (x, c) => { garis(x, c, 5, [40, 0], [40, 600]); garis(x, c, 5, [30, 150], [120, 60], [190, 0]); };
export const CELANA = {
  jeans: { nama: 'Jeans', tag: ['santai', 'kampus'], warna: ['#2f5487', '#e8a94a'], pola: 'denim', panjang: 1, lukis: (x, W, H, C) => jahit(x, C[1]), tambah: (k, C) => ujung(k, terang(C[0], .22)) },
  'jeans-robek': { nama: 'Jeans robek', tag: ['santai', 'keren'], warna: ['#6e9ccc', '#e8a94a'], pola: 'denim', panjang: 1, lukis: (x, W, H, C, o, sisi) => { jahit(x, C[1]); if (sisi === 'depan') [[210, 250, 170], [150, 400, 110]].forEach(([a, b, w]) => { bulat(x, o.kulit, a - w / 2 + 40, b, w, 62, 22); for (let i = 0; i < 4; i++) garis(x, P, 6, [a - w / 2 + 46, b + 12 + i * 13], [a + w / 2 + 34, b + 9 + i * 13]); }); } },
  chino: { nama: 'Chino', tag: ['kerja', 'santai'], warna: ['#c9a876'], panjang: 1, lukis: (x, W, H, C) => garis(x, gelap(C[0], .75), 5, [30, 150], [120, 60], [190, 0]) },
  bahan: { nama: 'Celana bahan', tag: ['formal', 'kerja', 'kondangan'], warna: ['#2c3150'], panjang: 1, lukis: (x, W, H, C) => garis(x, gelap(C[0], .65), 6, [256, 0], [256, 600]) },
  cargo: { nama: 'Cargo', tag: ['santai', 'keren'], warna: ['#6b7046', '#3f4229'], panjang: 1, tambah: (k, C) => { k.kaki.forEach((l, i) => { const s = i ? 1 : -1; kotak(l, .09, .3, .34, gelap(C[0], .88), s * .26, -.5, 0, { r: .03 }); kotak(l, .1, .09, .36, C[1], s * .265, -.37, 0, { r: .03 }); }); ujung(k, C[1], -.95, .09); } },
  jogger: { nama: 'Jogger', tag: ['santai', 'olahraga', 'rumah'], warna: ['#8b8f9c', P], panjang: .93, tambah: (k, C) => { ujung(k, gelap(C[0], .75), -.9, .15); [-.07, .07].forEach(x => kapsul(k.pinggang, .018, .18, C[1], x, -.09, .3)); } },
  training: { nama: 'Training garis', tag: ['olahraga', 'santai'], warna: ['#23263a', P], panjang: 1, lukis: (x, W, H, C, o, s) => { if (s === 'luar') { isi(x, C[1], 150, 0, 50, H); isi(x, C[1], 312, 0, 50, H); } } },
  camo: { nama: 'Celana loreng', tag: ['santai', 'keren'], warna: ['#76805a', '#454d33', '#b8b085'], pola: 'camo', panjang: 1 },
  piyama: { nama: 'Celana piyama', tag: ['rumah', 'malam'], warna: ['#8ecae6', P], pola: 'bintang', panjang: 1, tambah: (k, C) => ujung(k, C[1]) },
  legging: { nama: 'Legging', tag: ['olahraga', 'santai'], warna: ['#26222f'], panjang: 1, tipis: true },
  pendek: { nama: 'Celana pendek', tag: ['santai', 'rumah'], warna: ['#c9a876'], panjang: .52, tambah: (k, C) => ujung(k, gelap(C[0], .88), -.5, .07) },
  kolor: { nama: 'Kolor bermotif', tag: ['rumah', 'malam'], warna: ['#ff7a9c', P], pola: 'hati', panjang: .44, tambah: (k, C) => pinggang(k, C[1]) },
  'celana-bola': { nama: 'Celana bola', tag: ['olahraga'], warna: [P, '#c62839'], panjang: .48, lukis: (x, W, H, C, o, s) => { if (s === 'luar') isi(x, C[1], 190, 0, 130, H); } },
  'merah-sd': { nama: 'Celana merah SD', tag: ['sekolah'], warna: ['#c62839'], panjang: .52 },
  'biru-smp': { nama: 'Celana biru SMP', tag: ['sekolah'], warna: ['#23407a'], panjang: 1 },
  'abu-sma': { nama: 'Celana abu SMA', tag: ['sekolah'], warna: ['#8b8f9c'], panjang: 1 },
  'cokelat-pramuka': { nama: 'Celana pramuka', tag: ['sekolah'], warna: ['#5b3a24'], panjang: 1 },
  sarung: { nama: 'Sarung kotak', tag: ['lokal', 'rumah', 'ibadah'], warna: ['#7a2638', '#e9c98f', '#1f3a5f'], pola: 'tartan', panjang: 0, rok: .92, tambah: (k, C) => { kotak(k.pinggang, 1.12, .16, .68, C[0], 0, .02, 0, { r: .07 }); kotak(k.pinggang, .3, .2, .12, gelap(C[0], .8), .08, -.02, .34, { r: .05, rot: [0, 0, .2] }); } },
  'kain-batik': { nama: 'Kain batik', tag: ['formal', 'lokal', 'kondangan'], warna: ['#4a2a1c', '#e2b26a', '#fff0d0'], pola: 'parang', panjang: 0, rok: .95 },
  'rok-sekolah': { nama: 'Rok sekolah', tag: ['sekolah'], warna: ['#8b8f9c'], panjang: 0, rok: .9, lukis: (x, W, H, C) => { for (let a = 60; a < W; a += 78) garis(x, gelap(C[0], .78), 7, [a, 0], [a, H]); } },
  'rok-plisket': { nama: 'Rok plisket', tag: ['santai', 'kampus'], warna: ['#e8a0b4'], panjang: 0, rok: .62, lukis: (x, W, H, C) => { for (let a = 24; a < W; a += 44) isi(x, gelap(C[0], .84), a, 0, 18, H); } },
};
