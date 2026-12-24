// Stelan jadi + pengacak. Pakai: buatKarakter({...STELAN['anak-kos'], ekspresi:'kaget'})
import { LACI, KULIT } from './karakter.js'; import { acakan } from './inti.js'; import { POLA } from './pola.js';
export const STELAN = {
  'anak-kos': { baju: 'singlet', celana: 'kolor', sepatu: 'sandal-jepit', rambut: 'acak', ka: 'seblak' },
  mahasiswa: { baju: 'hoodie-zip', celana: 'jeans', sepatu: 'slip-on', rambut: 'belah-tengah', aksesoris: ['ransel', 'kacamata-kotak'], ka: { id: 'buku', teks: 'SKRIPSI' } },
  'mahasiswi': { cewek: true, baju: { id: 'crewneck', warna: ['#f2b5c4', '#c76a86', '#fff'], teks: 'A' }, celana: 'rok-plisket', sepatu: 'sneakers', rambut: 'panjang-poni', aksesoris: ['selempang'], ka: 'boba' },
  'siswa-sd': { tinggi: .78, baju: 'seragam-sd', celana: 'merah-sd', sepatu: 'sekolah-hitam', rambut: 'mangkok', aksesoris: ['ransel'] },
  'siswa-sma': { baju: 'seragam-sma', celana: 'abu-sma', sepatu: 'sneakers-tinggi', rambut: 'undercut', aksesoris: ['tws'] },
  'siswi-sma': { cewek: true, baju: 'seragam-sma', celana: 'rok-sekolah', sepatu: 'sekolah-hitam', rambut: 'kuncir-kuda', aksesoris: ['ransel'] },
  ojol: { kulit: 'sawo', baju: 'jaket-ojol', celana: 'jeans', sepatu: 'sneakers', topi: 'helm-ojol', rambut: 'cepak', aksesoris: ['masker'], ka: 'hp' },
  'bapak-bapak': { kulit: 'sawo', baju: 'polo', celana: 'sarung', sepatu: 'sandal-jepit', rambut: 'botak-tengah', topi: 'peci', aksesoris: ['kumis'], ka: 'kopi' },
  'ibu-kos': { cewek: true, baju: 'daster', celana: 'legging', sepatu: 'sandal-jepit', rambut: 'ibu-ibu', aksesoris: ['anting'], ka: 'sapu', ekspresi: 'marah' },
  hijaber: { cewek: true, baju: 'sweater-rajut', celana: 'rok-sekolah', sepatu: 'sneakers', rambut: 'jilbab-pashmina', ka: 'kopi' },
  'kondangan-cowok': { baju: 'batik-kawung', celana: 'bahan', sepatu: 'pantofel', rambut: 'undercut', topi: 'peci', aksesoris: ['jam'], ka: 'kado' },
  'kondangan-cewek': { cewek: true, baju: 'kebaya', celana: 'kain-batik', sepatu: 'high-heels', rambut: 'cepol', aksesoris: ['liontin', 'anting'], ka: 'surat' },
  kantoran: { baju: 'kemeja', celana: 'bahan', sepatu: 'pantofel', rambut: 'undercut', aksesoris: ['dasi', 'sabuk', 'lanyard'], ka: 'laptop' },
  bos: { baju: 'jas', celana: 'bahan', sepatu: 'pantofel', rambut: 'botak-tengah', aksesoris: ['kacamata-hitam', 'jam'], ka: 'uang', ekspresi: 'licik' },
  gamer: { baju: { id: 'hoodie', warna: ['#3a2d6b', '#26c6b9'] }, celana: 'jogger', sepatu: 'kaos-kaki', rambut: 'acak', aksesoris: ['headphone', 'kacamata-bulat'], ka: 'stik-game' },
  tukang: { kulit: 'cokelat', baju: 'rompi-proyek', celana: 'cargo', sepatu: 'boots', rambut: 'cepak', topi: 'helm-proyek', aksesoris: ['handuk-leher'] },
  petani: { kulit: 'cokelat', baju: { id: 'kemeja', warna: ['#8a9a5b', '#4f5a33'] }, celana: 'pendek', sepatu: 'boots-karet', topi: 'caping', aksesoris: ['sarung-bahu'] },
  koki: { baju: 'celemek', celana: 'chino', sepatu: 'sekolah-hitam', topi: 'koki', aksesoris: ['kumis'], ka: 'spatula' },
  sultan: { baju: 'jaket-puffer', celana: 'camo', sepatu: 'sneakers-tinggi', rambut: 'mohawk', aksesoris: ['kacamata-pixel', 'rantai'], ka: 'uang', ekspresi: 'licik' },
  pesepakbola: { baju: 'jersey', celana: 'celana-bola', sepatu: 'sepatu-bola', rambut: 'keriting', topi: 'bandana', ka: 'bola' },
  wisudawan: { baju: { id: 'kemeja', warna: ['#2b2733', '#f3c22f'] }, celana: 'bahan', sepatu: 'pantofel', rambut: 'belah-tengah', topi: 'toga', ka: 'bunga', ekspresi: 'tertawa' },
  pahlawan: { baju: { id: 'kaos-ikon', ikon: 'petir', warna: ['#2f6fd6', '#ffd23f'] }, celana: { id: 'legging', warna: ['#2f6fd6'] }, sepatu: { id: 'boots-karet', warna: ['#d62f3a', '#ffd23f'] }, rambut: 'undercut', aksesoris: ['jubah'], poseKi: 'pinggang', poseKa: 'pinggang' },
};
// Karakter acak yang tetap sama untuk benih (seed) yang sama. o.tag membatasi tema, o.cewek menentukan rambut.
export function karakterAcak(benih, o = {}) {
  const r = acakan(benih), ambil = a => a[r() * a.length | 0], cewek = o.cewek ?? r() < .5, WARNA = ['#d9413b', '#f07f1f', '#ffd23f', '#3f9e5f', '#1f7a6d', '#26a5c6', '#2f6fd6', '#6b4de0', '#c2418a', '#f7f4ee', '#8b8f9c', '#2b2733', '#8a5a33'];
  const dari = (l, f = () => 1) => { const s = Object.entries(LACI[l]).filter(([, d]) => f(d)), t = o.tag ? s.filter(([, d]) => d.tag.includes(o.tag)) : s; return ambil(t.length ? t : s)[0]; };
  const baju = { id: dari('baju', d => cewek || !['Daster', 'Kebaya', 'Gaun pesta'].includes(d.nama)) };
  if (!LACI.baju[baju.id].tag.some(t => ['sekolah', 'lokal'].includes(t))) { const a = ambil(WARNA); baju.warna = [a, ambil(WARNA.filter(c => c !== a))]; }
  if (['kaos-polos', 'kemeja', 'polo'].includes(baju.id) && r() < .5) baju.pola = ambil(Object.keys(POLA));
  return { kulit: ambil(Object.keys(KULIT)), cewek, baju, celana: LACI.baju[baju.id].rok ? 'legging' : dari('celana', d => cewek || !/^Rok/.test(d.nama)), sepatu: dari('sepatu', d => cewek || d.nama !== 'High heels'), rambut: { id: dari('rambut', d => d.tag.includes(cewek ? 'cewek' : 'cowok')), ...(r() < .35 && { warna: ambil(['#7a4326', '#c98a3a', '#5b3323', '#8f2f3a', '#e8c36a']) }) }, topi: r() < .3 ? dari('topi') : null, aksesoris: r() < .65 ? [dari('aksesoris')] : [], ...o.paksa };
}
