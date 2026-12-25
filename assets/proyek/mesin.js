// Mesin episode: membaca episode.json (naskah + arahan) dan jadwal.json (waktu dari suara.py), lalu menggambar frame lewat window.draw(t).
import { T, buatKarakter, buatBarang, buatLatar, LACI, KULIT } from './lemari/index.js';
import { kotak, grup, FONT, bahanGaris } from './lemari/inti.js';
import EP from './episode.json'; import JD from './jadwal.json'; import TAMBAHAN from './tambahan.js';
const W = 1080, H = 1920, CAP = { ukuran: 68, y: .66, nyala: '#ffd92e', biasa: '#ffffff', ...EP.caption };
const kv = document.createElement('canvas'); kv.width = W; kv.height = H; document.body.append(kv); const x = kv.getContext('2d');
const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true }); r.setSize(W, H); r.shadowMap.enabled = true;
const s = new T.Scene(), kam = new T.PerspectiveCamera(30, W / H, .1, 100), halus = v => v < 0 ? 0 : v > 1 ? 1 : v * v * (3 - 2 * v), salin = o => JSON.parse(JSON.stringify(o));
const nama = Object.keys(EP.tokoh), K = {}, dasar = {}; for (const n of nama) { const { suara, ...c } = EP.tokoh[n]; dasar[n] = c; K[n] = buatKarakter(salin(c)); K[n].grup.visible = false; s.add(K[n].grup); }
const cek = (n, di) => { if (!K[n]) throw new Error(`${di}: tokoh "${n}" tidak ada. Pilihan: ${nama.join(', ')}`); return n; };

