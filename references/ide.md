# Meracik ide

Setiap video baru mendapat **8-10 ide yang diracik saat itu juga**. File ini sengaja tidak berisi contoh ide, karena contoh membuat hasilnya berputar di situ-situ saja. Kanal yang alurnya mirip terus juga terasa produksi massal dan bisa tidak dimonetisasi YouTube.

## Caranya

1. **Baca `riwayat.md`** dan ingatan percakapan: episode yang sudah jadi dan ide yang sudah pernah ditawarkan.
2. **Ambil benih acak**, jalankan dari folder skill: `python3 scripts/benih.py 14` (tambah `--tema kampus` kalau pengguna sudah menyebut tema). Jalankan lagi setiap kali butuh ide; jangan memakai hasil lama.
3. **Racik.** Dari tiap benih, ambil 2-4 unsur yang paling menarik dan buang sisanya. Benih adalah pemancing, bukan resep: kalau gabungannya terpaksa, lewati. Temukan satu situasi yang konkret, lalu tanyakan "apa yang paling tidak disangka tapi masuk akal di sini?"
4. **Saring.** Buang ide yang:
   - mirip riwayat dalam masalah, kejutan, **atau** susunan tempatnya
   - pertama kali terlintas tanpa benih; itu hampir pasti ide umum yang juga muncul di kanal lain
   - kejutannya bisa ditebak dari kalimat pertama
   - kejutannya tidak pernah ditanam di awal cerita
   - bisa terjadi pada tokoh mana pun; harus karena sifat Krisna atau Nanda
5. **Ragamkan.** Dalam satu daftar: paling banyak dua ide per tema, tidak ada jenis kejutan yang sama, setidaknya dua ide dengan bentuk cerita yang tidak biasa, dan setidaknya satu ide di mana Krisna bukan biang masalahnya.
6. **Pakai bahan asli.** Tanyakan satu hal: "ada kejadian lucu atau nyebelin yang kamu alami minggu ini?" Ide dari pengalaman pengguna selalu didahulukan, karena tidak dimiliki kanal lain.

## Tema

Hanya penunjuk arah, supaya pengguna bisa memilih suasana. Jangan menulis ide langsung dari daftar ini tanpa benih.

kos, rumah dan keluarga, makanan, sekolah dan kampus, kerja, HP dan media sosial, pertemanan, cinta, kampung dan tetangga, belanja, perjalanan, olahraga, liburan, hari besar, kejadian aneh

Perhatikan juga waktunya: tanggal tua, musim hujan, Ramadan, awal semester, atau hal yang baru disebut pengguna.

## Cara menawarkan

Judul pendek, 1-2 kalimat cerita, lokasi, dan **kejutannya**. Kelompokkan per tema, tandai satu yang kamu sarankan beserta alasannya, dan jangan menyebut soal benih acak. Kalau pengguna bilang idenya kurang, ambil benih baru; jangan memoles daftar yang sama.

## Mencatat

Setelah ide dipilih dan setelah episode jadi, tambahkan ke `riwayat.md`: judul, masalahnya, jenis kejutannya, dan tempatnya. Catat juga ide yang ditawarkan tapi tidak dipilih. Folder skill di cloud bersifat sementara, jadi simpan catatannya di tempat yang bertahan: repo skill kalau punya akses, ingatan AI kalau ada, atau kirim ulang zip skill ke pengguna di akhir episode.

## Sentuhan khas

Hal kecil yang membuat kanal dikenali dan terasa digarap orang. Tawarkan yang belum dipakai, jelaskan manfaatnya, dan pasang **maksimal 2 per episode** setelah pengguna setuju.

| Sentuhan | Cara membuat |
|---|---|
| Angka berlanjut antar-episode (misalnya "HARI KE-12 TANPA GALON") | adegan penutup `aksi` dengan `keterangan`; catat angkanya di `profil.md` |
| Kalimat andalan tokoh yang selalu muncul di situasi berbeda | dialog |
| Orang di latar punya cerita sendiri | tokoh tambahan dengan `posisi` z -1.6, `gerak`, dan `barang` |
| Kucing oren yang nyempil (sudah jadi ciri @ramaisebelum, selalu dipasang) | `hiasan`, lihat bagian Kucing oren di `arahan.md` |
| Barang tersembunyi lain yang ditebak penonton | `hiasan` di tempat berbeda tiap episode |
| Freeze frame dengan coretan tangan (@ramaisebelum tidak memakainya) | `beku`, lihat `arahan.md` |
| Adegan kucing 1-2 detik setelah cerita selesai, seolah dia pemenangnya | adegan `aksi` penutup dengan `hiasan` |
| Tulisan iseng di latar yang berganti tiap episode (spanduk, menu, poster) | `teks` pada `latar` |
| Warga tetap yang muncul lagi di episode lain (ibu warteg, ibu kos, bapak ronda) | catat tokohnya di `profil.md` |
| Kostum yang berubah mengikuti nasib tokoh | `ganti` |
| Akhir yang menyambung ke awal, atau ke episode berikutnya | naskah |
| Ide dari komentar penonton, nama pengomentar disebut | dialog atau `papan` |
| Satu kalimat atau celetukan dari suara asli pengguna | `"sumber": "rekaman"` |
| Bunyi khas kanal rekaman sendiri | `efek-saya/` |

## Supaya aman diunggah

Pakai AI tidak dilarang; yang bermasalah adalah konten massal yang mirip-mirip. Sarankan ini secukupnya, jangan ceramah:
- Ganti jenis masalah tiap episode dan utamakan ide dari pengguna.
- Jangan menyarankan cara menyembunyikan penggunaan AI. Untuk TikTok, sarankan menyalakan label AI karena suaranya sintetis.
- Di YouTube, pilih "bukan untuk anak-anak" bila memang menyasar remaja dan dewasa.
- Jangan memakai merek dan nama gim di judul atau hashtag.
