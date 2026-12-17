# Video integrity demo: what changes after a re-export?

This controlled exercise uses a two-second synthetic test pattern, not case footage. It shows what the toolkit can measure about two video files, and what those measurements cannot tell us about the video itself.

## Measured results

| Input | SHA-256 (first 12 characters) | Video dimensions | What happened |
| :--- | :--- | :--- | :--- |
| [Synthetic original](01-original.mp4) | `70b10c4b286f` | 320 × 240 | Generated in FFmpeg |
| [Labelled re-export](02-reexport.mp4) | `bde3f4a45ae8` | 240 × 180 | Resized and encoded again |
| Byte-for-byte copy | `70b10c4b286f` | 320 × 240 | Copied without re-encoding |

The toolkit recorded the SHA-256 values. Its optional ffprobe step recorded video dimensions. [Full results](results.json) omit absolute paths, timestamps and unrelated metadata. Tested against [toolkit commit `32f762b`](https://github.com/cisaan/ai-video-forensics-toolkit/commit/32f762bfeb5fe7bdb7c4ef2733ec775441732849) with ffprobe 7.1.6 and Python 3.12.

## What the evidence supports

The copy's matching hash is consistent with byte-for-byte identity. The re-export's different hash establishes that its bytes differ from the original; the smaller dimensions describe one observed change. We know why the change happened because we controlled the re-export, not because the toolkit identified a cause.

A different hash alone does not establish deceptive editing or AI generation. A matching hash says nothing about whether the content was authentic before copying. Neither report establishes whether a depicted event took place. This is a reproducible demonstration, not validation for casework.

## Reproduce

From the repository root, with Python 3.10+ and FFmpeg/ffprobe installed:

```sh
work=$(mktemp -d)
cp docs/reexport-demo/01-original.mp4 "$work/01-original.mp4"
cp docs/reexport-demo/02-reexport.mp4 "$work/02-reexport.mp4"
cp "$work/01-original.mp4" "$work/03-byte-copy.mp4"
for clip in "$work"/*.mp4; do
  python3 src/video_forensics.py "$clip" --output-dir "$work/reports"
done
```

Use the bundled clips to check the exact hashes. To generate a fresh set instead, run `sh docs/reexport-demo/make-fixtures.sh "$work/fresh"`. Fresh encodes may differ across FFmpeg builds; compare the original with its own copy and re-export. Keep raw reports local: the toolkit version used here records absolute paths.
