"""Ingest the 38-episode JK Zero Quantum Mechanics YouTube series into clean JSON dossiers.

Reads `.en.vtt` / `.en-orig.vtt` subtitles and `.description` files from the user's local
YouTubeLearning archive, deduplicates rolling WebVTT cues into clean timestamped paragraphs,
extracts primary historical paper citations and community-verified errata, and writes
`docs/book_qm/dossiers/ep01.json` .. `ep38.json` plus `manifest.json`.

Standard library only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SRC = Path("/Users/brokencryptex/Desktop/YoutubeLearning/Physics/Quantum Mechanics")
DEFAULT_OUT = ROOT / "artifacts" / "qm_dossiers"

_TIME_RE = re.compile(r"^(\d{2}:\d{2}:\d{2})\.\d{3}\s*-->\s*(\d{2}:\d{2}:\d{2})\.\d{3}")
_TAG_RE = re.compile(r"<[^>]+>")
_EP_RE = re.compile(r"^(\d{2})\s*-\s*(.+)$")
_URL_RE = re.compile(r"https?://\S+")


def parse_vtt_clean(vtt_path: Path) -> tuple[str, list[dict[str, str]]]:
    """Deduplicate rolling YouTube WebVTT cues into clean text + timestamped paragraphs."""
    raw = vtt_path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    chunks: list[tuple[str, str]] = []
    cur_ts = "00:00:00"
    prev_clean = ""

    for line in lines:
        s = line.strip()
        if not s or s.startswith("WEBVTT") or s.startswith("Kind:") or s.startswith("Language:"):
            continue
        tm = _TIME_RE.match(s)
        if tm:
            cur_ts = tm.group(1)
            continue
        cleaned = _TAG_RE.sub("", s).replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if not cleaned or cleaned == prev_clean:
            continue
        # Drop rolling prefix duplicates emitted by YouTube auto-captions
        if prev_clean and cleaned.startswith(prev_clean):
            delta = cleaned[len(prev_clean) :].strip()
            if delta:
                chunks.append((cur_ts, delta))
        elif prev_clean and prev_clean.endswith(cleaned):
            continue
        else:
            chunks.append((cur_ts, cleaned))
        prev_clean = cleaned

    # Merge into ~90-second paragraphs
    paragraphs: list[dict[str, str]] = []
    buf: list[str] = []
    p_start = chunks[0][0] if chunks else "00:00:00"
    word_count = 0
    for ts, txt in chunks:
        if not buf:
            p_start = ts
        buf.append(txt)
        word_count += len(txt.split())
        if word_count >= 160 and (txt.endswith(".") or txt.endswith("?") or word_count >= 210):
            paragraphs.append({"t": p_start, "text": " ".join(buf)})
            buf = []
            word_count = 0
    if buf:
        paragraphs.append({"t": p_start, "text": " ".join(buf)})

    full_text = " ".join(p["text"] for p in paragraphs)
    return full_text, paragraphs


def parse_description(desc_path: Path) -> dict[str, object]:
    """Extract summary, primary-source papers, and community errata from `.description`."""
    raw = desc_path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    summary_lines: list[str] = []
    errata: list[str] = []
    papers: list[dict[str, str]] = []
    section = "summary"

    for line in lines:
        s = line.strip()
        low = s.lower()
        if low.startswith("support the channel:") or low.startswith("buy me a coffee"):
            continue
        if low.startswith("errata"):
            section = "errata"
            continue
        if low.startswith("papers") or low.startswith("sources") or low.startswith("references"):
            section = "papers"
            continue
        if low.startswith("credits") or low.startswith("music") or low.startswith("videos"):
            section = "other"
            continue
        if not s:
            continue
        if section == "summary":
            summary_lines.append(s)
        elif section == "errata":
            errata.append(s.lstrip("·-* "))
        elif section == "papers":
            url_m = _URL_RE.search(s)
            url = url_m.group(0).rstrip(".,);") if url_m else ""
            title = s.lstrip("·-* ").replace(url, "").strip(" -:")
            papers.append({"title": title, "url": url})

    return {
        "summary": " ".join(summary_lines).strip(),
        "errata": errata,
        "papers": papers,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest JK Zero QM YouTube series into docs/book_qm/dossiers/.")
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    if not args.src.is_dir():
        print(f"ERROR: source directory not found: {args.src}", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    desc_files = sorted(args.src.glob("*.description"))
    manifest: list[dict[str, object]] = []

    for desc_p in desc_files:
        stem = desc_p.stem
        m = _EP_RE.match(stem)
        if not m:
            continue
        ep_num = int(m.group(1))
        title = m.group(2).replace("：", ":").strip()
        vtt_p = args.src / f"{stem}.en.vtt"
        if not vtt_p.is_file():
            vtt_p = args.src / f"{stem}.en-orig.vtt"

        desc_info = parse_description(desc_p)
        full_text, paragraphs = parse_vtt_clean(vtt_p) if vtt_p.is_file() else ("", [])
        words = len(full_text.split())
        duration_est = paragraphs[-1]["t"] if paragraphs else "00:00:00"

        dossier = {
            "episode": ep_num,
            "stem": stem,
            "title": title,
            "summary": desc_info["summary"],
            "errata": desc_info["errata"],
            "papers": desc_info["papers"],
            "word_count": words,
            "last_timestamp": duration_est,
            "paragraph_count": len(paragraphs),
            "paragraphs": paragraphs,
        }
        out_p = args.out / f"ep{ep_num:02d}.json"
        out_p.write_text(json.dumps(dossier, indent=2, ensure_ascii=False), encoding="utf-8")
        manifest.append(
            {
                "episode": ep_num,
                "title": title,
                "summary": str(desc_info["summary"])[:220],
                "errata_count": len(desc_info["errata"]),  # type: ignore[arg-type]
                "papers_count": len(desc_info["papers"]),  # type: ignore[arg-type]
                "word_count": words,
                "last_timestamp": duration_est,
                "file": out_p.name,
            }
        )

    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(
        json.dumps({"episodes_total": len(manifest), "source": str(args.src), "episodes": manifest}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    total_words = sum(int(e["word_count"]) for e in manifest)
    total_errata = sum(int(e["errata_count"]) for e in manifest)
    total_papers = sum(int(e["papers_count"]) for e in manifest)
    print(f"Ingested {len(manifest)} episodes: {total_words:,} words, {total_papers} primary papers, {total_errata} errata -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
