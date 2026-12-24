# Format episode.json

Contoh lengkap yang sudah terbukti: `assets/proyek/episode.json`. Mulai dari situ.

```json
{ "judul": "...", "kanal": "@ramaisebelum", "durasi": 30, "musik": "santai",
  "tokoh": { "krisna": { ...item lemari..., "ekspresi": "netral", "suara": { "voice": "Charon", "gaya": "..." } } },
  "adegan": [ ... ] }
```

`tokoh` memakai item dari `daftar.md` (baju, celana, sepatu, rambut, topi, aksesoris, kulit, cewek, tinggi). Urutan tokoh = urutan berdiri dari kiri. Opsional: `caption: { ukuran, y, nyala }`, `watermark: { opacity, y }`.

## Satu adegan

Tiap adegan adalah satu kalimat dialog (`tokoh` + `teks`) atau satu momen tanpa bicara (`aksi`: detik). Keadaan **terbawa ke adegan berikutnya** sampai diubah, jadi tulis hanya yang berubah.

| Isian | Arti |
|---|---|
| `teks`, `tokoh` | kalimat dan pengucapnya. `tts`: ejaan khusus untuk TTS bila beda dari caption (jumlah dan bunyi katanya tetap sama) |
| `aksi` | lama momen tanpa dialog, detik |
| `jeda` | diam sesudah kalimat (bawaan 0.12). Beri 0.3-0.6 sebelum punchline |
| `latar` | pindah tempat: `"gang"` atau `{ "id": "gang", "waktu": "malam", "varian": 1, "teks": "..." }`. **Wajib di adegan pertama.** Posisi dan pose direset |
| `hadir` | saat pindah latar: siapa saja yang ada, urut dari kiri |
| `muncul`, `hilang` | nama atau daftar nama yang masuk/keluar layar. Bila `posisi` tidak ditulis, semua yang tampak dijajarkan ulang |
| `ekspresi` | `"kaget"` untuk pengucap, atau `{ "nanda": "malas" }`. netral, senang, tertawa, kaget, bingung, marah, sedih, malas, licik, malu, panik, pingsan |
| `lirik` | `{ "nanda": [x, y] }`, -1 sampai 1 (y positif = ke bawah). `null` = otomatis melihat lawan bicara |
| `pose` | `{ "krisna": { "ka": "angkat" } }`: diam, pegang, tunjuk, angkat, lambai, telepon, pinggang, jinjing, atau `[x, z]`. `null` = otomatis |
| `barang` | `{ "nanda": { "ka": { "id": "hp" } } }`; `ki`/`ka` = kiri/kanan di layar; `null` melepas |
| `ganti` | `{ "krisna": { "topi": "helm-ojol", "baju": "jaket-ojol" } }` ganti kostum |
| `posisi` | `{ "krisna": [x, z, putar] }`. x -2..2, z 0; `putar` opsional (0 = menghadap kamera) |
| `gerak` | `{ "krisna": { "ke": [x, z] atau [[x,z],[x,z]], "cara": "jalan" atau "lari", "lama": 0.8, "lalu": "hilang" } }` |
| `pintu` | 1 buka, 0 tutup (kamar-kos, ruang-tamu, rumah-sakit). Pintu kamar-kos di sekitar `[-2.95, -3.2]`, ruang-tamu `[2.95, -3.2]` |
| `shot` | lihat di bawah; kosongkan agar dipilih otomatis |
| `insert` | close-up barang: `{ "id": "hp", "pemegang": "nanda", "layar": {...} }` |
| `guncang` | `true` untuk kaget atau benturan |
| `efek` | `["wus", ["ding", 0.15]]` (nama, detik sesudah adegan mulai) |
| `musik` | santai, kocak, tegang, sedih, atau `false`; berlaku terus |
| `hening` | `true`: musik berhenti di adegan ini saja, untuk jeda canggung |
| `keras`, `tempo`, `jedaDalam` | volume kalimat (1), kecepatan suara (1), jeda dalam kalimat yang dibiarkan (0.3 detik) |

**Berubah di tengah kalimat:** `"tengah": { "kata": 4, "ekspresi": "tertawa", "shot": "dua", "efek": ["pop"] }` berlaku mulai kata ke-4. Untuk `aksi`, pakai `"detik"` sebagai ganti `"kata"`.

**Layar HP** (`layar`): `{ "judul", "warna", "angka", "tombol", "baris": [..] }`, atau `"daftar": [["Krisna", "Rp100.000"], ...]` (maks 3), atau `"chat": [["ki", "di mana?"], ["ka", "otw bang"]]` (maks 4, ka = pemilik HP, tiap pesan maks 14 huruf).

## Shot

`lebar` (semua tokoh, longgar), `dua` (semua tokoh, lebih dekat), `sedang:nama`, `dekat:nama`, `sangat-dekat:nama`, `insert`. Tanpa nama berarti pengucapnya. Bila kosong: pindah latar dibuka `lebar` lalu ke pengucap, kalimat biasa `sedang`, dan sesekali `dua`.

Sebagian besar biarkan otomatis. Tulis sendiri hanya untuk: reaksi pendengar (`"shot": "dekat:nanda"` saat Krisna bicara), punchline (`sangat-dekat`), serah terima barang (`dua`), momen bergerak (`lebar`). Kamera khusus: `"kamera": { "pos": [0.15, 2.6, 13], "arah": [-1, 2.2, -1.4], "dorong": 0.8, "miring": -0.03 }`.

## Efek suara

wus (pindah cepat), pop (barang muncul), ding, koin, notif, dum (sadar), kaget (plot twist), gagal (terompet sedih), tik (detik canggung), jangkrik (hening garing), brak (pintu), derap (lari), kunyah. Pakai 4-8 per 30 detik; terlalu sering jadi tidak lucu.

## Resep

- **Plot twist:** `"aksi": 0.8, "latar": "dramatis", "ekspresi": {"krisna":"kaget"}, "efek": ["kaget"], "guncang": true`, lalu kembali ke latar semula di adegan berikutnya (tulis `latar` lagi).
- **Orang ketiga di belakang:** `"muncul": "ibu", "posisi": {"ibu": [0, -1.6, 0], "krisna": [-1.35, 0], "nanda": [1.35, 0]}, "shot": "dua"` (dua tokoh depan digeser agar wajahnya terlihat), tokoh depan belum sadar, lalu `sangat-dekat` ke ekspresi panik.
- **Kabur:** `posisi`, `gerak` dengan `lalu: "hilang"`, `pintu: 1`, lalu `aksi` dengan `pintu: 0` dan efek `brak`. Lihat dua adegan terakhir di contoh.
- **Flashback atau beda waktu:** `latar` sama dengan `waktu` berbeda.
- Hal yang tidak bisa ditulis di sini (partikel, teks khusus) masuk ke `tambahan.js`.
