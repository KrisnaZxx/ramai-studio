# Suara dengan Gemini TTS

Sumber: contoh resmi Google (`google-gemini/cookbook`, Get_started_TTS) dan halaman Gemini-TTS Google Cloud, dicek Desember 2026. Nama menu di AI Studio bisa berubah; kalau pengguna melihat tampilan lain, sesuaikan dengan yang mereka lihat.

## Setelan yang disarankan ke pengguna

| Setelan | Isi |
|---|---|
| Tempat | Google AI Studio, aistudio.google.com/generate-speech |
| Model | `gemini-3.8-flash-tts` (lebih ekspresif). `gemini-3.8-flash-lite-tts` bila kuota habis |
| Mode | **Satu pembicara (single speaker)**, dibuat sekali per tokoh |
| Suara | sesuai tabel di bawah; suara satu tokoh jangan diganti antar-episode |
| Gaya (style) | tempel kotak "Gaya" di kolom gaya, **bukan** di kolom teks |
| Teks | tempel kotak "Dialog" apa adanya, termasuk baris kosongnya |
| Temperature | biarkan bawaan. Google tidak memberi angka khusus; kalau hasilnya aneh, cukup generate ulang |
| Format | wav atau mp3, sama saja |

Kenapa satu pembicara: mode multi-speaker hanya untuk tepat dua orang dan hasilnya satu file tercampur. Kalau pengguna terlanjur mengirim satu file campuran yang urut sesuai naskah, tetap bisa dipakai: `suara.py cek semua=<file>`.

**Penting:** model 3.8 membaca kolom teks kata per kata. Petunjuk seperti "ucapkan dengan sedih:" di kolom teks akan ikut terucap. Kalau alat yang dipakai pengguna hanya punya satu kolom, kirim dialognya saja dan pilih suara yang karakternya sudah cocok.

Tag yang didukung di dalam teks, pakai seperlunya lewat isian `tts`: `<laugh>`, `<chuckle>`, `<sigh>`, `<gasp>`, `<short pause>`, `<long pause>`. Kalau tag ikut terbaca, hapus.

## Memilih suara

Pilih dua suara yang jelas berbeda, supaya penonton tahu siapa yang bicara tanpa melihat. Kata sifatnya dari Google; minta pengguna mendengarkan pratinjau dulu karena kesannya dalam bahasa Indonesia bisa berbeda.

| Tokoh | Cowok | Cewek |
|---|---|---|
| Pede, tengil, banyak akal | Charon (informatif, tenang), Puck (ceria) | Laomedeia (ceria), Zephyr (cerah) |
| Polos, lemot, santai | Umbriel (santai), Zubenelgenubi (kasual) | Callirrhoe (santai), Leda (muda) |
| Heboh, panikan | Fenrir (bersemangat), Sadachbia (lincah) | Autonoe (cerah) |
| Bapak-bapak, bos, galak | Algenib (serak), Orus (tegas) | Kore (tegas), Gacrux (dewasa) |
| Ibu kos, guru | - | Gacrux (dewasa), Pulcherrima (lugas) |
| Lembut, romantis | Achird (ramah), Enceladus (berdesah) | Achernar (lembut), Vindemiatrix (halus) |

## Menulis gaya

Satu sampai tiga kalimat, bahasa Indonesia, berisi: siapa orangnya, suasana hatinya, tempo, dan logat. Gambarkan orangnya, bukan sekadar kata sifat. Karena satu file memuat semua kalimat tokoh itu, sebutkan perubahan emosinya sepanjang cerita.

> Anak kos dua puluhan yang polos dan agak lemot. Ngobrol santai logat Jakarta, tempo biasa. Awalnya cuek, makin lama makin bingung, kalimat terakhir teriak kesal.

Isi ini di `tokoh.<nama>.suara.gaya` pada `episode.json`, supaya `suara.py naskah` mencetaknya.

Untuk teriakan yang kurang bertenaga: minta satu kalimat itu dibuat terpisah dengan gaya "teriak marah", lalu pasang dengan `cek "nanda#13=<file>"`.
