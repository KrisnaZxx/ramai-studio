// Motif kain. Bisa dipasang ke baju/celana/sarung/bantal apa pun lewat opsi {pola:'...'}.
// C = [warna utama, warna kedua, aksen]
import { isi, titik, garis, poli, ikon, gelap, terang, acakan } from './inti.js';
const ulang = (W, H, s, f, geser = 0) => { let r = 0; for (let y = 0; y < H + s; y += s, r++) for (let x = (r % 2) * geser; x < W + s; x += s) f(x, y, r); };
export const POLA = {
  polos: () => {},
  garis: (x, W, H, C) => { for (let y = 30; y < H; y += 84) isi(x, C[1], 0, y, W, 42); },
  'garis-tipis': (x, W, H, C) => { for (let y = 24; y < H; y += 48) isi(x, C[1], 0, y, W, 10); },
  'garis-tegak': (x, W, H, C) => { for (let a = 20; a < W; a += 64) isi(x, C[1], a, 0, 26, H); },
  flanel: (x, W, H, C) => { x.globalAlpha = .55; for (let a = 0; a < W; a += 128) isi(x, gelap(C[0], .45), a, 0, 58, H); for (let b = 0; b < H; b += 128) isi(x, gelap(C[0], .45), 0, b, W, 58); x.globalAlpha = .9; for (let a = 92; a < W; a += 128) isi(x, C[1], a, 0, 7, H); for (let b = 92; b < H; b += 128) isi(x, C[1], 0, b, W, 7); x.globalAlpha = 1; },
  tartan: (x, W, H, C) => { x.globalAlpha = .5; for (let a = 0; a < W; a += 100) { isi(x, C[1], a, 0, 40, H); isi(x, C[2] || '#fff', a + 62, 0, 6, H); } for (let b = 0; b < H; b += 100) { isi(x, C[1], 0, b, W, 40); isi(x, C[2] || '#fff', 0, b + 62, W, 6); } x.globalAlpha = 1; },
  catur: (x, W, H, C) => ulang(W, H, 128, (a, b) => { isi(x, C[1], a, b, 64, 64); isi(x, C[1], a + 64, b + 64, 64, 64); }),
  polkadot: (x, W, H, C) => ulang(W, H, 74, (a, b) => titik(x, C[1], a, b, 17), 37),
  bunga: (x, W, H, C) => ulang(W, H, 128, (a, b, r) => { for (let i = 0; i < 5; i++) { const t = i * 1.2566 + r; titik(x, C[1], a + Math.cos(t) * 24, b + Math.sin(t) * 24, 19); } titik(x, C[2] || '#ffd23f', a, b, 13); }, 64),
  pantai: (x, W, H, C) => ulang(W, H, 150, (a, b, r) => { for (let i = 0; i < 7; i++) { const t = i * .9 + r * 1.3; garis(x, C[1], 15, [a, b], [a + Math.cos(t) * 58, b + Math.sin(t) * 58]); } for (let i = 0; i < 5; i++) { const t = i * 1.2566; titik(x, C[2] || '#fff', a + 75 + Math.cos(t) * 17, b + 60 + Math.sin(t) * 17, 14); } }, 75),
  kawung: (x, W, H, C) => ulang(W, H, 104, (a, b) => { for (let i = 0; i < 4; i++) { x.save(); x.translate(a, b); x.rotate(i * Math.PI / 2 + Math.PI / 4); titik(x, C[1], 0, 35, 19, 32); titik(x, C[0], 0, 35, 8, 18); x.restore(); } titik(x, C[2] || C[1], a, b, 6); titik(x, C[2] || C[1], a + 52, b + 52, 8); }),
  parang: (x, W, H, C) => { x.save(); x.rotate(-.7); for (let b = -W; b < W + H * 1.6; b += 88) { isi(x, C[1], -H, b, W + 2 * H, 9); for (let a = -H; a < W + H; a += 46) { x.beginPath(); x.moveTo(a, b + 18); x.bezierCurveTo(a + 42, b + 20, a - 6, b + 66, a + 38, b + 78); x.bezierCurveTo(a + 6, b + 82, a - 24, b + 52, a, b + 18); x.fillStyle = C[1]; x.fill(); } } x.restore(); },
  mega: (x, W, H, C) => ulang(W, H, 170, (a, b) => { for (let i = 4; i > 0; i--) { x.fillStyle = i % 2 ? C[1] : (C[2] || terang(C[0], .35)); x.beginPath(); x.ellipse(a, b, i * 23, i * 13, 0, 0, 7); x.ellipse(a + 34, b + 14, i * 17, i * 10, 0, 0, 7); x.fill(); } }, 85),
  camo: (x, W, H, C) => { const r = acakan(7); for (let i = 0; i < 46; i++) { const c = [C[1], C[2] || gelap(C[0], .55), gelap(C[0], .7)][i % 3], a = r() * W, b = r() * H; for (let j = 0; j < 4; j++) titik(x, c, a + r() * 70 - 35, b + r() * 40 - 20, 18 + r() * 28, 12 + r() * 16); } },
  denim: (x, W, H, C) => { x.globalAlpha = .3; for (let a = -H; a < W; a += 14) garis(x, '#fff', 2, [a, 0], [a + H, H]); x.globalAlpha = 1; },
  rajut: (x, W, H, C) => { x.globalAlpha = .22; ulang(W, H, 30, (a, b) => garis(x, '#000', 5, [a, b], [a + 15, b + 13], [a + 30, b])); x.globalAlpha = 1; },
  tiedye: (x, W, H, C) => { const w = [C[0], C[1], C[2] || '#ffd23f']; for (let r = 460; r > 0; r -= 24) { x.save(); x.translate(W / 2, H * .45); x.beginPath(); for (let t = 0; t <= 64; t++) { const a = t / 64 * 6.283, q = r + Math.sin(a * 7 + r * .03) * 16; x.lineTo(Math.cos(a) * q, Math.sin(a) * q); } x.fillStyle = w[(r / 24 | 0) % 3]; x.fill(); x.restore(); } },
  macan: (x, W, H, C) => { const r = acakan(3); ulang(W, H, 80, (a, b) => { const p = a + r() * 26, q = b + r() * 26; titik(x, gelap(C[0], .62), p, q, 15, 12); for (let i = 0; i < 4; i++) { const t = i * 1.6 + r(); titik(x, C[1], p + Math.cos(t) * 21, q + Math.sin(t) * 18, 9, 8); } }, 40); },
  sapi: (x, W, H, C) => { const r = acakan(11); for (let i = 0; i < 15; i++) { const a = r() * W, b = r() * H; for (let j = 0; j < 4; j++) titik(x, C[1], a + r() * 56, b + r() * 46, 26 + r() * 20, 20 + r() * 18); } },
  bintang: (x, W, H, C) => ulang(W, H, 120, (a, b) => ikon(x, 'bintang', a, b, .26, C[1]), 60),
  hati: (x, W, H, C) => ulang(W, H, 110, (a, b) => ikon(x, 'hati', a, b, .24, C[1]), 55),
  petir: (x, W, H, C) => ulang(W, H, 120, (a, b) => ikon(x, 'petir', a, b, .28, C[1]), 60),
  kucing: (x, W, H, C) => ulang(W, H, 140, (a, b) => ikon(x, 'kucing', a, b, .32, C[1], C[0]), 70),
  gradasi: (x, W, H, C) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(.1, C[0]); g.addColorStop(.95, C[1]); x.fillStyle = g; x.fillRect(0, 0, W, H); },
  blok: (x, W, H, C) => { poli(x, C[1], [0, H * .45], [W, H * .28], [W, H], [0, H]); poli(x, C[2] || '#fff', [0, H * .45], [W, H * .28], [W, H * .36], [0, H * .53]); },
};
