# Menulis naskah

## Bentuk cerita

1. **Kait (0-3 detik):** langsung masalahnya, tanpa salam atau perkenalan. "Nanda, pinjem seratus ribu dong."
2. **Naik:** tiap 2-4 kalimat ada hal baru yang memperparah keadaan. Kalau satu kalimat dibuang dan cerita tetap sama, buang.
3. **Jeda canggung:** satu atau dua kali per video, 1 detik diam sebelum atau sesudah kalimat paling lucu.
4. **Kejutan akhir:** membalik anggapan penonton memakai sesuatu yang sudah ditanam di awal.
5. **Tutup cepat:** berhenti 0,5-1 detik setelah kejutan. Lebih bagus lagi bila kalimat terakhir menyambung ke kalimat pertama supaya video terasa berulang.

## Dari ide ke cerita

Ide diracik lewat `ide.md`. Sebelum menulis dialog, pastikan tiga hal: apa yang diinginkan tokoh, apa yang menghalangi, dan benda atau kalimat mana di awal cerita yang nanti dibalik oleh kejutannya.

Hindari menertawakan fisik, agama, suku, atau musibah orang; lelucon datang dari kelakuan tokohnya.

## Sambungan antar-adegan

- Sebelum pindah tempat, ada kalimat atau gerak yang membawa ke sana ("Ayo ke warteg!", lalu mereka jalan). Jangan langsung muncul di tempat baru.
- Kalimat pertama di tempat baru langsung menjelaskan di mana mereka berada.
- Kalau waktu melompat, tulis keterangannya ("setengah jam kemudian").
- Baca naskahnya hanya dari kolom "yang terlihat". Kalau ada yang terasa loncat, tambahkan jembatannya.
- Tiap pindah tempat memakan sekitar 2 detik, jadi 30 detik cukup satu perpindahan.

## Dialog

- Kalimat 2-8 kata. Lebih dari 12 kata harus dipecah, karena caption dan gerak mulut jadi melelahkan.
- Bahasa ngobrol: "lu/gua", "udah", "gimana", "dong", "sih". Baca keras-keras; kalau terdengar seperti iklan, tulis ulang.
- Tulis angka dengan huruf ("seratus ribu") supaya TTS dan pengecek suara tidak salah.
- Hindari singkatan dan kata asing yang mudah salah dibaca TTS. Tulis sesuai bunyinya bila perlu ("we-a" untuk WA) lewat isian `tts`.
- Beda tokoh, beda cara bicara. Penonton harus bisa menebak siapa yang bicara tanpa melihat.
- Panggil tokoh dengan nama yang enak didengar dan jelas diucapkan TTS. Nanda selalu dipanggil "Nanda" dan Bagas "Bagas", jangan disingkat "Nan" atau "Gas" kecuali memang jadi leluconnya.
- Jangan menjelaskan leluconnya.

## Ukuran

| Durasi | Kalimat | Kata | Lokasi |
|---|---|---|---|
| 15 detik | 8-10 | 25-30 | 1 |
| 30 detik | 14-18 | 55-70 | 1-2 |
| 45 detik | 20-26 | 85-105 | 2 |
| 60 detik | 28-34 | 115-140 | 2-3 |
| 75 detik | 34-42 | 145-175 | 3-4 |

Angka ini sudah termasuk jeda. TTS Gemini berbicara sekitar 3 kata per detik; pastikan dengan `suara.py taksir`.

Dua atau tiga tokoh paling pas. Setiap tokoh tambahan berarti satu file suara lagi untuk pengguna.

## Tampilan ke pengguna

**Judul** (perkiraan 30 detik), lalu per lokasi, misalnya "Kamar kos, siang":

| No | Tokoh | Dialog | Yang terlihat |
|---|---|---|---|
| 1 | Bagas | Nanda, pinjem seratus ribu dong. | Nanda sibuk main HP |
| 2 | Nanda | Buat apa? | |
| - | | *(hening sebentar)* | HP Nanda: catatan utang Bagas |

Adegan tanpa dialog tetap ditulis supaya pengguna bisa membayangkan. Jangan perlihatkan istilah teknis seperti nama shot atau id item.
