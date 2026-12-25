# Format episode.json

Contoh lengkap yang sudah terbukti: `assets/proyek/episode.json`. Mulai dari situ.

```json
{ "judul": "...", "kanal": "@ramaisebelum", "durasi": 30, "musik": "santai",
  "tokoh": { "krisna": { ...item lemari..., "ekspresi": "netral", "suara": { "voice": "Charon", "gaya": "..." } } },
  "adegan": [ ... ] }
```

`tokoh` paling mudah ditulis sebagai daftar warga tetap: `["krisna", "nanda", "bu-ratna"]` (lihat `warga.md`). Untuk tokoh baru, pakai item dari `daftar.md` (baju, celana, sepatu, rambut, topi, aksesoris, kulit, cewek, tinggi). Urutan tokoh = urutan berdiri dari kiri. Opsional: `caption: { ukuran, y, nyala }`, `watermark: { opacity, y }`.

## Satu adegan

Tiap adegan adalah satu kalimat dialog (`tokoh` + `teks`) atau satu momen tanpa bicara (`aksi`: detik). Keadaan **terbawa ke adegan berikutnya** sampai diubah, jadi tulis hanya yang berubah.

| Isian | Arti |
|---|---|
| `teks`, `tokoh` | kalimat dan pengucapnya. `tts`: ejaan khusus untuk TTS bila beda dari caption (jumlah dan bunyi katanya tetap sama) |
| `aksi` | lama momen tanpa dialog, detik |
| `catatan` | keterangan singkat untuk panel storyboard, tidak muncul di video |
| `jeda` | diam sesudah kalimat (bawaan 0.12). Beri 0.3-0.6 sebelum punchline |
| `latar` | pindah tempat: `"gang"` atau `{ "id": "gang", "waktu": "malam", "varian": 1, "teks": "..." }`. **Wajib di adegan pertama.** Posisi dan pose direset |
| `transisi`, `pergi`, `datang`, `keterangan` | cara pindah tempat atau waktu, lihat bagian Perpindahan |
| `hadir` | saat pindah latar: siapa saja yang ada, urut dari kiri |
| `muncul`, `hilang` | nama atau daftar nama yang masuk/keluar layar. Bila `posisi` tidak ditulis, semua yang tampak dijajarkan ulang |
| `ekspresi` | `"kaget"` untuk pengucap, atau `{ "nanda": "malas" }`. netral, senang, tertawa, kaget, bingung, marah, sedih, malas, licik, malu, panik, pingsan |
| `lirik` | `{ "nanda": [x, y] }`, -1 sampai 1 (y positif = ke bawah). `null` = otomatis melihat lawan bicara |
| `pose` | `{ "krisna": { "ka": "angkat" } }`: diam, pegang, tunjuk, angkat, lambai, telepon, pinggang, jinjing, atau `[x, z]`. `null` = otomatis |
| `barang` | `{ "nanda": { "ka": { "id": "hp" } } }`; `ki`/`ka` = kiri/kanan di layar; `null` melepas |
| `ganti` | `{ "krisna": { "topi": "helm-ojol", "baju": "jaket-ojol" } }` ganti kostum |
| `hiasan` | barang yang ditaruh di lokasi: `[{ "id": "kucing-oren", "pose": "tidur", "di": [x, y, z], "putar": 0.3, "skala": 1 }]`. Berlaku sampai pindah latar atau diisi lagi; `[]` mengosongkan |
| `posisi` | `{ "krisna": [x, z, putar] }`. x -2..2, z 0; `putar` opsional (0 = menghadap kamera) |
| `gerak` | `{ "krisna": { "ke": [x, z] atau [[x,z],[x,z]], "cara": "jalan" atau "lari", "lama": 0.8, "lalu": "hilang" } }` |
| `pintu` | 1 buka, 0 tutup (kamar-kos, ruang-tamu, rumah-sakit). Pintu kamar-kos di sekitar `[-2.95, -3.2]`, ruang-tamu `[2.95, -3.2]` |
| `shot` | lihat di bawah; kosongkan agar dipilih otomatis |
| `insert` | close-up barang: `{ "id": "hp", "pemegang": "nanda", "layar": {...} }` |
| `beku` | freeze frame di akhir kalimat: `{ "teks": "belum tau apa-apa" }`. Lihat bagian Freeze frame |
| `guncang` | `true` untuk kaget atau benturan |
| `efek` | `["piring", ["kasir", 0.9]]` (nama, detik sesudah adegan mulai) |
| `musik` | nama musik atau `false`; berlaku terus sampai diganti |
| `hening` | `true`: musik berhenti di adegan ini saja, untuk jeda canggung |
| `gaya` | cara mengucapkan kalimat ini untuk suara Speko: `"enteng, seolah hal biasa"`. Kosong = mengikuti `ekspresi` |
| `keras`, `tempo`, `jedaDalam` | volume kalimat (1), kecepatan suara (1), jeda dalam kalimat yang dibiarkan (0.3 detik) |

