# Lemari: tokoh, baju, barang, latar

Baca file ini saat merancang tokoh atau latar, atau saat menambah item. Untuk membuat episode, item cukup disebut di `episode.json` (lihat `arahan.md`); potongan kode di bawah hanya perlu untuk `tambahan.js` atau proyek di luar mesin episode. Perintah dijalankan dari folder skill.

Semua item dibuat dengan kode (tanpa file model) dan memakai satu rig yang sama, jadi item apa pun bisa dipasangkan. Warna, motif, dan tulisan bisa diganti lewat opsi, sehingga satu item menghasilkan banyak variasi.

## Memilih item

1. Baca `daftar.md` untuk id yang tersedia, dan lihat gambar di `katalog/katalog-<laci>.jpg` sebelum memilih. Nama saja sering tidak cukup untuk menilai bentuk.
2. Mulai dari `STELAN` yang paling dekat, lalu ganti beberapa slot. Ini lebih cepat dan lebih serasi daripada menyusun dari nol.
3. Untuk tokoh utama, kunci satu warna dominan per tokoh dan jangan ubah antar-shot. Di layar HP, penonton mengenali tokoh dari warna, bukan wajah. Beda episode boleh ganti baju asal warnanya tetap.
4. Untuk figuran, pakai `karakterAcak(benih, {tag})`. Benih yang sama selalu menghasilkan orang yang sama.

## Melihat hasil

Perlu Node, Playwright + Chromium, dan npm (three dan esbuild dipasang otomatis ke folder kerja sementara).

```bash
node scripts/lemari.cjs tokoh anak-kos,ibu-kos --keluar hasil          # stelan jadi
node scripts/lemari.cjs tokoh tokoh.json --putar -0.35,1.2,2.8         # konfigurasi sendiri, 3 sudut
node scripts/lemari.cjs tokoh acak:1,2,3                               # figuran
node scripts/lemari.cjs katalog baju topi                              # lembar katalog
node scripts/lemari.cjs tekstur                                        # PNG motif + baju untuk program lain
```

`tokoh.json` berisi satu konfigurasi atau daftar konfigurasi. Perlihatkan gambar tokoh ke pengguna sebelum menganimasikan, karena mengubah kostum setelah semua shot dirender berarti render ulang.

## Memakai di adegan

Salin `assets/lemari/` ke proyek (jangan impor langsung dari folder skill, supaya proyek tetap jalan bila skill berubah), lalu bundel dengan esbuild bersama paket `three`.

```js
import { T, STELAN, buatKarakter, buatBarang, karakterAcak } from './lemari/index.js';

const dodo = buatKarakter({
  kulit: 'sawo',                       // terang|kuning|sawo|cokelat|gelap atau '#hex'
  baju: { id: 'hoodie', warna: ['#f07f1f', '#fff'], teks: 'BDG' },
  celana: 'jeans', sepatu: 'sneakers',
  rambut: { id: 'acak', warna: '#2f2430' }, topi: 'terbalik',
  aksesoris: ['tws', { id: 'ransel', warna: ['#333'] }],
  ka: { id: 'hp', layar: { judul: 'SALDO', angka: 'Rp0' } },   // ki = tangan kiri, ka = tangan kanan
  ekspresi: 'senang', tinggi: 1,       // cewek:true menambah bulu mata; tinggi .78 untuk anak-anak
});
scene.add(dodo.grup);                  // telapak di y=0, wajah ke +z, tinggi sekitar 3,3 satuan

// per frame
dodo.kepala.rotation.z = Math.sin(t * 5) * .05;
dodo.wajah({ ekspresi: 'kaget', mulut: volume, lirik: [-1, 0], kedip: false });   // mulut 0-1 dari volume suara
dodo.pose('ka', 'telepon');            // diam|pegang|tunjuk|angkat|lambai|telepon|pinggang|jinjing atau [x, z]
dodo.kaki[0].rotation.x = Math.sin(t * 8) * .5;
dodo.ganti('topi', 'helm-ojol');       // ganti slot apa pun di tengah adegan; null untuk melepas
```

- `ki`/`ka` adalah kiri/kanan **di layar** saat tokoh menghadap kamera.
- Barang di tangan otomatis tetap tegak saat `pose` dipakai. Bila lengan diputar manual, putar juga `genggam`.
- Layar HP menghadap pemegangnya. Untuk close-up layar, buat `buatBarang({ id: 'hp', layarKeDepan: true, layar: {...} })`.
- Item bertanda "properti set" (motor, kasur, gerobak) titik nolnya di lantai; tambahkan ke scene, bukan ke tangan.
- `kipas-angin`: putar `barang.userData.baling.rotation.z`.
- Rok, sarung, dan gaun berupa satu blok, jadi ayunan kaki sebaiknya kecil (sekitar 0,2 radian).
- Tebal garis: `bahanGaris.uniforms.tebal.value` (bawaan 0.0021). Garis tidak ikut membesar saat kamera mendekat.

