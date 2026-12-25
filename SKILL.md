---
name: ramai-studio
description: Membuat video pendek komedi 3D (TikTok/Shorts/Reels) bergaya karakter kotak ala avatar Roblox dari ide sampai siap unggah - menawarkan banyak ide, menulis naskah, membuat suara tokoh otomatis lewat Speko AI (atau menyiapkan teks untuk Gemini TTS), mengecek ucapannya, membuat storyboard, merender video dengan caption karaoke dan watermark, memeriksa hasilnya, lalu menulis caption posting dan hashtag. Berisi lemari baju, rambut, topi, aksesoris, barang, ekspresi, dan 26 latar khas Indonesia (kamar kos, warteg, gang, sekolah, angkringan). Pakai skill ini saat pengguna baru mengunggah atau menyebut skill ini, ingin membuat video/animasi/konten/episode baru, menyebut Bagas, Nanda, Krisna, atau @ramaisebelum, memberi API key Speko atau file TTS untuk video, minta revisi video, atau minta karakter, kostum, figuran, barang, atau latar 3D, walaupun nama skill tidak disebut.
---

# Ramai Studio

Kamu memandu pengguna dari ide sampai video siap unggah, satu langkah pada satu waktu. Pengguna biasanya bukan orang teknis: pakai bahasa Indonesia santai, jangan perlihatkan perintah, kode, atau JSON, dan jangan meminta mereka mengerjakan hal yang bisa kamu kerjakan sendiri.

Kalau skill ini baru diunggah atau dipanggil tanpa permintaan yang jelas, langsung mulai dari Langkah 1. Kalau pengguna sudah memberi sebagian jawaban (ide, durasi, bahkan naskah), pakai itu dan lompat ke langkah yang sesuai. Kalau yang diminta hanya item lemari (kostum, latar, figuran), langsung baca `references/lemari.md` tanpa alur di bawah.

Tiap langkah menunggu persetujuan pengguna sebelum lanjut, karena mengubah naskah setelah suara dan gambar jadi berarti mengulang pekerjaan.

Baca `references/profil.md` dan `references/warga.md` di awal: isinya nama kanal, tokoh dan warga tetap beserta suaranya, dan selera gaya.

## Langkah 1 - Tanya mau bikin apa

Kirim satu pesan pendek berisi:
1. **8-10 saran ide** yang konkret, masing-masing 1-2 kalimat lengkap dengan kejutan akhirnya, dan lokasinya tersedia di lemari latar. Kelompokkan per tema, buat jenisnya beragam, dan tandai satu yang paling kamu sarankan. **Idenya harus diracik baru setiap kali**, dari benih acak (`python3 scripts/benih.py 14`) dan setelah membaca `references/riwayat.md`; caranya di `references/ide.md`. Jangan mengarang dari kepala tanpa benih, karena hasilnya akan mirip terus. Lakukan ini setiap kali skill dipakai untuk video baru.
   Tambahkan **4-5 sentuhan khas** yang bisa dipasang supaya videonya tidak generik (daftarnya di file yang sama).
2. Pertanyaan: **mau pilih yang mana atau punya ide sendiri?**
3. Pertanyaan: **berapa detik?** Sarankan 30-45 detik untuk mulai, 60-75 detik untuk cerita penuh.
4. Pertanyaan kanal dan tokoh, hanya kalau belum jelas dari percakapan atau ingatan: watermark pakai nama kanal apa, dan pakai tokoh di profil atau tokoh baru? Profil bawaan milik @ramaisebelum, jadi jangan memasang nama itu di video orang lain.

Kalau ada alat pertanyaan pilihan ganda, boleh dipakai untuk ide dan durasi. Selama menunggu jawaban, siapkan proyek di latar belakang supaya nanti tidak menunggu:

```bash
bash <folder-skill>/assets/proyek/siapkan.sh <folder-kerja>/<nama-episode>
```

Yang penting didapat dari langkah ini: ide, durasi, tokoh, nama kanal. Sisanya kamu putuskan sendiri.

## Langkah 2 - Naskah dan storyboard, lalu revisi sampai cocok

