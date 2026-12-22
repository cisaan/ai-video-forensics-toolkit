# Extended video integrity and detector evaluation experiment

## Question

Can a file hash change without a change in the decoded video frames? Can a detector's classification error change after a normal re-export? These are distinct questions. Only the first was tested on media here.

## Controlled media experiment (22 December 2026)

Input: the original two-second synthetic FFmpeg test pattern bundled with this repository at commit `6ecd12b`. No case footage. The original, an exact copy, the existing resized export, a same-resolution H.264 re-encode (CRF 23), and a stream-copy remux with faststart were analysed. Python 3.12.16, FFmpeg/ffprobe 7.1.6. All five decoded successfully; toolkit reports and FFmpeg frame MD5 records were produced locally. The exact copy also passed a direct byte comparison.

| File | Bytes | SHA-256 prefix | Dimensions | Decoded-frame record equals original |
| --- | ---: | --- | --- | --- |
| Original | 69,702 | `70b10c4b286f` | 320 × 240 | Yes |
| Exact copy | 69,702 | `70b10c4b286f` | 320 × 240 | Yes |
| Remux (no re-encode) | 69,702 | `0ad473430618` | 320 × 240 | Yes |
| Same-resolution re-encode | 66,637 | `d5363773d9e7` | 320 × 240 | No |
| Resized re-encode | 44,191 | `bde3f4a45ae8` | 240 × 180 | No |

All were H.264, 48 frames and 2 seconds according to ffprobe. The remux hash changed even though file size, dimensions and decoded-frame records matched. This is evidence of differing container bytes, not evidence of deceptive editing. The same-resolution re-encode changed the frame records despite matching dimensions. The frame MD5 comparison is a diagnostic for this controlled exercise, not a proof of content authenticity.

Reproduce with Python 3.10+ and FFmpeg/ffprobe (including libx264):

```sh
sh docs/reexport-demo/reproduce-extended.sh
```

The script creates a temporary directory and prints full hashes and frame-record comparisons; fresh encodes may differ across FFmpeg builds. Keep raw initial-review reports private because they contain paths. Do not run the experiment on original evidence files.

## Paired detector evaluation (research-ready, not a benchmark result)

[Stamnas, Štruc and Sanchez (2026), DecepTIV](https://arxiv.org/abs/2612.22041), specifically the encoding comparison in Table VII, motivates a separate experiment. Their [official implementation](https://github.com/sotossta/DecepTIV) lists a roughly 90 GB full dataset and pretrained weights; select a properly licensed, manageable held-out subset and an available checkpoint before running inference. No model weights, clips from that dataset or unverified classifier outputs were downloaded or evaluated here.

The new evaluator accepts one row per held-out clip, with verified ground-truth label and two scores from the **same** detector (higher means generated). It uses a fixed threshold and reports separate false-positive and false-negative rates, percentage-point change and paired correct-to-wrong/wrong-to-correct counts. It rejects duplicates, missing classes and invalid scores. It is model-agnostic and requires only Python's standard library.

CSV header:

```csv
clip_id,label,original_score,reexport_score
```

Fill rows with actual scores only; labels must be `real` or `generated`. Choose and record the model checkpoint/version and decision threshold in advance. Use the same re-export treatment for both classes; do not tune on the held-out set. Use scene-matched samples where possible, avoid collecting private footage and confirm data/weight licences. Record provenance, test split, clip count, transformations and inference settings separately; avoid duplicate scenes across splits. If a study is large enough, use grouped paired confidence intervals and report uncertainty rather than assuming independence between clips from one source.

```sh
python3 src/evaluate_reexport.py verified-scores.csv --model "detector checkpoint/version" --threshold 0.5
python3 -m unittest discover -s tests -v
```

The threshold above is an example, not the correct value for every model. Unit tests use invented scores to check arithmetic and validation; they are not model performance. No operational error rates were measured. Neither this experiment nor a model score establishes that a depicted event happened, the origin of a clip, or legal admissibility.

## Benefits and challenges

Students and junior analysts can now reproduce a stronger control comparison and evaluate actual paired detector scores without confusing byte integrity, decoded frames, and AI classification. Matching metadata alone does not imply unchanged bytes; a changed hash is not a tampering finding. A reliable detector study still needs labelled data, a verified model, a preselected threshold and enough examples for uncertainty estimates.