## Opsi item

| Opsi | Berlaku untuk |
|---|---|
| `warna: ['#utama', '#kedua', '#aksen']` | semua; yang tidak diisi memakai bawaan |
| `pola: 'camo'` | baju, celana, bantal, kasur |
| `teks` | kaos-tulisan, hoodie, crewneck, jersey, jaket-varsity, jaket-ojol, baseball, trucker, helm-ojol, lanyard, buku, papan, gerobak, nasi-kotak, uang, hp-jadul |
| `ikon: 'hati'` | kaos-ikon (hati, petir, bintang, api, kucing, daun) |
| `nomor` | jersey |
| `dasi: false` | jas, seragam |
| `aksen` | rambut berikat (warna ikat) |
| `skala` | barang |

## Latar

Ada 26 tempat di `katalog/katalog-latar.jpg`; id, waktu bawaan, dan jumlah varian warna ada di `daftar.md`.

```bash
node scripts/lemari.cjs latar gang,warteg --waktu siang,malam --varian 0,1   # lihat kombinasi; --kosong 1 tanpa tokoh
```

```js
import { buatLatar } from './lemari/index.js';
const latar = buatLatar({ id: 'teras-kos', waktu: 'malam', varian: 1, teks: 'KOS PAK RT' });   // atau buatLatar('gang')
latar.pasang(scene);      // memasang set, langit, dan lampunya sekaligus; jangan tambah lampu sendiri
latar.gerak(t);           // per frame: awan, kipas, mobil, bendera, lampu, penonton. Ditentukan oleh t, aman untuk render paralel
latar.lepas(scene);       // sebelum memasang latar lain
if (latar.pintu) latar.pintu.rotation.y = -1.45;   // kamar-kos, ruang-tamu, rumah-sakit: pintu sungguhan yang bisa dilewati
```

- Tokoh berdiri di `z=0`, `x` antara -2 dan 2. Dinding belakang di `z=-3.3`. Kamera di +z; bingkai awal yang lega untuk 9:16: posisi `(0, 3.1, 16.5..19)`, arah `(0, 2.2, 0)`, fov 28.
- `warna: ['#utama', '#aksen', '#lantai']` mengganti palet; `teks` mengganti papan nama atau tulisan utama (boleh daftar baris).
- `studio` varian 4 adalah layar hijau. `dramatis` untuk 0,5-1 detik momen kaget, tanpa lantai.
- `pasar` dan `angkringan` punya figuran; matikan dengan `ramai: false` bila mengganggu tokoh utama.
- Close-up berlatar buram: render `latar.grup` tanpa tokoh ke kanvas dengan `filter: blur()`, lalu render tokoh di atasnya dengan `scene.background = null` dan `latar.grup.visible = false`. Lampunya (`latar.cahaya`) tetap menyala.
- Pilih latar yang warnanya berbeda dari baju tokoh utama; bila mirip, ganti `varian`.
- Kepala tokoh menutupi tinggi 2,4 sampai 3,8 pada shot berdua, jadi tulisan penting di latar baru diletakkan di atas 4.

## Menambah item

Untuk latar, tambahkan entri di `assets/lemari/latar.js` memakai potongan yang sudah ada (`ruang`, `jendela`, `rak`, `pohon`, `rumah`, `kios`, `plang`). Untuk item lain, tambahkan entri di `assets/lemari/<laci>.js`; komentar di baris pertama tiap file menjelaskan ukuran dan titik nolnya. Contoh:

```js
'topi-bajak-laut': { nama: 'Topi bajak laut', tag: ['lucu'], warna: ['#23202b', '#f3c22f'],
  buat: (g, C, o) => { kotak(g, 1.14, .4, 1.07, C[0], 0, 1.02, 0, { r: .15 }); } },
```

Bangun ulang mesin dengan `node scripts/bangun.cjs`, lalu render `katalog <laci>` dan **lihat gambarnya**. Yang paling sering salah: bagian tenggelam di dalam kepala (setengah lebar .5, setengah tebal .45) atau badan (.525 dan .3), dan rambut menembus topi. Setelah benar, perbarui `daftar.md` dengan `lemari.cjs daftar --keluar references` dan gambar katalognya.

Hindari logo merek, karakter berhak cipta, dan wajah orang nyata; buat versi generiknya.