// ---------- susun keadaan per segmen ----------
const SEG = [], SHOT = [], LATAR = {}; let st = { hiasan: [], latar: null, tampak: [], pos: {}, eks: {}, lirik: {}, pose: {}, slot: {}, pintu: 0 };
const PER_TOKOH = { ekspresi: 'eks', lirik: 'lirik', pose: 'pose' };
const tata = l => l.length === 1 ? [0] : l.length === 2 ? [-.97, .97] : l.map((_, i) => (i - (l.length - 1) / 2) * 1.85);
function terapkan(e, di, bicara) {
  const b = { ...salin(st), gerak: null, guncang: !!e.guncang, pintu0: st.pintu };
  if (e.latar) { b.latar = typeof e.latar === 'string' ? { id: e.latar } : e.latar; b.tampak = (e.hadir || (st.tampak.length ? st.tampak : nama)).map(n => cek(n, di)); b.pos = {}; const u = tata(b.tampak); b.tampak.forEach((n, i) => { b.pos[n] = [u[i], 0, null]; }); b.pose = {}; b.pintu = b.pintu0 = 0; b.lirik = {}; b.hiasan = []; }
  if (e.hiasan) b.hiasan = [].concat(e.hiasan).map(h => typeof h === 'string' ? { id: h } : h); for (const h of b.hiasan) if (!LACI.barang[h.id]) throw new Error(`${di}: hiasan "${h.id}" tidak ada di daftar barang`);
  for (const n of [].concat(e.muncul || [])) if (!b.tampak.includes(cek(n, di))) { b.tampak.push(n); b.pos[n] ||= [0, 0, null]; if (!e.posisi) { const u = tata(b.tampak); b.tampak.forEach((q, i) => { b.pos[q] = [u[i], 0, null]; }); } }
  if (e.hilang) b.tampak = b.tampak.filter(n => ![].concat(e.hilang).includes(n));
  for (const [k, q] of Object.entries(PER_TOKOH)) if (e[k] !== undefined) { if (typeof e[k] === 'string') { if (!bicara) throw new Error(`${di}: ${k} tanpa nama tokoh hanya untuk dialog`); b[q][bicara] = e[k]; } else for (const n in e[k]) b[q][cek(n, di)] = e[k][n]; }
  for (const n in e.barang || {}) b.slot[cek(n, di)] = { ...b.slot[n], ...e.barang[n] }; for (const n in e.ganti || {}) b.slot[cek(n, di)] = { ...b.slot[n], ...e.ganti[n] };
  for (const n in e.posisi || {}) b.pos[cek(n, di)] = [e.posisi[n][0], e.posisi[n][1] || 0, e.posisi[n][2] ?? null];
  if (e.gerak) { b.gerak = {}; for (const n in e.gerak) { const g = e.gerak[n], ttk = [b.pos[cek(n, di)].slice(0, 2), ...(Array.isArray(g.ke[0]) ? g.ke : [g.ke])]; b.gerak[n] = { ...g, ttk }; b.pos[n] = [...ttk[ttk.length - 1], g.rot ?? null]; } }
  if (e.pintu !== undefined) b.pintu = e.pintu; if (!b.latar) throw new Error(`${di}: adegan pertama harus punya "latar"`);
  b.kunci = JSON.stringify(b.latar); LATAR[b.kunci] ||= b.latar; st = salin({ hiasan: b.hiasan, latar: b.latar, tampak: b.tampak, pos: b.pos, eks: b.eks, lirik: b.lirik, pose: b.pose, slot: b.slot, pintu: b.pintu });
  for (const n in b.gerak || {}) if (b.gerak[n].lalu === 'hilang') st.tampak = st.tampak.filter(q => q !== n); return b;
}
let akhirShot = '', nd = 0;
const tambahShot = (t, sp, di, ins) => { let [j, tg] = String(sp).split(':'); if (tg) cek(tg, di); if (!['lebar', 'dua', 'sedang', 'dekat', 'sangat-dekat', 'insert', 'kamera'].includes(j)) throw new Error(`${di}: shot "${j}" tidak ada`); if (['sedang', 'dekat', 'sangat-dekat'].includes(j) && !tg) throw new Error(`${di}: shot "${j}" butuh nama tokoh, contoh "${j}:${nama[0]}"`); SHOT.push({ t, j, tg, ins, no: SHOT.length }); akhirShot = sp; };
JD.segmen.forEach(g => {
  const e0 = EP.adegan[g.i], di = `adegan ${g.i + 1}`, jalan = g.bagian === 'datang' || g.bagian === 'pergi', e = g.bagian === 1 ? e0.tengah : g.bagian === 'pergi' ? {} : g.bagian === 'datang' ? { ...e0, pose: undefined, gerak: undefined, shot: undefined, kamera: undefined, insert: undefined } : e0, b = terapkan(e, di, e0.tokoh);
  if (jalan) { // tokoh berjalan masuk ke, atau keluar dari, lokasi
    const masuk = g.bagian === 'datang', arah = (masuk ? e0.dari : e0.pergi) === 'kiri' ? -1 : 1, siapa = masuk && Array.isArray(e0.datang) ? e0.datang.map(n => cek(n, di)) : b.tampak, lama = g.selesai - g.mulai; b.gerak = {};
    for (const n of siapa) { const [px, pz, rot] = b.pos[n]; b.gerak[n] = masuk ? { ttk: [[px + (e0.dari === 'kanan' ? 2.3 : -2.3), pz], [px, pz]], cara: 'jalan', lama: lama * .92, rot } : { ttk: [[px, pz], [px + arah * 3.3, pz]], cara: 'jalan', lama: lama + .3 }; }
    SEG.push({ ...b, t: g.mulai, sampai: g.selesai, no: g.i }); if (masuk) tambahShot(g.mulai, 'lebar', di); else if (!['dua', 'lebar'].includes(akhirShot)) tambahShot(g.mulai, 'dua', di); return;
  }
  SEG.push({ ...b, t: g.mulai, sampai: g.selesai, bicara: e0.tokoh, no: g.i });
  const sp = e.kamera ? 'kamera' : e.shot || (e.insert ? 'insert' : null), lengkap = q => /^(sedang|dekat|sangat-dekat)$/.test(q) && e0.tokoh ? `${q}:${e0.tokoh}` : q;
  const sudah = SEG.length > 1 && SEG[SEG.length - 2].no === g.i && !g.bagian; // sudah dibuka oleh segmen datang
  if (sp) return sudah && sp === 'lebar' ? undefined : tambahShot(g.mulai, lengkap(sp), di, e.kamera || e.insert); if (g.bagian) return;
  if (e.latar && !sudah) { tambahShot(g.mulai, 'lebar', di); if (e0.tokoh && g.baris2 && g.selesai - g.mulai > 1.1) tambahShot(g.baris2, `sedang:${e0.tokoh}`, di); return; }
  if (!e0.tokoh) return tambahShot(g.mulai, 'dua', di);
  const m = `sedang:${e0.tokoh}`; tambahShot(g.mulai, ++nd % 5 === 0 && akhirShot !== 'dua' ? 'dua' : akhirShot === m ? `dekat:${e0.tokoh}` : m, di);
});
for (const k in LATAR) LATAR[k] = buatLatar(LATAR[k]);
const INS = grup(s, 0, 50, 0); const insert = new Map();
function buatInsert(o) { const g = new T.Group(), b = buatBarang({ layarKeDepan: true, ...o }); g.add(b); g.updateMatrixWorld(true); const q = new T.Box3().setFromObject(b), c = q.getCenter(new T.Vector3()), u = q.getSize(new T.Vector3()); b.position.sub(c); g.userData.jarak = Math.max(u.y, u.x * 1.75) * 2.55; if (o.pemegang && /^hp/.test(o.id)) { const p = dasar[cek(o.pemegang, 'insert')], kl = KULIT[p.kulit] || p.kulit || KULIT.kuning, bj = p.baju?.warna?.[0] || LACI.baju[p.baju?.id || p.baju]?.warna[0] || '#cccccc'; kotak(g, .34, .5, .3, kl, -.33, -.34, -.04, { r: .1 }); kotak(g, .16, .34, .14, kl, -.2, -.42, .11, { r: .06, rot: [0, 0, -.6] }); kotak(g, .5, .7, .4, bj, -.46, -.82, -.08, { r: .1 }); } return g; }

