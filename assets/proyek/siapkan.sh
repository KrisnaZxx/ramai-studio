#!/usr/bin/env bash
# bash siapkan.sh FOLDER_PROYEK -> menyiapkan proyek di tempat ini juga (cloud AI atau komputer). Yang sudah ada tidak dipasang lagi.
set -u; SK="$(cd "$(dirname "$0")/../.." && pwd)"; P="${1:?tulis folder proyek}"; mkdir -p "$P/audio" "$P/suara"; P="$(cd "$P" && pwd)"
for f in mesin.siap.js render.cjs suara.py warga.json font; do cp -r "$SK/assets/proyek/$f" "$P/"; done
rm -rf "$P/aset-suara"; cp -r "$SK/assets/suara" "$P/aset-suara"; mkdir -p "$P/efek-saya" "$P/musik-saya"
for f in episode.json tambahan.js; do [ -f "$P/$f" ] || cp "$SK/assets/proyek/$f" "$P/"; done
KURANG=0; for c in node python3; do command -v $c >/dev/null || { echo "KURANG: $c"; KURANG=1; }; done
command -v ffmpeg >/dev/null || { (apt-get install -y -qq ffmpeg || { apt-get update -qq && apt-get install -y -qq ffmpeg; }) >/dev/null 2>&1; command -v ffmpeg >/dev/null || { echo "KURANG: ffmpeg"; KURANG=1; }; }
coba() { # render satu frame contoh di folder terpisah, supaya episode pengguna tidak tersentuh
  local c="$P/.coba"; rm -rf "$c"; mkdir -p "$c"; for f in mesin.siap.js render.cjs warga.json font episode.json; do cp -r "$SK/assets/proyek/$f" "$c/"; done; cp "$SK/assets/proyek/contoh-jadwal.json" "$c/jadwal.json"
  for d in node_modules chromium; do [ -d "$P/$d" ] && ln -s "$P/$d" "$c/$d"; done; (cd "$c" && timeout 60 node render.cjs --cuplik 0.5 >/dev/null 2>"$P/audio/galat.txt" && [ -s hasil/cuplikan-1.jpg ]); local r=$?; rm -rf "$c"; return $r; }
M="${LEMARI_ASR:-$HOME/.cache/lemari-asr}"; N=sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12
( if coba; then echo "OK: render (browser sudah ada di sini)"
  elif cd "$P" && npm i --no-audit --no-fund --silent --prefix "$P" playwright >/dev/null 2>&1 && timeout 240 npx playwright install --with-deps chromium >/dev/null 2>&1 && coba; then echo "OK: render (Chromium baru dipasang)"
  elif cd "$P" && npm i --no-audit --no-fund --silent --prefix "$P" @sparticuz/chromium >/dev/null 2>&1 && mkdir -p chromium && node --input-type=module -e "import c from '@sparticuz/chromium';import{cpSync,readdirSync}from'fs';import{dirname}from'path';c.setGraphicsMode=true;const e=await c.executablePath();for(const f of readdirSync(dirname(e)))if(/^(chromium|lib(EGL|GLESv2|vk_swiftshader|vulkan)\.so[.0-9]*|vk_swiftshader_icd\.json)$/.test(f))cpSync(dirname(e)+'/'+f,'chromium/'+f)" >/dev/null 2>&1 && coba; then echo "OK: render (Chromium dari npm)"
  else echo "GAGAL: render. $(head -2 "$P/audio/galat.txt" | tr '\n' ' ')"; fi; rm -f "$P/audio/galat.txt" ) &
( cek() { python3 -c "import $1" 2>/dev/null; }; cek numpy || pip install -q numpy >/dev/null 2>&1 || pip install -q --break-system-packages numpy >/dev/null 2>&1; cek sherpa_onnx || pip install -q sherpa-onnx >/dev/null 2>&1 || pip install -q --break-system-packages sherpa-onnx >/dev/null 2>&1
  cek numpy && echo "OK: pengolah suara" || echo "GAGAL: numpy"
  [ -f "$M/$N/model.int8.onnx" ] || { mkdir -p "$M" && curl -fsSL --retry 2 --connect-timeout 15 "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2" 2>/dev/null | tar xj -C "$M" 2>/dev/null; }
  [ -s "$M/ciri-suara.onnx" ] || { mkdir -p "$M"; curl -fsSL --retry 2 --connect-timeout 15 -o "$M/ciri.tmp" "https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_zh_en_16k-common_advanced.onnx" 2>/dev/null && mv "$M/ciri.tmp" "$M/ciri-suara.onnx"; }
  [ -s "$M/ciri-suara.onnx" ] && cek sherpa_onnx && echo "OK: penjaga suara warga" || echo "TERBATAS: penjaga suara warga tidak bisa dipasang; suara tetap memakai pilihan yang sama, tapi kemiripannya tidak diukur."
  [ -f "$M/$N/model.int8.onnx" ] && cek sherpa_onnx && echo "OK: pengecek isi suara" || echo "TERBATAS: pengecek isi suara tidak bisa dipasang; suara tetap dipotong otomatis, tapi isinya tidak dicek dan caption kuning hanya perkiraan." ) &
wait; [ $KURANG = 0 ] && echo "Proyek siap: $P"
