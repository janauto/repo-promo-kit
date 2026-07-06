#!/usr/bin/env bash
# convert_media.sh — ffmpeg presets for platform-ready video, with size/duration checks.
#
# Usage:
#   convert_media.sh twitter-mp4  IN OUT      # H.264/yuv420p/30fps/faststart, warn >140s
#   convert_media.sh twitter-gif  IN OUT      # two-pass palette GIF, fps=12 w=960, warn >15MB
#   convert_media.sh xhs-mp4      IN OUT      # vertical 3:4 1080x1440: blur-pad landscape source
#   convert_media.sh speedup      IN OUT 2    # setpts speed-up (factor arg3) — MUST label "Nx speed" in copy
#   convert_media.sh poster       IN OUT [SS] # extract poster frame (default 1s in)
set -euo pipefail

MODE="${1:?mode}" ; IN="${2:?input}" ; OUT="${3:?output}"

dur()  { ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$1" 2>/dev/null | cut -d. -f1; }
size() { du -m "$1" | cut -f1; }

case "$MODE" in
  twitter-mp4)
    ffmpeg -hide_banner -loglevel error -y -i "$IN" -c:v libx264 -pix_fmt yuv420p -r 30 -crf 20 \
      -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -movflags +faststart "$OUT"
    D=$(dur "$OUT"); [ "${D:-0}" -gt 140 ] && echo "WARNING: ${D}s > Twitter 140s limit" >&2
    ;;
  twitter-gif)
    PAL="$(mktemp -t pal).png"
    FILTERS="fps=12,scale=960:-1:flags=lanczos"
    ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf "$FILTERS,palettegen" "$PAL"
    ffmpeg -hide_banner -loglevel error -y -i "$IN" -i "$PAL" -lavfi "$FILTERS[x];[x][1:v]paletteuse" "$OUT"
    rm -f "$PAL"
    S=$(size "$OUT"); [ "$S" -gt 15 ] && echo "WARNING: ${S}MB > 15MB Twitter GIF limit — lower fps/width or trim" >&2
    ;;
  xhs-mp4)
    # 1080x1440 (3:4). Landscape source becomes centered over a blurred fill.
    ffmpeg -hide_banner -loglevel error -y -i "$IN" -c:v libx264 -pix_fmt yuv420p -r 30 -crf 20 -movflags +faststart \
      -lavfi "[0:v]scale=1080:1440:force_original_aspect_ratio=increase,crop=1080:1440,boxblur=24:6[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
      "$OUT"
    D=$(dur "$OUT"); [ "${D:-0}" -gt 300 ] && echo "WARNING: ${D}s > Xiaohongshu 5min limit" >&2
    ;;
  speedup)
    FACTOR="${4:?speed factor, e.g. 2}"
    ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf "setpts=PTS/${FACTOR}" -an -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart "$OUT"
    echo "NOTE: sped up ${FACTOR}x — label '${FACTOR}x speed' wherever this video is used" >&2
    ;;
  poster)
    SS="${4:-1}"
    ffmpeg -hide_banner -loglevel error -y -ss "$SS" -i "$IN" -frames:v 1 -update 1 -q:v 2 "$OUT"
    ;;
  *)
    echo "unknown mode: $MODE (twitter-mp4|twitter-gif|xhs-mp4|speedup|poster)" >&2; exit 1
    ;;
esac
echo "wrote: $OUT ($(size "$OUT")MB$( D=$(dur "$OUT"); [ -n "$D" ] && echo ", ${D}s"))"
