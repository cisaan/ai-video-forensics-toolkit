#!/bin/sh
# Run from any directory; write all results to a new temporary folder.
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")/../.." && pwd)
work=$(mktemp -d)
printf 'Local output directory: %s\n' "$work"
cp "$root/docs/reexport-demo/01-original.mp4" "$work/original.mp4"
cp "$root/docs/reexport-demo/02-reexport.mp4" "$work/resized.mp4"
cp "$work/original.mp4" "$work/copy.mp4"
cd "$work"
ffmpeg -hide_banner -loglevel error -i original.mp4 -c:v libx264 -preset medium -crf 23 -an same-resolution.mp4
ffmpeg -hide_banner -loglevel error -i original.mp4 -c copy -movflags +faststart remux.mp4
for clip in *.mp4; do
    ffmpeg -v error -i "$clip" -f null -
    python3 "$root/src/video_forensics.py" "$clip" --output-dir reports
    ffmpeg -v error -i "$clip" -map 0:v:0 -f framemd5 "${clip%.mp4}.framemd5"
done
python3 - <<'PY'
import json
from pathlib import Path
original = json.loads(Path("reports/original_report.json").read_text())
for path in sorted(Path("reports").glob("*.json")):
    data = json.loads(path.read_text())
    file = data["file"]
    video = next(s for s in data["ffprobe"]["data"]["streams"] if s["codec_type"] == "video")
    name = file["name"]
    print(name, file["size_bytes"], file["sha256"], video["width"], video["height"],
          "same decoded-frame records:",
          Path(name.replace(".mp4", ".framemd5")).read_bytes() == Path("original.framemd5").read_bytes())
PY
cmp original.mp4 copy.mp4
cmp original.framemd5 remux.framemd5