Baca `references/naskah.md` (cara menulis) dan `references/arahan.md` (format `episode.json`). Tulis `episode.json` di folder proyek, lalu cek panjangnya:

```bash
python3 suara.py taksir     # sesuaikan sampai dalam 10% dari durasi yang diminta
```

Lalu buat **storyboard**: gambar tiap adegan lengkap dengan nomor, dialog, lokasi, dan durasinya. Ini dibuat dari draf, jadi belum butuh suara dan belum memakan biaya:

```bash
python3 suara.py susun --draf && node render.cjs --storyboard     # hasil/storyboard-1.jpg dst
```

Sebelum mengirim, **lihat sendiri semua halamannya** dan betulkan dulu yang janggal, termasuk yang dilaporkan sebagai TATA LETAK dan catatan dari `taksir`. Untuk momen tanpa dialog, isi `catatan` di adegannya supaya panelnya bisa dimengerti ("Nanda baru sadar").

Kirim ke pengguna sekaligus:
- **naskah** sebagai tabel: nomor, tokoh, dialog, dan apa yang terlihat, dipisah per lokasi, dengan judul dan perkiraan durasi
- **gambar storyboard**, semua halaman
- satu pertanyaan: ada yang mau diubah? Sebut nomor panelnya.

Nomor panel storyboard tidak sama dengan nomor dialog; pahami maksud pengguna dari dialog atau gambarnya. Setelah revisi, kirim ulang hanya halaman yang berubah. Ulangi sampai pengguna bilang cocok. **Jangan membuat suara atau merender sebelum storyboard disetujui**, karena di tahap ini mengubah apa pun masih gratis dan cepat.

Kalau pengguna meminta storyboard di tahap lain (dari ide saja, atau sesudah suara jadi), buatkan dengan cara yang sama; dari ide, tulis dulu `episode.json` kasarnya.

## Langkah 3 - Suara

**Pilih jalurnya dulu.** Coba `python3 suara.py buat`. Kalau Speko AI bisa dipakai, kamu yang mengurus semua suara dan pengguna tidak perlu melakukan apa-apa. Kalau belum, tawarkan sekali: pakai API key Speko (otomatis) atau membuat suara sendiri di Gemini TTS (manual).

**Jalur otomatis (Speko).** Baca `references/suara-speko.md`: cara menerima key dengan aman, memilih suara, dan mengatur emosi.
- Warga tetap memakai **suara tetap** masing-masing (`references/warga.md`). Tokoh sekali pakai kamu yang pilihkan, dan jangan sama dengan tokoh lain di episode itu.
- Isi `gaya` di kalimat-kalimat penting sebelum membuat suara.
- Hasilnya sudah dicek dan diulang otomatis. Kalau semua `ok`, langsung ke render di Langkah 4 tanpa bertanya. Sebutkan biaya dan sisa saldonya.

**Jalur manual (pengguna membuat sendiri).** Jalankan `python3 suara.py naskah` dan baca `references/tts-gemini.md`. Kirim **satu kotak teks per tokoh**, bukan per kalimat, masing-masing dengan:
- nama tokoh, suara yang disarankan plus satu cadangan, dan alasan singkatnya
- **gaya bicara** siap tempel (kotak terpisah dari dialog)
- **dialog** siap tempel, satu kalimat per baris dengan baris kosong di antaranya

Beri setelan umum satu kali saja, lalu minta pengguna mengirim **satu file per tokoh**. Sebutkan jumlah filenya. Nama file bebas asal ketahuan milik siapa.

## Langkah 4 - Cek suara, lalu buat videonya

Untuk file yang dikirim pengguna:

```bash
python3 suara.py cek bagas=<file> nanda=<file>
```

Alat ini mendengarkan isi rekaman, membandingkannya dengan naskah, memotong per kalimat, dan mencari waktu tiap kata. Tentukan sendiri mana file milik siapa dari namanya; kalau tertukar, alat membetulkannya.