**Berubah di tengah kalimat:** `"tengah": { "kata": 4, "ekspresi": "tertawa", "shot": "dua", "efek": ["pop"] }` berlaku mulai kata ke-4. Untuk `aksi`, pakai `"detik"` sebagai ganti `"kata"`.

**Layar HP** (`layar`): `{ "judul", "warna", "angka", "tombol", "baris": [..] }`, atau `"daftar": [["Krisna", "Rp100.000"], ...]` (maks 3), atau `"chat": [["ki", "di mana?"], ["ka", "otw bang"]]` (maks 4, ka = pemilik HP, tiap pesan maks 14 huruf).

## Shot

`lebar` (semua tokoh, longgar), `dua` (semua tokoh, lebih dekat), `sedang:nama`, `dekat:nama`, `sangat-dekat:nama`, `insert`. Tanpa nama berarti pengucapnya. Bila kosong: pindah latar dibuka `lebar` lalu ke pengucap, kalimat biasa `sedang`, dan sesekali `dua`.

Sebagian besar biarkan otomatis. Tulis sendiri hanya untuk: reaksi pendengar (`"shot": "dekat:nanda"` saat Krisna bicara), punchline (`sangat-dekat`), serah terima barang (`dua`), momen bergerak (`lebar`). Kamera khusus: `"kamera": { "pos": [0.15, 2.6, 13], "arah": [-1, 2.2, -1.4], "dorong": 0.8, "miring": -0.03 }`.

## Perpindahan tempat dan waktu

Penonton harus selalu tahu tokohnya pindah ke mana, kapan, dan bagaimana. Potongan keras hanya untuk ganti kamera di tempat dan waktu yang sama. Mesin sudah memberi transisi otomatis setiap `latar` berganti, dengan jeda sebentar sebelum dialog pertama; tugasmu memberi alasan perpindahannya.

**Pindah tempat bersama** (pola utama):

```json
{ "tokoh": "krisna", "teks": "Ayo ke warteg!", "pergi": "kanan" },
{ "tokoh": "krisna", "teks": "Bu! Ayamnya dua!", "latar": "warteg", "hadir": ["krisna", "nanda", "ibu"], "datang": ["krisna", "nanda"] }
```

- `pergi`: `"kanan"` atau `"kiri"`, semua tokoh berjalan keluar setelah kalimat selesai.
- `datang`: `true` atau daftar nama yang berjalan masuk sebelum bicara; yang sudah ada di tempat itu jangan dimasukkan. Masuk dari kiri; bila `pergi` ke kiri, tambahkan `"dari": "kanan"`.
- Dialog sebelum pindah sebaiknya menyebut tujuannya.

**Lompat waktu di tempat yang sama:** `"keterangan": "SETENGAH JAM KEMUDIAN"` di adegan pertama sesudah lompatan. Layar gelap sebentar dengan tulisan. Wajib setiap kali keadaan berubah tanpa ditunjukkan (makanan tiba-tiba ada, baju ganti, hari berganti). Bisa juga bersama `latar`.

**Jenis `transisi`** (kosongkan agar dipilih otomatis):

| Jenis | Bawaan untuk |
|---|---|
| `geser` | tokoh yang sama pindah tempat; arahnya mengikuti `pergi` |
| `larut` | pindah ke tokoh lain di tempat lain, misalnya telepon |
| `gelap` | lompat waktu, ganti babak |
| `iris` | lingkaran menutup lalu membuka, hanya bila cocok dengan leluconnya |
| `putus` | masuk dan keluar `dramatis`. Selain itu hanya untuk bolak-balik telepon yang cepat, setelah kedua tempat sudah diperkenalkan |

Pengaturan halus: `lamaTransisi`, `lamaPergi`, dan `masuk` (detik sebelum dialog pertama di tempat baru).

**Barang** jangan muncul begitu saja di shot yang sama. Munculkan di potongan kamera berikutnya, sesudah lompatan waktu, atau sebut di dialog dulu.

## Suara

Semua efek dan musik berasal dari rekaman dan alat musik asli di `assets/suara/`. Daftar lengkap dengan kegunaannya: `python3 suara.py efek`. Efek yang punya beberapa rekaman dipakai bergiliran supaya tidak terdengar diulang.

**Prinsip: sedikit dan nyata.** Yang membuat video terdengar generik adalah efek di setiap momen, bukan kurangnya efek. Mulai dari nol efek, lalu tambahkan hanya kalau adegannya terasa kosong tanpa bunyi itu.

- Paling banyak **2-4 efek per 30 detik**, belum termasuk bunyi otomatis.
- Utamakan bunyi benda yang terlihat di layar: `piring`, `gelas`, `kasir`, `buku`, `catat`, `bel-toko`, `notif`, `getar`, `dering`, `ketuk`, `koin`.
- Punchline paling kuat biasanya **hening**: hentikan musik (`musik: false` atau `hening`) dan biarkan jedanya bekerja.
- Efek hiasan (`wus`, `pop`, `ding`, `cling`, `srek`) dan efek komedi klise (`gagal`, `badumtss`, `kaget`, `boing`, `tada`) **jangan dipakai secara bawaan**. Paling banyak satu per episode, atau kalau pengguna memintanya.
- Jangan menaruh efek di atas dialog.

