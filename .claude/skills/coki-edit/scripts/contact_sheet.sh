#!/usr/bin/env bash
# Tạo ảnh "contact sheet" (12 khung hình có ghi thời gian) cho mỗi video để xem nhanh nội dung.
# Dùng: bash contact_sheet.sh SRC_DIR OUT_DIR
set -e
SRC="$1"; OUT="$2"; mkdir -p "$OUT"
for f in "$SRC"/*; do
  case "${f,,}" in *.mov|*.mp4|*.m4v|*.avi|*.mkv) ;; *) continue;; esac
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  n=$(basename "${f%.*}")
  ffmpeg -v error -y -i "$f" -vf "fps=12/$d,scale=220:-2,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=6x2" -frames:v 1 "$OUT/$n.jpg"
  echo "$OUT/$n.jpg  ($(printf %.1f "$d")s)"
done
