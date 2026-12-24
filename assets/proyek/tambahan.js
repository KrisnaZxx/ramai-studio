// Tidak boleh memakai import; T (three.js) sudah diberikan lewat parameter.
// Opsional: momen khusus yang tidak bisa ditulis di episode.json.
// tiap({t, b, K, latar, kam, scene, T, shot}) sebelum render; atas({t, x, W, H}) menggambar 2D di atas frame. Hitung dari t saja (render berjalan paralel).
export default { tiap: null, atas: null };
