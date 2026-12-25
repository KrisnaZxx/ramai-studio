# Suara otomatis lewat Speko AI

Speko adalah satu gerbang ke banyak penyedia suara (Google Gemini TTS, MiniMax, OpenAI, Azure, ElevenLabs, dan lainnya) dengan satu API key. Kalau key tersedia, kamu yang membuat semua suara; pengguna tidak perlu membuka alat TTS sama sekali. Diuji Desember 2026.

## Memakai key dengan aman

Urutan yang dicoba:
1. `python3 suara.py buat` langsung. Di cloud yang menyisipkan key lewat jaringan (misalnya Claude Code), ini langsung jalan tanpa variabel apa pun.
2. Kalau kodenya 401, 403, atau 000: minta key lewat **formulir rahasia** milik aplikasinya bila ada (di Claude Code: alat permintaan kredensial untuk host `api.speko.dev`, jenis bearer), atau lewat variabel lingkungan `SPEKO_API_KEY`.
3. Kalau aplikasinya tidak punya keduanya dan pengguna menempel key di chat: pakai hanya sebagai variabel di perintah itu (`SPEKO_API_KEY=... python3 suara.py buat`). Jangan mengulang key di jawaban, jangan menulisnya ke berkas, zip, atau repo, dan sarankan pengguna mengganti key itu setelah selesai.

Tidak punya key, atau saldo habis: kembali ke cara manual di `tts-gemini.md`. Jangan meminta pengguna membayar; cukup beri tahu pilihannya.

## Perintah

```bash
python3 suara.py buat          # semua kalimat: buat, dengarkan, ulangi otomatis bila salah ucap atau melar, lalu potong dan cek
python3 suara.py buat 9 13     # ulangi kalimat adegan 9 dan 13 saja
python3 suara.py suara         # daftar suara yang cocok untuk bahasa Indonesia
```

Kalimat yang tidak berubah tidak dibuat ulang, jadi tidak ditagih lagi. Satu episode 25 kalimat memakan sekitar satu menit dan 2-3 sen dolar (Gemini 3.8 Flash TTS). Sebutkan pemakaian dan sisa saldonya setelah selesai.

## Mengatur suara tokoh

Di `episode.json`, bagian `tokoh.<nama>.suara`:

```json
{ "penyedia": "google", "model": "gemini-3.8-flash-tts", "voice": "Puck", "gaya": "Cowok dua puluhan, polos, baik, agak lemot. Ngobrol santai logat Jakarta." }
```

- **Warga tetap selalu memakai suaranya masing-masing** dari `warga.md`, otomatis bila ditulis dengan id-nya. Jangan menggantinya tanpa diminta, karena penonton mengenali tokoh dari suaranya.
- **Tokoh sekali pakai** kamu yang pilihkan, bebas. Suara Gemini yang ada di daftar resmi Speko: Charon dan Puck (cowok), Kore, Aoede, Zephyr (cewek). Nama suara Gemini lain di `tts-gemini.md` juga diterima. Pilih yang tidak dipakai tokoh lain di episode itu, dan pakai suara yang sama kalau tokohnya muncul lagi.
- `"sumber": "rekaman"` untuk tokoh yang suaranya dikirim sendiri oleh pengguna; `buat` melewatinya, pasang dengan `cek ibu=<file>`.
- **Emosi per kalimat** diambil otomatis dari `ekspresi`. Untuk kalimat penting, tulis `"gaya"` di adegannya: `"enteng sekali, seolah hal biasa"`, `"teriak kesal"`, `"terharu, suara bergetar"`. Ini yang membuat dialog terdengar hidup, jadi isi untuk setidaknya sepertiga kalimat.
- ElevenLabs di Speko butuh isi saldo dulu; penyedia lain bisa memakai saldo gratis.

## Membaca hasil

Sama seperti `cek`: `ok`, `PERIKSA`, `HILANG/SALAH`. Kalau masih ada yang bukan `ok` setelah diulang otomatis, coba `buat <nomor>` sekali lagi, ubah ejaan lewat `tts`, atau ganti kalimatnya. Baru bertanya ke pengguna kalau tetap gagal. Kamu tidak bisa mendengar, jadi sebutkan bahwa enak tidaknya suara perlu dinilai pengguna.