**Sudah otomatis, tidak perlu ditulis:** langkah kaki saat `gerak`, pintu saat `pintu` berubah, dan suasana tempat yang pelan (burung di gang, jangkrik malam hari, keramaian di warteg). Matikan suasana di satu adegan dengan `"suasana": false`, atau semua bunyi otomatis dengan `"efekOtomatis": false` di tingkat episode.

**Musik** (`musik`): `santai` (ukulele), `kocak` (tuba dan klarinet), `licik` (jinjit), `kejar` (galop cepat), `dangdut` (kendang dan suling), `tegang`, `haru`, `sedih`, atau `false`. Musik adalah latar yang pelan di belakang dialog; jangan dikeraskan kecuali diminta. Dua atau tiga pergantian per episode sudah cukup.

**Volume:** satu efek lewat isian ketiga, `["buku", 0, 0.6]`. Semua efek: `kerasEfek`, musik: `kerasMusik` (1 = bawaan, 0,5 = setengahnya). Waktu efek boleh negatif supaya pukulannya pas dengan gambar.

**Efek milik pengguna:** kalau pengguna mengirim file suara (misalnya efek khas kanalnya), simpan di `efek-saya/<nama>.mp3` atau `musik-saya/<nama>.mp3` di folder proyek, lalu panggil dengan nama itu. Kerasnya disamakan otomatis. Ingatkan sekali kalau file itu potongan lagu, film, atau meme milik orang lain, karena bisa kena klaim hak cipta.

Mengubah suara saja tidak perlu render gambar lagi: `susun` lalu `node render.cjs` selesai dalam hitungan detik.

## Kucing oren

Ciri kanal: satu kucing oren nyempil di setiap episode, dan penonton mencarinya. Pasang lewat `hiasan`, pose `duduk`, `tidur`, atau `berdiri`. Ekor, kepala, dan kedipannya bergerak sendiri.

- Tempatnya **berbeda tiap episode** dan boleh berpindah antar-adegan, seolah dia punya cerita sendiri. Jangan pernah dibahas dalam dialog.
- Terlihat tapi tidak mencolok: di sela dua tokoh, di atas barang, atau di pinggir layar. Jangan menutupi wajah atau caption, dan jangan tertutup penuh oleh tokoh di shot lebar.
- Titik yang aman pada shot berdua: `[±2.3, 0, -1.6]` di lantai, atau `[0, y, -2.5]` di atas barang. Tiga tokoh: sela di x ±0.95. Contoh tinggi: atas etalase warteg y 3.0, bangku warteg y 0.77 (z -1.35).
- Selalu cek di cuplikan.

## Freeze frame

`"beku": { "teks": "belum tau apa-apa" }` di adegan dialog: setelah kalimatnya selesai, gambar berhenti 1,7 detik, memucat, muka pengucap dilingkari spidol, dan muncul tulisan tangan. Opsional: `tokoh` (yang dilingkari, bila bukan pengucap) dan `lama`.

- **Bukan bawaan.** Pakai hanya kalau pengguna meminta, paling banyak satu kali per episode. Efek ini mudah membocorkan kejutan cerita.
- Taruh di tempat penonton boleh tahu lebih dulu daripada tokohnya: tepat sebelum rencananya gagal, atau saat dia terlalu percaya diri. Jangan di punchline utama.
- Teks 2-5 kata, huruf kecil, seperti komentar iseng dari teman: "belum tau apa-apa", "yang nyuruh dia sendiri", "terakhir kali dia senyum". Jangan menjelaskan ceritanya.
- Hanya untuk shot `sedang` atau `dekat` yang memperlihatkan muka tokohnya. Hindari di adegan yang punya `tengah`, `pergi`, atau `gerak`.

## Resep

- **Plot twist:** `"aksi": 0.8, "latar": "dramatis", "ekspresi": {"krisna":"kaget"}, "guncang": true, "hening": true`, lalu kembali ke latar semula di adegan berikutnya (tulis `latar` lagi).
- **Orang ketiga di belakang:** `"muncul": "ibu", "posisi": {"ibu": [0, -1.6, 0], "krisna": [-1.35, 0], "nanda": [1.35, 0]}, "shot": "dua"` (dua tokoh depan digeser agar wajahnya terlihat), tokoh depan belum sadar, lalu `sangat-dekat` ke ekspresi panik.
- **Kabur:** `posisi`, `gerak` dengan `lalu: "hilang"`, `pintu: 1`, lalu `aksi` dengan `pintu: 0` dan efek `brak`. Lihat dua adegan terakhir di contoh.
- **Flashback atau beda waktu:** `latar` sama dengan `waktu` berbeda.
- **Lari keluar dari ruangan tanpa pintu:** ke arah penonton, `"ke": [[x, 6], [x, 20]]`. Mesin menolak gerakan yang menembus dinding.
- Hal yang tidak bisa ditulis di sini (partikel, teks khusus) masuk ke `tambahan.js`.
