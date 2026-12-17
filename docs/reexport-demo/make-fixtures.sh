#!/bin/sh
# Run from the repository root. Pass a new output directory to keep fixtures separate.
set -eu
out=${1:?Usage: sh docs/reexport-demo/make-fixtures.sh NEW_OUTPUT_DIRECTORY}
mkdir "$out"
ffmpeg -nostdin -v error -f lavfi -i 'testsrc2=size=320x240:rate=24' -t 2 -an \
  -c:v libx264 -pix_fmt yuv420p -threads 1 -movflags +faststart "$out/01-original.mp4"
ffmpeg -nostdin -v error -i "$out/01-original.mp4" -map 0:v:0 -vf scale=240:180 -an \
  -c:v libx264 -pix_fmt yuv420p -threads 1 -movflags +faststart "$out/02-reexport.mp4"
cp "$out/01-original.mp4" "$out/03-byte-copy.mp4"