// ---------- akting ----------
const bicaraKini = t => JD.dialog.find(d => t >= d.mulai && t < d.mulai + d.lama), kedip = (t, o) => (t + o) % 2.9 < .11;
const arahMuka = (b, n) => { const [px, , rot] = b.pos[n]; if (rot !== null && rot !== undefined) return rot; const l = b.tampak.filter(q => q !== n); if (!l.length) return 0; const m = l.reduce((a, q) => a + b.pos[q][0], 0) / l.length; return Math.sign(m - px || 1) * .42; };
const GERAK_BICARA = [[-.25, .08], [-.9, .12], [-.45, .3], [-.7, .02]];
function akting(t, b) {
  const d = bicaraKini(t), slotKini = n => ({ ki: null, ka: null, ...dasar[n], ...b.slot[n] });
  for (const n of nama) {
    const k = K[n], g = b.gerak?.[n]; k.grup.visible = b.tampak.includes(n); if (!k.grup.visible) continue; const i = nama.indexOf(n), slot = slotKini(n);
    k._slot ||= { ki: null, ka: null, ...salin(dasar[n]) }; for (const q in { ...slot, ...k._slot }) { if (!['baju', 'celana', 'sepatu', 'rambut', 'topi', 'aksesoris', 'ki', 'ka'].includes(q)) continue; const a = JSON.stringify(slot[q] ?? null); if (a !== JSON.stringify(k._slot[q] ?? null)) { k.ganti(q, salin(slot[q] ?? null)); k._slot[q] = salin(slot[q] ?? null); } }
    const m = d?.tokoh === n ? d.mulut[Math.min(d.mulut.length - 1, Math.floor((t - d.mulai) * JD.fps))] : 0, [px, pz] = b.pos[n]; k.grup.position.set(px, 0, pz); k.grup.rotation.y = arahMuka(b, n);
    k.kepala.rotation.set(-m * .07, 0, Math.sin(t * 2.3 + i * 2) * .025 + m * Math.sin(t * 13 + i) * .035); k.atas.rotation.x = 0; k.atas.position.y = 0; k.atas.scale.y = 1 + Math.sin(t * 3.4 + i * 1.7) * .006 + m * .012; k.kaki.forEach(q => { q.rotation.x = 0; });
    const ps = b.pose[n] || {}, sisi = px > 0 ? 'ki' : 'ka'; for (const q of ['ki', 'ka']) { let p = ps[q] ?? (slot[q] ? 'pegang' : null); if (!p) { const gb = GERAK_BICARA[b.no % 4]; p = d?.tokoh === n && q === sisi ? [gb[0] * Math.min(1, (t - d.mulai) / .15) + Math.sin(t * 9) * .05, gb[1]] : 'diam'; } k.pose(q, p); }
    let e = b.eks[n] || dasar[n].ekspresi || 'netral'; const lawan = d ? (d.tokoh === n ? b.tampak.find(q => q !== n) : d.tokoh) : b.tampak.find(q => q !== n), lk = b.lirik[n] || (lawan && b.pos[lawan] ? [Math.sign(b.pos[lawan][0] - px) * .6, 0] : [0, 0]);
    k.wajah({ ekspresi: e, mulut: m > .05 ? Math.max(.2, m) : ['tertawa', 'kaget', 'panik'].includes(e) && d?.tokoh !== n ? undefined : 0, lirik: lk, kedip: kedip(t, .4 + i * 1.1) && !['kaget', 'panik', 'pingsan', 'tertawa'].includes(e) });
    const awal = t - b.t; if (e === 'kaget' && awal < .16 && awal >= 0 && (SEG[b.urut - 1]?.eks[n] || '') !== 'kaget') k.atas.position.y = Math.sin(awal / .16 * Math.PI) * .12;
    if (g) { const L = g.ttk.slice(1).map((p, j) => Math.hypot(p[0] - g.ttk[j][0], p[1] - g.ttk[j][1])), tot = L.reduce((a, c) => a + c, 0), lama = g.lama || b.sampai - b.t, q = Math.max(0, Math.min(1, awal / lama)), lari = g.cara === 'lari', f = lari ? 18 : 10; if (q >= 1 && g.lalu === 'hilang') { k.grup.visible = false; continue; }
      if (q < 1 && tot) { let w = q * tot, j = 0; while (j < L.length - 1 && w > L[j]) w -= L[j++]; const [a, c] = [g.ttk[j], g.ttk[j + 1]], u = w / (L[j] || 1); k.grup.position.set(a[0] + (c[0] - a[0]) * u, Math.abs(Math.sin(awal * f)) * (lari ? .14 : .05), a[1] + (c[1] - a[1]) * u); k.grup.rotation.y = Math.atan2(c[0] - a[0], c[1] - a[1]); k.atas.rotation.x = lari ? .2 : .04; const ay = lari ? 1 : .5; k.kaki.forEach((z, v) => { z.rotation.x = Math.sin(awal * f + v * Math.PI) * ay; }); if (!slot.ka) k.pose('ka', [Math.sin(awal * f) * ay, .1]); if (!slot.ki) k.pose('ki', [-Math.sin(awal * f) * ay, .1]); } }
  }
}
// ---------- kamera ----------
function kamera(t, sh, t1, b) {
  const q = Math.max(0, Math.min(1, (t - sh.t) / (t1 - sh.t))), arahKe = sh.no % 2 ? 1 : -1; let P, L, fov = 30, dorong = .35, roll = .028 * arahKe;
  if (sh.j === 'kamera') { ({ pos: P, arah: L, fov = 30, dorong = .4, miring: roll = 0 } = sh.ins); }
  else if (sh.tg) { const k = K[sh.tg], [px, pz] = b.pos[sh.tg], h = dasar[sh.tg].tinggi || 1, D = { sedang: [7.9, 2.42, 2.75, .35], dekat: [6.2, 2.45, 2.75, .4], 'sangat-dekat': [4.7, 2.7, 2.88, .5] }[sh.j]; P = [px * .2 + (sh.no % 3 - 1) * .12, D[2] * h + (sh.no % 2) * .12, pz + D[0] * (h < .9 ? .88 : 1)]; L = [px * .965 + (sh.j === 'sedang' ? 0 : Math.sin(k.grup.rotation.y) * (sh.j === 'dekat' ? .12 : .26)), D[1] * h, pz]; dorong = sh.j === 'sangat-dekat' ? .36 : D[3]; if (sh.j === 'sangat-dekat') roll *= 1.6; }
  else { const X = b.tampak.map(n => b.pos[n][0]), a = Math.min(...X, 0), c = Math.max(...X, 0), Z = Math.max(...b.tampak.map(n => b.pos[n][1]), 0), l = sh.j === 'lebar', d = Math.min(26, Math.max(l ? 18 : 13.5, (c - a + 2.3) / .2805 * (l ? 1.27 : 1.03))); fov = 28; P = [(a + c) / 2, l ? 3.1 : 2.75, Z + d]; L = [(a + c) / 2, l ? 2.05 : 2.15, Z]; dorong = l ? .9 : .4; roll = 0; }
  const p = new T.Vector3(...P), o = new T.Vector3(...L); p.lerp(o, dorong * q / p.distanceTo(o)); const g = b.guncang ? Math.exp(-(t - b.t) * 7) * .07 : 0; p.x += Math.sin(t * 71) * g; p.y += Math.cos(t * 83) * g;
  kam.fov = fov; kam.position.copy(p); kam.lookAt(o); kam.rotateZ(roll); kam.updateProjectionMatrix(); kam.updateMatrixWorld(); bahanGaris.uniforms.tebal.value = sh.tg || sh.j === 'insert' ? .0023 : .0019;
}
// ---------- tulisan ----------
let tulisan = true;
function caption(t) {
  if (!tulisan) return;
  const d = JD.dialog.findLast(d => t >= d.mulai - .02); if (!d || t > d.mulai + d.lama + .22) return; const w = t - d.mulai, kb = Math.max(0, d.baris.findLastIndex(b => w >= b[0][1] - .03)), kt = d.baris[kb], m = kb ? kt[0][1] : 0, kini = Math.max(0, kt.findLastIndex(([, a]) => w >= a - .015));
  const p = Math.min(1, (w - m + .03) / .1), sk = .85 + .15 * p + .05 * Math.sin(p * Math.PI); let u = CAP.ukuran; const huruf = () => { x.font = `900 ${u}px ${FONT}`; }, ukur = () => { huruf(); const sp = x.measureText(' ').width + u * .1, l = kt.map(([a]) => x.measureText(a).width); return [sp, l, l.reduce((a, c) => a + c, 0) + sp * (l.length - 1)]; }; let [sp, l, lb] = ukur(); if (lb > 900) { u *= 900 / lb; [sp, l, lb] = ukur(); }
  x.save(); x.translate(W / 2, H * CAP.y); x.scale(sk, sk); x.textBaseline = 'middle'; x.textAlign = 'center'; x.lineJoin = 'round';
  for (const lapis of [0, 1]) { let a = -lb / 2; kt.forEach(([k, w0], j) => { const q = j === kini ? Math.min(1, Math.max(0, (w - w0 + .015) / .07)) : 0; x.save(); x.translate(a + l[j] / 2, 0); x.scale(1 + .06 * q, 1 + .06 * q); if (!lapis) { x.lineWidth = u * .24; x.strokeStyle = '#15111f'; x.strokeText(k, 0, 0); x.strokeText(k, 0, u * .06); } else { x.fillStyle = j === kini ? CAP.nyala : CAP.biasa; x.fillText(k, 0, 0); } x.restore(); a += l[j] + sp; }); } x.restore();
}
function tanda() { if (!EP.kanal) return; x.save(); x.globalAlpha = EP.watermark?.opacity ?? .5; x.font = `800 40px ${FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = 'rgba(20,15,35,.75)'; x.shadowBlur = 8; x.shadowOffsetY = 2; x.fillStyle = '#fff'; x.fillText(EP.kanal, W / 2, H * (EP.watermark?.y ?? .755)); x.restore(); }

// Tokoh tidak boleh menembus dinding: di dalam ruang batasnya x -2.75..2.75 dan z > -2.6, kecuali lewat bukaan pintu atau maju melewati kamera.
JD.segmen.forEach((g, i) => { const b = SEG[i], l = LATAR[b.kunci]; if (!l.dalam || g.bagian === 'datang' || g.bagian === 'pergi') return; for (const n in b.gerak || {}) for (const [x, z] of b.gerak[n].ttk) { const pintu = l.pintu && Math.abs(x - (l.id === 'ruang-tamu' ? 2.95 : l.id === 'lorong-kos' ? 0 : -2.95)) < .5; if ((Math.abs(x) > 2.75 || z < -2.6) && !pintu) throw new Error(`adegan ${g.i + 1}: ${n} menembus dinding ${l.id} di [${x}, ${z}]. Untuk keluar, pakai "ke": [[x, 6], [x, 20]] (lari melewati kamera), atau lewat pintu bila latarnya punya pintu`); } });
// Hiasan: barang atau kucing yang ditaruh di lokasi, ikut buram bersama latar saat close-up.
const HIAS = new Map();
function hiasi(b, l, t) { l._hias ||= []; for (const o of l._hias) o.visible = false; for (const h of b.hiasan) { const k = b.kunci + JSON.stringify(h); let o = HIAS.get(k); if (!o) { o = buatBarang({ layarKeDepan: true, ...h }); if (h.skala) o.scale.setScalar(h.skala); o.position.set(...(h.di || [2.4, 0, -1.6])); o.rotation.y = h.putar || 0; l.grup.add(o); l._hias.push(o); HIAS.set(k, o); } o.visible = true; o.traverse(m => { if (m.name === 'ekor') m.rotation.set(Math.sin(t * 2.1) * .12, 0, Math.sin(t * 2.7) * .28); if (m.name === 'kelopak') m.visible = (t + 1.3) % 3.4 < .13; if (m.name === 'kepala') m.rotation.set(0, Math.sin(t * .7) * .25, Math.sin(t * 1.1) * .05); if (m.name === 'baling') m.rotation.z = t * 17; }); } }
SEG.forEach((b, i) => { b.urut = i; }); let latarKini;
window.TOTAL = JD.total; window.SHOTS = SHOT.map(q => [+q.t.toFixed(2), q.j + (q.tg ? ':' + q.tg : '')]);
const segDi = t => SEG[Math.max(0, SEG.findLastIndex(q => t >= q.t - 1e-4))], shotDi = t => Math.max(0, SHOT.findLastIndex(q => t >= q.t - 1e-4));
const kvA = document.createElement('canvas'); kvA.width = W; kvA.height = H; const xa = kvA.getContext('2d');
window.draw = t => {
  const bk = (JD.beku || []).find(q => t >= q.t && t < q.t + q.lama); if (bk) { bekukan(t, bk); TAMBAHAN.atas?.({ t, x, W, H }); return; }
  const q = (JD.transisi || []).find(q => Math.abs(t - q.t) < q.lama / 2);
  if (!q) gambar(t, segDi(t), shotDi(t));
  else { // dua adegan disambung: a = lama, b = baru
    const u = (t - q.t) / q.lama + .5, a = () => gambar(t, segDi(q.t - .01), shotDi(q.t - .01)), b = () => gambar(t, segDi(q.t), shotDi(q.t));
    if (q.jenis === 'geser') { const e = u < .5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2; a(); xa.drawImage(kv, 0, 0); b(); const g = Math.round(e * W) * q.arah; x.drawImage(kv, W * q.arah - g, 0); x.drawImage(kvA, -g, 0); }
    else if (q.jenis === 'larut') { a(); xa.drawImage(kv, 0, 0); b(); x.save(); x.globalAlpha = 1 - halus(u); x.drawImage(kvA, 0, 0); x.restore(); }
    else {
      u < .5 ? a() : b(); const f = q.ket ? .22 : .5, k = Math.min(1, Math.min(u, 1 - u) / f); x.save(); x.fillStyle = '#17121f';
      if (q.jenis === 'iris') { x.beginPath(); const R = Math.max(.01, (1 - halus(k)) * 1300); x.rect(0, 0, W, H); x.moveTo(W / 2 + R, H * .42); x.arc(W / 2, H * .42, R, 0, Math.PI * 2, true); x.closePath(); x.fill('evenodd'); } else { x.globalAlpha = halus(k); x.fillRect(0, 0, W, H); }
      if (q.ket) { x.globalAlpha = halus((k - .6) / .4); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; let s = 78; x.font = `900 ${s}px ${FONT}`; const l = x.measureText(q.ket).width; if (l > 900) x.font = `900 ${s * 900 / l}px ${FONT}`; x.fillText(q.ket, W / 2, H * .46); } x.restore();
    }
  }
  tanda(); caption(t); TAMBAHAN.atas?.({ t, x, W, H });
};
// Freeze frame: gambar berhenti, memucat, muka tokoh dilingkari dan diberi tulisan tangan.
function bekukan(t, f) {
  const tb = f.t - .001, w = t - f.t; gambar(tb, segDi(tb), shotDi(tb)); const kp = K[f.tokoh].kepala, a = kp.localToWorld(new T.Vector3(0, .46, .3)), c = kp.localToWorld(new T.Vector3(.5, .46, .3)); a.project(kam); c.project(kam);
  const z = 1.06 + .05 * halus(w / .25), px = (a.x + 1) / 2 * W, py = (1 - a.y) / 2 * H, r0 = Math.max(120, Math.hypot((c.x - a.x) / 2 * W, (c.y - a.y) / 2 * H)), R = Math.min(r0 * 1.36 * z, Math.max(150, Math.min(px, W - px) - 58));
  xa.drawImage(kv, 0, 0); x.save(); x.filter = 'grayscale(.88) contrast(1.12) brightness(.96)'; x.setTransform(z, 0, 0, z, px * (1 - z), py * (1 - z)); x.drawImage(kvA, 0, 0); x.restore(); if (w < .1) { x.fillStyle = `rgba(255,255,255,${.75 * (1 - w / .1)})`; x.fillRect(0, 0, W, H); }
  const fr = Math.floor(t * 8), ac = k => { const s = Math.sin(fr * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s) - .5; }, coret = (p, warna, tebal, m) => { const n = Math.floor(p.length * m); if (n < 2) return; x.strokeStyle = warna; x.lineWidth = tebal; x.lineCap = x.lineJoin = 'round'; x.beginPath(); p.slice(0, n).forEach(([u, v], i) => i ? x.lineTo(u, v) : x.moveTo(u, v)); x.stroke(); };
  const L = []; for (let i = 0; i <= 90; i++) { const u = -2.3 + i / 90 * 7.0; L.push([px + Math.cos(u) * (R + i * .35) + Math.sin(u * 3 + ac(1) * 2) * 5, py + Math.sin(u) * (R * .93 + i * .3) + Math.cos(u * 2 + ac(2) * 2) * 5]); } coret(L, '#ff3b30', 16, halus((w - .12) / .42));
  const ty = Math.min(H * .735, Math.max(H * .6, py + R + 290)), sx = px > W / 2 ? W * .22 : W * .78, ex = px + (sx - px) * .5, ey = py + Math.sqrt(Math.max(0, R * R - (ex - px) ** 2)) * .93 + 46, qx = ex + (sx - ex) * .15, qy = ty - 60, P = []; for (let i = 0; i <= 24; i++) { const u = i / 24, m = (1 - u) ** 2, n = 2 * u * (1 - u), o = u * u; P.push([m * (sx + (sx < px ? -40 : 40)) + n * qx + o * ex, m * (ty - 20) + n * qy + o * ey]); }
  if (ty - 60 > ey + 50) { coret(P, '#ffe14d', 13, halus((w - .5) / .2)); if (w > .68) { const [u, v] = P[24], [m, n] = P[20], s = Math.atan2(v - n, u - m); coret([[u - Math.cos(s - .6) * 58, v - Math.sin(s - .6) * 58], [u, v], [u - Math.cos(s + .6) * 58, v - Math.sin(s + .6) * 58]], '#ffe14d', 13, 1); } }
  const k = Math.min(1, Math.max(0, (w - .6) / .14)); if (k > 0) { const kt = f.teks.split(' '), br = [''], u = 100; x.save(); x.font = `${u}px "Permanent Marker"`; for (const q of kt) { const g = (br[br.length - 1] + ' ' + q).trim(); if (x.measureText(g).width > 760 && br[br.length - 1]) br.push(q); else br[br.length - 1] = g; } if (br.length === 1 && kt.length > 2 && x.measureText(br[0]).width > 560) { const h = Math.ceil(kt.length / 2); br.splice(0, 1, kt.slice(0, h).join(' '), kt.slice(h).join(' ')); }
    x.translate(W / 2 + ac(3) * 3, ty + ac(4) * 3); x.rotate(-.045 + ac(5) * .008); const s = .7 + .3 * k + .1 * Math.sin(k * Math.PI); x.scale(s, s); x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; br.forEach((q, i) => { x.lineWidth = 22; x.strokeStyle = '#17121f'; x.strokeText(q, 0, i * 108); }); br.forEach((q, i) => { x.fillStyle = '#ffe14d'; x.fillText(q, 0, i * 108); }); x.restore(); }
}
function gambar(t, b, is) {
  const sh = SHOT[is], t1 = SHOT[is + 1]?.t ?? JD.total, l = LATAR[b.kunci]; if (l !== latarKini) { latarKini?.lepas(s); l.pasang(s); latarKini = l; }
  l.gerak(t); if (l.pintu) l.pintu.rotation.y = -1.45 * (b.pintu0 + (b.pintu - b.pintu0) * halus((t - b.t) / .18)); akting(t, b); hiasi(b, l, t); kamera(t, sh, t1, b); INS.visible = false; TAMBAHAN.tiap?.({ t, b, K, latar: l, kam, scene: s, T, shot: sh });
  const dekat = sh.tg || sh.j === 'insert', tampil = b.tampak.filter(n => K[n].grup.visible);
  if (!dekat) { l.grup.visible = true; s.background = l.langit; r.setSize(W, H, false); r.render(s, kam); x.drawImage(r.domElement, 0, 0, W, H); }
  else {
    const ins = sh.j === 'insert'; nama.forEach(n => { K[n].grup.visible = false; }); l.grup.visible = true; s.background = l.langit; if (ins) { kam.position.set(.6, 2.8, 5); kam.lookAt(.8, 2.6, 0); kam.updateMatrixWorld(); }
    r.setSize(W / 2, H / 2, false); r.render(s, kam); x.filter = `blur(${ins ? 16 : 7}px)`; x.drawImage(r.domElement, -24, -40, W + 48, H + 80); x.filter = 'none'; l.grup.visible = false; s.background = null; r.setSize(W, H, false);
    if (ins) { const k = JSON.stringify(sh.ins); if (!insert.has(k)) { insert.set(k, buatInsert(sh.ins)); INS.add(insert.get(k)); } INS.children.forEach(c => { c.visible = c === insert.get(k); }); INS.visible = true; const j = insert.get(k).userData.jarak * (1 - .07 * (t - sh.t) / (t1 - sh.t)); kam.position.set(j * .04, 50 + j * .05, j); kam.lookAt(0, 49.98 - j * .025, 0); kam.rotateZ(.045); kam.updateMatrixWorld(); } else K[sh.tg].grup.visible = tampil.includes(sh.tg);
    r.render(s, kam); x.drawImage(r.domElement, 0, 0); l.grup.visible = true; tampil.forEach(n => { K[n].grup.visible = true; });
  }
}

// ---------- pemeriksaan tata letak: tanpa menggambar, hanya menghitung posisi di layar ----------
const kotakMuka = n => { const k = K[n].kepala, P = []; for (const x of [-.42, .42]) for (const y of [.08, .84]) { const v = k.localToWorld(new T.Vector3(x, y, .46)).project(kam); P.push([(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z]); } const X = P.map(p => p[0]), Y = P.map(p => p[1]); return { x0: Math.min(...X), x1: Math.max(...X), y0: Math.min(...Y), y1: Math.max(...Y), z: k.getWorldPosition(new T.Vector3()).distanceTo(kam.position) }; };
const irisan = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0)), luas = a => (a.x1 - a.x0) * (a.y1 - a.y0);
window.TATA = () => {
  const M = [], lapor = (t, no, s) => { if (!M.some(m => m.no === no && m.s === s)) M.push({ t: +t.toFixed(2), no, s }); }; let kucing = 0;
  SHOT.forEach((sh, i) => {
    const t1 = SHOT[i + 1]?.t ?? JD.total; if (t1 - sh.t < .3) lapor(sh.t, segDi(sh.t).no + 1, `shot hanya ${(t1 - sh.t).toFixed(2)} detik, terasa berkedip`); if (t1 - sh.t > 6) lapor(sh.t, segDi(sh.t).no + 1, `shot ${(t1 - sh.t).toFixed(1)} detik tanpa potongan, terasa diam`);
    for (const f of [.2, .55, .9]) {
      const t = sh.t + (t1 - sh.t) * f; if ((JD.transisi || []).some(q => Math.abs(t - q.t) < q.lama / 2)) continue; const b = segDi(t), no = b.no + 1, l = LATAR[b.kunci]; akting(t, b); hiasi(b, l, t); kamera(t, sh, t1, b); s.updateMatrixWorld(true); l.grup.updateMatrixWorld(true); if (sh.j === 'insert') continue;
      const tampil = b.tampak.filter(n => K[n].grup.visible && !b.gerak?.[n]), lihat = sh.tg ? tampil.filter(n => n === sh.tg) : tampil, kt = Object.fromEntries(lihat.map(n => [n, kotakMuka(n)])), d = bicaraKini(t);
      for (const n of lihat) { const q = kt[n]; if (sh.j !== 'kamera' && (q.x0 < 8 || q.x1 > W - 8 || q.y0 < 0)) lapor(t, no, `muka ${n} terpotong tepi layar`); if (d && q.y1 > H * (CAP.y - .025) && q.y0 < H * CAP.y) lapor(t, no, `caption menutupi muka ${n}`); for (const m of lihat) if (m !== n && kt[m].z < q.z - .3 && irisan(q, kt[m]) > luas(q) * .3) lapor(t, no, `muka ${n} tertutup ${m}`); }
      if (sh.tg && !tampil.includes(sh.tg) && !b.gerak?.[sh.tg]) lapor(t, no, `kamera mengarah ke ${sh.tg} yang tidak ada di adegan`); if (d && !b.tampak.includes(d.tokoh)) lapor(t, no, `${d.tokoh} bicara tapi tidak ada di adegan`);
      for (const n of b.tampak) for (const m of b.tampak) if (n < m && !b.gerak?.[n] && !b.gerak?.[m] && Math.hypot(b.pos[n][0] - b.pos[m][0], b.pos[n][1] - b.pos[m][1]) < 1.05) lapor(t, no, `${n} dan ${m} berdiri menembus satu sama lain`);
      for (const h of b.hiasan) if (h.id === 'kucing-oren') { const v = new T.Vector3(...(h.di || [2.4, 0, -1.6])); v.y += .6; v.project(kam); const px = (v.x + 1) / 2 * W, py = (1 - v.y) / 2 * H; if (px > 30 && px < W - 30 && py > 0 && py < H && !lihat.some(n => px > kt[n].x0 - 40 && px < kt[n].x1 + 40 && py > kt[n].y0 && py < kt[n].y1 + (kt[n].y1 - kt[n].y0) * 2.4)) kucing++; }
    }
  });
  return { masalah: M, kucing, shot: SHOT.length };
};
// ---------- storyboard ----------
const LOKASI = k => k.id.replace(/-/g, ' ').toUpperCase() + (k.waktu ? ', ' + k.waktu : '');
const panelSB = () => { const o = []; let lk = ''; SEG.forEach((b, i) => { const e = EP.adegan[b.no], g = JD.segmen[i], baru = b.kunci !== lk, p = { b, t: b.t + (b.sampai - b.t) * .6, no: b.no + 1, lokasi: baru ? LOKASI(b.latar) : '', durasi: b.sampai - b.t }; lk = b.kunci;
    if (baru && g.bagian === 0 && SHOT.some(q => q.t > b.t && q.t < b.sampai)) { const u = SHOT.find(q => q.t > b.t); o.push({ ...p, t: b.t + (u.t - b.t) * .6, catat: 'Memperlihatkan tempatnya', durasi: u.t - b.t }); p.lokasi = ''; p.t = u.t + (b.sampai - u.t) * .5; p.durasi = b.sampai - u.t; }
    if (e.keterangan && g.bagian === 0) p.kartu = e.keterangan;
    if (g.bagian === 'datang') p.catat = 'Masuk ke lokasi'; else if (g.bagian === 'pergi') p.catat = 'Berjalan keluar'; else { const c = g.bagian ? e.tengah?.catatan : e.catatan; if (e.teks) { p.tokoh = e.tokoh; p.teks = g.bagian ? '(masih bicara)' : e.teks; } p.catat = c || (e.insert && !g.bagian ? 'Close-up: ' + (e.insert.teks || LACI.barang[e.insert.id]?.nama || e.insert.id) : e.teks ? '' : '(tanpa dialog)'); } o.push(p); }); return o; };
window.STORYBOARD = hal => {
  const S = panelSB(), KOL = 4, BR = 3, PH = KOL * BR; if (hal * PH >= S.length) return null; const pw = 360, ph = 640, tx = 190, jr = 34, at = hal ? 70 : 190, isi = S.slice(hal * PH, (hal + 1) * PH), v = document.createElement('canvas'); v.width = jr + KOL * (pw + jr); v.height = at + Math.ceil(isi.length / KOL) * (ph + tx + jr) + 20; const c = v.getContext('2d'); c.fillStyle = '#f7f3ea'; c.fillRect(0, 0, v.width, v.height); c.textBaseline = 'alphabetic';
  const tulis = (s, x0, y, u, w, warna, maks, tebal = 800) => { c.font = `${tebal} ${u}px Inter, sans-serif`; c.fillStyle = warna; const br = ['']; for (const k of String(s).split(' ')) { const q = (br[br.length - 1] + ' ' + k).trim(); if (c.measureText(q).width > w && br[br.length - 1]) br.push(k); else br[br.length - 1] = q; } if (br.length > maks) { br.length = maks; br[maks - 1] = br[maks - 1].replace(/.{2}$/, '…'); } br.forEach((q, i) => c.fillText(q, x0, y + i * u * 1.25)); return y + br.length * u * 1.25; };
  if (!hal) { tulis(EP.judul || 'Storyboard', jr, 92, 64, v.width - 2 * jr, '#23202b', 1, 900); tulis(`Storyboard  |  sekitar ${Math.round(JD.total)} detik  |  ${S.length} panel  |  ${EP.kanal || ''}`, jr, 142, 28, v.width - 2 * jr, '#7a7285', 1); } else tulis(`${EP.judul || ''}  (halaman ${hal + 1})`, jr, 46, 28, 900, '#7a7285', 1);
  tulisan = false; isi.forEach((p, i) => { const x0 = jr + (i % KOL) * (pw + jr), y0 = at + (i / KOL | 0) * (ph + tx + jr); window.draw(p.t); c.save(); c.beginPath(); c.roundRect(x0, y0, pw, ph, 18); c.clip(); c.drawImage(kv, x0, y0, pw, ph); c.restore(); c.strokeStyle = '#23202b'; c.lineWidth = 4; c.beginPath(); c.roundRect(x0, y0, pw, ph, 18); c.stroke();
    const n = String(hal * PH + i + 1); c.fillStyle = '#23202b'; c.beginPath(); c.roundRect(x0 + 12, y0 + 12, 30 + n.length * 20, 48, 12); c.fill(); tulis(n, x0 + 27, y0 + 47, 32, 90, '#ffd92e', 1, 900);
    const pita = p.lokasi || (p.kartu ? '"' + p.kartu + '"' : ''); if (pita) { c.font = '800 22px Inter, sans-serif'; const l = Math.min(pw - 24, c.measureText(pita).width + 28); c.fillStyle = p.lokasi ? '#e23b3b' : '#23202b'; c.beginPath(); c.roundRect(x0 + 12, y0 + ph - 52, l, 40, 10); c.fill(); tulis(pita, x0 + 26, y0 + ph - 24, 22, pw - 50, '#fff', 1); }
    let y = y0 + ph + 34; const wr = p.tokoh && (dasar[p.tokoh].baju?.warna?.[0] || '#7c4dff'); if (p.tokoh) { c.fillStyle = wr; c.beginPath(); c.arc(x0 + 9, y - 8, 9, 0, 7); c.fill(); c.strokeStyle = '#23202b'; c.lineWidth = 2; c.stroke(); } tulis(p.tokoh ? p.tokoh.replace(/-/g, ' ').toUpperCase() : 'GAMBAR', x0 + (p.tokoh ? 26 : 0), y, 21, 220, '#7a7285', 1); c.textAlign = 'right'; tulis(`${p.durasi.toFixed(1)} dtk`, x0 + pw, y, 21, 120, '#a49cb0', 1); c.textAlign = 'left'; y += 32; if (p.teks) y = tulis(p.teks, x0, y, 26, pw, '#23202b', 3); if (p.catat) tulis(p.catat, x0, y + (p.teks ? 2 : 0), 21, pw, '#7a7285', p.teks ? 2 : 4, 500); }); tulisan = true; return v.toDataURL('image/jpeg', .88);
};
window.siap = true;
