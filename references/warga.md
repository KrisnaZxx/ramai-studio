# Warga tetap

Sepuluh orang yang tinggal di dunia yang sama. Penampilan dan suaranya tersimpan di `assets/proyek/warga.json` dan **tidak berubah antar-episode**, karena penonton mengenali mereka dari situ. Gambarnya: `katalog/katalog-warga.jpg`.

| Id | Nama | Peran | Sifat | Kalimat khas | Suara |
|---|---|---|---|---|---|
| `bagas` | Bagas | Tokoh utama | Pede, banyak akal, selalu punya alasan | "Tenang, gua punya ide." | Charon |
| `nanda` | Nanda | Tokoh utama | Polos, baik, telat sadar | "Perasaan gua ga enak." | Puck |
| `bu-yati` | Bu Yati | Pemilik warteg | Ramah, ceplas-ceplos, hafal rahasia semua pelanggan | "Ibu sih cuma nyatet." | Sulafat |
| `bu-ratna` | Bu Ratna | Ibu kos | Galak, hemat listrik, muncul di saat yang salah | "Kos saya bukan hotel!" | Gacrux |
| `pak-darmo` | Pak Darmo | Ketua RT | Sok resmi, semua hal dirapatkan | "Ini harus dimusyawarahkan." | Orus |
| `maya` | Maya | Mahasiswi, tetangga kos | Paling waras, sarkastik, selalu benar | "Bagus. Bodoh, tapi bagus." | Despina |
| `reza` | Reza | Penghuni kamar sebelah | Gamer kurang tidur, tidak tahu hari apa | "Bentar, satu match lagi." | Enceladus |
| `ical` | Ical | Bocah SD | Terlalu jujur, saksi semua kejadian | "Kata Mama, bohong itu dosa." | Leda (nada +3) |
| `mbah-karto` | Mbah Karto | Sesepuh kampung | Nasihatnya bijak di awal, ngawur di akhir | "Zaman Mbah dulu..." | Algenib (nada -1) |
| `bang-jupri` | Bang Jupri | Tukang ojek | Optimis, selalu nyasar, selalu lima menit lagi | "Lima menit sampe!" | Sadachbia |

Semua suara: penyedia google, model gemini-3.8-flash-tts, lewat Speko.

## Menjaga suaranya tetap sama

Tiap warga punya sampel yang sudah disetujui pengguna di `assets/suara/warga/<id>.mp3`. Saat `suara.py buat`, setiap kalimat dibandingkan dengan sampel itu; yang melenceng dibuat ulang sampai lima kali dan diambil yang paling mirip. Laporannya berupa angka kemiripan.

- Rata-rata 0,45 ke atas itu normal, karena kalimat pendek dan emosi kuat selalu menurunkan angkanya (potongan satu detik dari sampelnya sendiri pun hanya 0,5-0,7). Kalimat di bawah 0,4 boleh diulang sekali dengan `buat <nomor>`; kalau tetap rendah karena teriakan atau tangisan, biarkan.
- Jangan mengganti `voice`, `model`, `gaya` dasar, atau sampelnya tanpa persetujuan pengguna. Emosi diatur lewat `gaya` di adegan, bukan di warganya.
- Kalau penyedia mengganti modelnya dan suaranya berubah, angkanya akan turun di semua kalimat. Beri tahu pengguna dan cari suara pengganti yang paling mirip.

## Memakai

Di `episode.json`, cukup tulis id-nya:

```json
"tokoh": ["bagas", "nanda", "bu-ratna"]
```

Kalau perlu ganti kostum untuk satu episode, atau menambah tokoh sekali pakai:

```json
"tokoh": { "bagas": "bagas", "nanda": { "dari": "nanda", "topi": "toga" }, "satpam": { "baju": "...", "suara": { "voice": "Iapetus", "gaya": "..." } } }
```

- Dua tokoh utama hadir di hampir semua episode. Tambah **satu atau dua warga** yang memang dibutuhkan cerita, bukan semuanya.
- Warga punya kehidupan sendiri: sifatnya yang menimbulkan masalah atau kejutan, bukan sekadar numpang lewat.
- Kalimat khas paling banyak sekali per episode, dan hanya kalau situasinya pas. Lebih lucu lagi kalau diucapkan di saat yang salah.
- **Tokoh sekali pakai** (satpam, dosen, penjual): penampilan dan suaranya bebas kamu pilih, asal suaranya bukan milik warga yang ada di episode itu. Kalau muncul sampai tiga episode, tawarkan jadi warga tetap.
- `nada` pada suara menggeser tinggi suara dalam setengah nada (anak kecil +3, kakek -1).

## Mengubah atau menambah warga

Ubah `warga.json`, lalu dari folder skill: `node scripts/lemari.cjs warga --keluar <folder>` untuk gambarnya, dan dari folder proyek: `python3 suara.py sampel <id>` untuk contoh suaranya. Kirim keduanya ke pengguna untuk disetujui sebelum dipakai, lalu simpan sampel yang disetujui ke `assets/suara/warga/<id>.mp3`. Perbarui juga tabel ini.
