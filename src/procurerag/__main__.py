"""Showcase command-line entry point: only bundled fictional fixtures are accepted."""
from __future__ import annotations
import argparse
import json
from dataclasses import asdict
from html import escape
from importlib.resources import files
from pathlib import Path

from .categories import CATEGORY_BY_NAME, CATEGORY_NAMES
from .pipeline import ProcureRAGPipeline

FIXTURES = ("agreement_a", "agreement_b")

def load_fixture(name: str) -> str:
    if name not in FIXTURES:
        raise ValueError("Only bundled synthetic fixtures are supported")
    return files("procurerag").joinpath("fixtures", name + ".txt").read_text(encoding="utf-8")

def html_report(name: str, result) -> str:
    cards = []
    for f in result.findings:
        cards.append(
            "<article><div class='eyebrow'>CANDIDATE EVIDENCE · SOURCE MATCH</div>"
            f"<h2>{escape(f.category)}</h2>"
            f"<blockquote>{escape(f.span_text)}</blockquote>"
            f"<p>{escape(CATEGORY_BY_NAME[f.category].rationale)}</p>"
            f"<small>Characters {f.start}–{f.end} · Lexical score {f.retrieval_score:.3f}</small></article>"
        )
    missing = ", ".join(result.categories_without_candidates) or "None"
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ProcureRAG | Synthetic review</title><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<style>body{margin:0;background:#f5f4ef;color:#19303a;font:16px/1.55 system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:32px 20px}header{background:#193749;color:#f8faf7;padding:32px;border-radius:20px}
h1{font-size:clamp(28px,5vw,48px);margin:6px 0}header p{max-width:65ch} .eyebrow{font-size:12px;letter-spacing:1px;font-weight:700;color:#327b75}
header .eyebrow{color:#a0ded1}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:18px;margin:24px 0}article{border:1px solid #d8dfd9;border-radius:14px;padding:20px;background:#fff}h2{font-size:19px;margin:6px 0}blockquote{margin:14px 0;background:#edf5f1;border-left:4px solid #327b75;padding:15px;white-space:pre-wrap}small{color:#455c65}footer{font-size:14px;color:#455c65}</style></head>
<body><main><header><div class="eyebrow">PROCUREMENT INTELLIGENCE / SYNTHETIC DEMO</div><h1>ProcureRAG</h1>
<p>Review candidate clause evidence from a fictional agreement. Exact source offsets are checked; legal meaning and risk are not verified.</p></header>""" + (
        f"<p><strong>Fixture:</strong> {escape(name)} · {result.chunk_count} chunks · {len(result.findings)} candidates</p>"
        f"<section>{''.join(cards)}</section>"
        f"<p><strong>No candidate found:</strong> {escape(missing)}. This is not proof that clauses are absent.</p>"
        "<footer>No real contracts, no external model calls, and no legal advice. Generated locally from bundled fictional text.</footer></main></body></html>"
    )

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fixture", choices=FIXTURES, default="agreement_a")
    ap.add_argument("--chunking", choices=("sentence", "fixed"), default="sentence")
    ap.add_argument("--category", action="append", choices=CATEGORY_NAMES, help="Can be repeated")
    ap.add_argument("--top-k", type=int, choices=range(1, 6), default=1)
    ap.add_argument("--format", choices=("json", "html"), default="json")
    ap.add_argument("--output", type=Path, help="Optional output file; otherwise print to stdout")
    args = ap.parse_args(argv)
    # Synthetic fixture is the only input path, intentionally.
    text = load_fixture(args.fixture)
    selected = args.category or [
        "Cap On Liability", "Renewal Term", "Termination For Convenience",
        "Audit Rights", "Insurance", "Price Restrictions",
        "Ip Ownership Assignment", "Non-Compete"
    ]
    result = ProcureRAGPipeline(args.chunking, args.top_k).analyze_contract(text, selected)
    if args.format == "html":
        output = html_report(args.fixture, result)
    else:
        output = json.dumps({
            "fixture": args.fixture,
            "synthetic": True,
            "notice": "Lexical evidence candidates only; not legal or semantic validation.",
            **asdict(result),
        }, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
