"""Create privacy-conscious initial-review reports for local video files.

This is an educational triage helper, not a forensic acquisition or validation
system. It records hashes and selected metadata; it does not prove authenticity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

CHUNK_SIZE = 1024 * 1024
LIMITATIONS = [
    "This educational tool records technical facts; it does not establish origin or authenticity.",
    "Metadata can be absent, changed, or misleading.",
    "A SHA-256 hash identifies a particular file but does not prove it is genuine or legally admissible.",
    "The tool does not determine whether content was edited or AI-generated.",
    "The report is unsigned and is not a complete chain-of-custody record.",
]


def utc_time(timestamp: float) -> str:
    """Format a filesystem timestamp as UTC."""
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    """Hash a file in chunks so large videos are not loaded into memory."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_details(path: Path) -> dict:
    """Return technical facts without disclosing the host's absolute path."""
    stat = path.stat()
    return {
        "name": path.name,
        "suffix": path.suffix.lower(),
        "size_bytes": stat.st_size,
        "created_utc": utc_time(stat.st_ctime),
        "modified_utc": utc_time(stat.st_mtime),
        "sha256": sha256_file(path),
    }


def collect_ffprobe(path: Path) -> dict:
    """Collect metadata only when explicitly requested by the operator.

    ffprobe parses a potentially complex media file. Keep it optional and run it
    only for authorised files, preferably inside an isolated environment.
    """
    if shutil.which("ffprobe") is None:
        return {"available": False, "reason": "ffprobe is not installed"}
    command = [
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=30, check=False
        )
    except subprocess.TimeoutExpired:
        return {"available": True, "error": "ffprobe timed out after 30 seconds"}
    if result.returncode != 0:
        return {"available": True, "error": "ffprobe failed"}
    try:
        return {"available": True, "data": json.loads(result.stdout)}
    except json.JSONDecodeError:
        return {"available": True, "error": "ffprobe returned invalid JSON"}


def _markdown_escape(value: str) -> str:
    """Escape untrusted filenames before placing them in Markdown text."""
    value = "".join(char for char in value if char >= " " and char != "\\x7f")
    special = "`*_{}[]<>!|"
    return "".join((chr(92) + char) if char in special else char for char in value)

def markdown_report(report: dict) -> str:
    """Render a readable report while keeping metadata inside a safe code fence."""
    facts = report["file"]
    metadata_json = json.dumps(report["ffprobe"], indent=2)
    marker = chr(96)
    longest_run = 0
    current_run = 0
    for character in metadata_json:
        current_run = current_run + 1 if character == marker else 0
        longest_run = max(longest_run, current_run)
    fence = marker * max(3, longest_run + 1)
    lines = [
        "# Initial Review Report", "",
        "## File facts", "",
        f"- **Name:** {_markdown_escape(facts['name'])}",
        f"- **Size:** {facts['size_bytes']} bytes",
        f"- **Modified (UTC):** {facts['modified_utc']}",
        f"- **SHA-256:** `{facts['sha256']}`", "",
        "## Limitations", "",
    ]
    lines.extend(f"- {item}" for item in report["limitations"])
    lines.extend([
        "", "## Metadata collection", "", f"{fence}json",
        metadata_json, fence, "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create an initial-review evidence report for one local file."
    )
    parser.add_argument("file", type=Path, help="Path to the file to inspect")
    parser.add_argument(
        "--output-dir", type=Path, default=Path("reports"),
        help="Directory for generated reports",
    )
    parser.add_argument(
        "--ffprobe", action="store_true",
        help="Opt in to parsing media metadata with ffprobe (use only on authorised files)",
    )
    parser.add_argument(
        "--no-ffprobe", action="store_false", dest="ffprobe",
        help=argparse.SUPPRESS,
    )
    parser.set_defaults(ffprobe=False)
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error(f"file not found or not a file: {args.file}")

    ffprobe = (
        collect_ffprobe(args.file)
        if args.ffprobe
        else {"available": False, "reason": "not requested; use --ffprobe to opt in"}
    )
    report = {
        "report_version": "0.1.0",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Educational initial technical review of one local file.",
        "file": file_details(args.file),
        "ffprobe": ffprobe,
        "limitations": LIMITATIONS,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    base = args.file.stem + "_report"
    json_path = args.output_dir / f"{base}.json"
    markdown_path = args.output_dir / f"{base}.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(markdown_report(report), encoding="utf-8")
    print(f"Created: {json_path}")
    print(f"Created: {markdown_path}")


if __name__ == "__main__":
    main()