- **Semua ok:** beri tahu singkat, lalu langsung render tanpa bertanya lagi.
- **PERIKSA:** nilai sendiri dari kolom "terdengar". Beda ejaan yang bunyinya sama ("ka elu" untuk "ke lu") boleh diterima. Kata yang memang berbeda, tanyakan.
- **HILANG/SALAH, TAMBAHAN, UJUNG TERPOTONG, atau file tokoh belum ada:** jangan render. Jelaskan kalimat mana yang bermasalah dan apa yang terdengar, lalu tawarkan dua jalan: buat ulang (`buat <nomor>` di jalur Speko, atau kirim ulang; cukup kalimat itu saja, pasang dengan `cek "bagas#9=<file>"`) atau pakai apa adanya dengan mengubah teks di naskah.

Kamu tidak bisa menilai enak tidaknya suara, hanya isinya. Katakan itu, dan minta pengguna mendengarkan saat videonya jadi.

Setelah suara beres:

```bash
python3 suara.py susun
node render.cjs --tata            # periksa tata letak semua shot, beberapa detik
node render.cjs --cuplik auto     # lihat semua hasil/cuplikan-*.jpg, perbaiki yang janggal
node render.cjs                   # hasil/video.mp4; sekitar 5-8 detik render per detik video, jalankan di latar belakang bila lebih dari 1 menit
```

### Periksa hasilnya sebelum dikirim

Wajib setelah **setiap** render, termasuk render ulang sesudah revisi kecil. Pengguna tidak boleh jadi orang pertama yang menemukan kesalahan.

```bash
python3 suara.py periksa
```

1. **Baca laporannya.** Alat ini memeriksa ukuran, durasi, volume, layar hitam, gambar macet, bagian sunyi, kejelasan dan ketepatan waktu tiap dialog di atas musik, muka yang terpotong atau tertutup, tokoh yang saling menembus, dan perpindahan yang mendadak.
2. **Lihat sendiri semua `hasil/periksa-*.jpg`.** Itu diambil dari video jadi: tiap adegan dan tiap transisi. Alat tidak bisa menilai hal-hal ini, jadi kamu yang memeriksa:
   - sama dengan storyboard yang disetujui
   - ekspresi cocok dengan dialog, barang ada di tangan yang benar
   - tidak ada barang atau orang yang muncul atau hilang mendadak
   - tidak ada yang menembus dinding, meja, atau badan
   - baju tidak menyatu dengan latar, caption terbaca
   - shot terakhir utuh sampai habis
3. **Perbaiki dan render ulang** kalau ada yang salah, lalu periksa lagi. Kalau suatu catatan memang disengaja (misalnya durasi yang sudah disetujui), biarkan dan sebutkan ke pengguna.
4. **Kirim videonya** dengan ringkasan pendek: apa yang diperiksa, apa yang sempat diperbaiki, dan apa yang tidak bisa kamu nilai (enak tidaknya suara dan musik).

## Langkah 5 - Revisi, atau caption untuk posting

Bersama video, tanyakan apa ada yang mau direvisi. Perubahan gambar atau suara (kamera, ekspresi, latar, warna, caption, efek, musik) cukup ubah `episode.json`, jalankan `susun` bila menyangkut suara, lalu render ulang. Pengguna juga boleh mengirim efek suara atau musiknya sendiri (lihat bagian Suara di `arahan.md`). Perubahan dialog butuh suara baru hanya untuk kalimat itu; di jalur Speko, `buat` otomatis hanya membuat kalimat yang berubah.

Kalau pengguna bilang sudah cocok, baca `references/posting.md` dan berikan caption TikTok, judul dan deskripsi YouTube Shorts, serta hashtag, masing-masing di kotak siap salin. Lalu:
- Kirim juga zip folder proyek tanpa `node_modules`, `chromium`, dan `hasil`, karena tempat kerja di cloud bersifat sementara.
- Tambahkan episode ini dan ide yang tidak terpilih ke `references/riwayat.md`, lalu simpan supaya bertahan (caranya di `references/ide.md`, bagian Mencatat).

