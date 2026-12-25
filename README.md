# Ramai Studio

Skill AI untuk membuat video pendek komedi 3D (9:16, 1080×1920) dari ide sampai siap unggah.

![Demo](preview/demo.gif)

## Contoh hasil

[![Contoh video](preview/contoh-video.gif)](https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/preview/contoh-video.mp4)

**[▶ Putar dengan suara](https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/preview/contoh-video.mp4)**

## Contoh storyboard

Dibuat sebelum suara dan video, supaya bisa direvisi dulu.

![Storyboard halaman 1](preview/storyboard-1.jpg)

<details><summary>Halaman 2</summary>

![Storyboard halaman 2](preview/storyboard-2.jpg)
</details>

## Unduh

**[ramai-studio.zip](https://github.com/KrisnaZxx/ramai-studio/raw/main/unduh/ramai-studio.zip)** (dipakai untuk Claude, ChatGPT, dan Gemini)

## Cara pasang

| Aplikasi | Langkah |
|---|---|
| **Claude** (web/desktop) | Customize → Skills → unggah `ramai-studio.zip` |
| **Claude Code** | `git clone https://github.com/KrisnaZxx/ramai-studio ~/.claude/skills/ramai-studio` |
| **ChatGPT** | Plugins → tab Skills → Add → Upload from your computer → `ramai-studio.zip` |
| **Codex** | `git clone https://github.com/KrisnaZxx/ramai-studio ~/.codex/skills/ramai-studio` |
| **Gemini** (web/Mac) | Skills → Create → Upload → `ramai-studio.zip` |
| **Gemini CLI** | `gemini skills install https://github.com/KrisnaZxx/ramai-studio` |

Skill di ChatGPT saat ini untuk paket Business, Enterprise, Healthcare, dan Edu. Nama menu bisa berubah.

## Render di cloud AI

Video dirender langsung di cloud AI yang kamu pakai. Tidak perlu memasang apa pun di komputer.

| AI | Status render |
|---|---|
| Claude Code (cloud) | ✅ sudah dites |
| Claude, ChatGPT, Codex, Gemini, Gemini CLI | Bawaannya sama, belum dites |

Syaratnya, AI tersebut bisa menjalankan kode. Kalau di sana tidak bisa, skill tetap mengerjakan ide, naskah, teks TTS, dan caption, lalu memberi file proyeknya.

## Cara pakai

Ketik: **"pakai ramai-studio, aku mau bikin video"**

1. Pilih ide dan durasi.
2. Lihat naskah dan storyboard, lalu setujui atau revisi.
3. Suara dibuat otomatis lewat [Speko AI](https://speko.ai) kalau kamu punya API key-nya. Tanpa key, salin teksnya ke Gemini TTS dan kirim hasilnya.
4. Video dibuat, lalu diperiksa dulu sebelum dikirim ke kamu.
5. Revisi, atau terima caption dan hashtag untuk TikTok dan YouTube Shorts.

Contoh yang bisa diketik:

| Mau apa | Ketik |
|---|---|
| Ide dengan tema tertentu | "kasih ide tema kampus, 40 detik" |
| Pakai ide sendiri | "ceritanya Nanda salah masuk kondangan" |
| Tambah warga | "masukin Bu Ratna di akhir" |
| Ubah storyboard | "panel 7, Nanda lebih kaget" |
| Ubah video | "musik kecilin, kalimat ke-9 ulang suaranya" |
| Ganti kanal | "watermark-nya @namakanalku" |

## Isi aset

| Jenis | Jumlah | | Jenis | Jumlah |
|---|---|---|---|---|
| Baju | 38 | | Barang (termasuk kucing oren) | 44 |
| Celana dan rok | 21 | | Motif kain | 25 |
| Sepatu | 16 | | Ekspresi | 12 |
| Rambut | 22 | | Stelan jadi | 22 |
| Topi | 21 | | Latar | 26 |
| Aksesoris | 31 | | Waktu | pagi, siang, sore, malam |
| Efek suara | 77 | | Musik latar | 8 |

**Warga tetap** (penampilan dan suara tetap)

![Warga](references/katalog/katalog-warga.jpg)

**Latar**

![Latar](references/katalog/katalog-latar.jpg)

**Stelan jadi**

![Stelan](references/katalog/katalog-stelan.jpg)

<details><summary>Baju</summary>

![Baju](references/katalog/katalog-baju.jpg)
</details>
<details><summary>Celana dan rok</summary>

![Celana](references/katalog/katalog-celana.jpg)
</details>
<details><summary>Sepatu</summary>

![Sepatu](references/katalog/katalog-sepatu.jpg)
</details>
<details><summary>Rambut</summary>

![Rambut](references/katalog/katalog-rambut.jpg)
</details>
<details><summary>Topi</summary>

![Topi](references/katalog/katalog-topi.jpg)
</details>
<details><summary>Aksesoris</summary>

![Aksesoris](references/katalog/katalog-aksesoris.jpg)
</details>
<details><summary>Barang</summary>

![Barang](references/katalog/katalog-barang.jpg)
</details>
<details><summary>Motif kain</summary>

![Motif](references/katalog/katalog-pola.jpg)
</details>
<details><summary>Ekspresi</summary>

![Ekspresi](references/katalog/katalog-ekspresi.jpg)
</details>

**Suara**

Rekaman dan alat musik asli, bukan bunyi buatan kode. File: [efek](assets/suara/efek), [musik](assets/suara/musik), [suasana](assets/suara/suasana).

- Efek komedi, drama, uang, HP, pintu, dapur, langkah kaki, kentongan, kendang, gong
- Musik: santai, kocak, licik, kejar, dangdut, tegang, haru, sedih
- Suasana tempat otomatis: burung, jangkrik, keramaian, angin
- Sampel suara 10 warga: [dengarkan di bawah](#sampel-suara-warga)
- Bisa pakai efek dan musik sendiri: kirim filenya ke AI

Daftar lengkap item: [references/daftar.md](references/daftar.md)

## API key Speko (opsional)

- Buat key di [platform.speko.dev](https://platform.speko.dev/agents/keys).
- Claude Code cloud: AI akan memunculkan formulir aman untuk `api.speko.dev`.
- Tempat lain: isi variabel lingkungan `SPEKO_API_KEY`.
- Jangan menaruh key di file, repo, atau chat publik.

Biaya sekitar 2-3 sen dolar per episode dengan Gemini 3.8 Flash TTS (diuji Desember 2026).

## Ganti kanal dan tokoh

- Nama kanal dan selera gaya: [references/profil.md](references/profil.md)
- Warga tetap dan suaranya: [references/warga.md](references/warga.md)
- Format naskah: [references/arahan.md](references/arahan.md)
- Menambah baju, barang, atau latar: [references/lemari.md](references/lemari.md)

## Sampel suara warga

Klik gambarnya untuk mendengar. Atau **[▶ putar semuanya sekaligus](https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/preview/perkenalan-warga.mp4)** (1,5 menit).

<table>
<tr>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/bagas.mp3"><img src="preview/warga/bagas.jpg" alt="Dengarkan Bagas" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/nanda.mp3"><img src="preview/warga/nanda.jpg" alt="Dengarkan Nanda" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/bu-yati.mp3"><img src="preview/warga/bu-yati.jpg" alt="Dengarkan Bu Yati" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/bu-ratna.mp3"><img src="preview/warga/bu-ratna.jpg" alt="Dengarkan Bu Ratna" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/pak-darmo.mp3"><img src="preview/warga/pak-darmo.jpg" alt="Dengarkan Pak Darmo" width="160"></a></td>
</tr>
<tr>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/maya.mp3"><img src="preview/warga/maya.jpg" alt="Dengarkan Maya" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/reza.mp3"><img src="preview/warga/reza.jpg" alt="Dengarkan Reza" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/ical.mp3"><img src="preview/warga/ical.jpg" alt="Dengarkan Ical" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/mbah-karto.mp3"><img src="preview/warga/mbah-karto.jpg" alt="Dengarkan Mbah Karto" width="160"></a></td>
<td align="center" width="20%"><a href="https://cdn.jsdelivr.net/gh/KrisnaZxx/ramai-studio@main/assets/suara/warga/bang-jupri.mp3"><img src="preview/warga/bang-jupri.jpg" alt="Dengarkan Bang Jupri" width="160"></a></td>
</tr>
</table>

## Lisensi

[MIT](LICENSE). Bebas dipakai, diubah, dan dijual, asal menyertakan teks lisensinya. Komponen pihak ketiga: [NOTICE.md](NOTICE.md).
