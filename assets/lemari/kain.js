// Tekstur kain siap tempel: warna + motif. Dipakai baju, celana, bantal, kasur, dll.
import { kanvas, isi, bahan } from './inti.js';
import { POLA } from './pola.js';
const simpan = new Map();
export function kain(c, c2, pola, c3, W = 512, H = 600) {
  if (!pola || pola === 'polos') return c;
  if (!POLA[pola]) throw new Error(`Pola tidak ada: ${pola}. Pilihan: ${Object.keys(POLA).join(', ')}`);
  const k = [c, c2, c3, pola, W, H].join();
  if (!simpan.has(k)) simpan.set(k, bahan(kanvas(W, H, x => { isi(x, c, 0, 0, W, H); POLA[pola](x, W, H, [c, c2 || '#f7f4ee', c3]); })));
  return simpan.get(k);
}