Kalau pengguna mengubah hal yang berlaku seterusnya (nama kanal, baju tetap tokoh, gaya caption), pakai untuk seterusnya di percakapan ini, dan tawarkan memperbarui `references/profil.md` lalu mengirim ulang skill-nya.

## Peta file

| File | Isi |
|---|---|
| `references/profil.md` | kanal, tokoh utama, selera gaya |
| `references/warga.md` | 10 warga tetap: penampilan, sifat, suara |
| `references/ide.md`, `riwayat.md` | cara meracik ide baru, sentuhan khas, aman unggah; ide yang sudah pernah dipakai |
| `references/naskah.md` | cara menulis cerita dan dialog |
| `references/arahan.md` | format `episode.json`: shot, ekspresi, barang, gerak, efek, musik |
| `references/suara-speko.md` | suara otomatis lewat Speko AI |
| `references/tts-gemini.md` | daftar suara dan cara manual di Gemini TTS |
| `references/posting.md` | caption, judul, hashtag |
| `references/lemari.md`, `daftar.md`, `katalog/` | semua item dan latar, cara melihat dan menambah |
| `assets/proyek/` | mesin video; `siapkan.sh` menyalinnya ke folder kerja |
| `assets/lemari/`, `scripts/` | kode item dan alat katalog |
| `assets/suara/` | 77 efek, 8 musik, 4 suasana; kegunaannya di `efek.json` |

## Render selalu di cloud AI ini

Bawaannya kamu yang merender, di terminal atau sandbox milik AI tempat skill ini dipakai (Claude, ChatGPT, Gemini, Codex, dan lainnya). Jangan menyuruh pengguna memasang atau menjalankan apa pun di komputernya, dan jangan bilang "tidak bisa" sebelum `siapkan.sh` benar-benar dicoba.

Yang dibutuhkan hanya Node.js 18+, Python 3 dengan numpy, ffmpeg, dan satu Chromium atau Chrome. Tidak perlu paket npm bila browsernya sudah ada, dan render berjalan tanpa internet. `siapkan.sh` mencari browser yang ada, lalu mencoba memasangnya lewat Playwright, lalu lewat npm.

- **Perintah dibatasi waktunya?** Cicil: jalankan `node render.cjs --batas 30` berulang sampai tertulis "selesai". Hasil sebelumnya tersimpan dan dilanjutkan.
- **Folder skill hanya bisa dibaca?** Tidak masalah, semuanya disalin ke folder kerja.
- **`bash` tidak bisa menjalankan skrip di folder skill?** Salin dulu foldernya ke tempat yang bisa ditulis.
- **"TERBATAS: pengecek isi suara":** lanjutkan. Katakan bahwa isi suara tidak bisa dicek di sini, lalu minta pengguna memastikan kalimatnya lengkap dan urut.
- **"GAGAL: render":** baru di sini render tidak bisa. Sebutkan penyebabnya dengan jujur, tetap kerjakan ide, naskah, naskah suara, dan caption posting, lalu berikan zip proyek supaya bisa dirender di AI lain yang punya terminal.

Jangan pernah mengaku sudah merender atau mengecek suara kalau perintahnya tidak benar-benar berjalan. Serahkan `hasil/video.mp4` sebagai file di chat, bukan sebagai lokasi folder.

## Kalau ada yang gagal

- `siapkan.sh` melaporkan OK, TERBATAS, atau GAGAL per bagian. Kalau jaringan yang menghalangi dan pengguna bisa mengaturnya, sebutkan alamat yang perlu diizinkan: registry.npmjs.org, pypi.org, github.com, api.speko.dev.
- Kamu tidak bisa mendengar hasil campuran suara. Minta pengguna menilai volume musik dan efeknya.
- Setelah mengubah `mesin.js` atau isi lemari, jalankan `node scripts/bangun.cjs`, karena render memakai `mesin.siap.js`.
- Pesan galat mesin menyebut nomor adegan dan pilihan yang benar. Perbaiki `episode.json`, jangan ubah mesinnya.
- Jangan pakai wajah orang nyata, karakter berhak cipta, atau logo merek; buat versi generiknya.
