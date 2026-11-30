#!/usr/bin/env bash
# Extrai os 4 tiers de quadros de UM master 2K (usado pelo editor-de-quadros).
# Uso: ferramentas/extrair_quadros.sh master-2k.mp4 <pasta> <n_quadros>
#   ex: ferramentas/extrair_quadros.sh braz-pano-t1.mp4 pano1 80
# Regras: SEMPRE do mp4 original (nunca de quadros já comprimidos); 10 qps.
set -euo pipefail
SRC="$1"; DIR="$2"; N="$3"; SITE="${SITE:-site}"
for spec in "f2k:0:88" "f:1920:90" "fm:1280:82" "fq:640:62"; do
  IFS=: read -r T W Q <<<"$spec"
  mkdir -p "$SITE/$T/$DIR"
  VF="fps=10"; [ "$W" != "0" ] && VF="fps=10,scale=$W:-2:flags=lanczos"
  ffmpeg -v error -y -i "$SRC" -vf "$VF" -frames:v "$N" -c:v libwebp -quality "$Q" \
         -preset photo -compression_level 4 "$SITE/$T/$DIR/f_%03d.webp"
  echo "$T/$DIR: $(ls "$SITE/$T/$DIR" | wc -l) quadros, $(du -sh "$SITE/$T/$DIR" | cut -f1)"
done
