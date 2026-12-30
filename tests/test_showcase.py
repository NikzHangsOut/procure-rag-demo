from __future__ import annotations
import json
import subprocess
import sys
import unittest
from pathlib import Path

from procurerag.__main__ import load_fixture
from procurerag.categories import CATEGORY_NAMES
from procurerag.chunking import fixed_size_chunks, sentence_aware_chunks
from procurerag.pipeline import ProcureRAGPipeline
from procurerag.retrievers import BM25Retriever
from procurerag.chunking import Chunk

ROOT = Path(__file__).resolve().parents[1]

class TestShowcase(unittest.TestCase):
    def test_category_count(self):
        self.assertEqual(len(CATEGORY_NAMES), 14)

    def test_chunk_offsets_preserve_whitespace(self):
        text = ("  First  sentence.\nNext clause.\n\n"
                "Repeated phrase.  Repeated phrase.\n\n" + "X" * 2010)
        for chunks in (fixed_size_chunks(text, 100, 50),
                       sentence_aware_chunks(text, 70, 100)):
            self.assertTrue(chunks)
            self.assertEqual(chunks[-1].end, len(text))
            for c in chunks:
                self.assertEqual(c.text, text[c.start:c.end])
                self.assertLessEqual(len(c.text), 100)

    def test_invalid_chunk_params(self):
        with self.assertRaises(ValueError):
            fixed_size_chunks("demo", 10, 0)
        with self.assertRaises(ValueError):
            sentence_aware_chunks("demo", 50, 10)

    def test_bm25_relevance(self):
        chunks = [Chunk("Delivery package.", 0, 17, 0),
                  Chunk("Aggregate liability cap.", 18, 41, 1)]
        self.assertEqual(BM25Retriever(chunks).search("liability cap")[0].chunk.chunk_id, 1)
        self.assertEqual(BM25Retriever(chunks).search("nonexistent term"), [])

    def test_fixture_a_exact_candidates(self):
        doc = load_fixture("agreement_a")
        selected = ["Cap On Liability", "Renewal Term", "Termination For Convenience", "Audit Rights"]
        result = ProcureRAGPipeline().analyze_contract(doc, selected)
        self.assertEqual(len(result.findings), 4)
        expect = ["Liability cap", "Renewal term", "Exit rights", "Audit rights"]
        for f, term in zip(result.findings, expect):
            self.assertIn(term, f.span_text)
            self.assertEqual(f.span_text, doc[f.start:f.end])
            self.assertTrue(f.source_match)
            self.assertEqual(f.status, "candidate")

    def test_fixture_b_exact_candidates(self):
        doc = load_fixture("agreement_b")
        selected = ["Insurance", "Price Restrictions", "Ip Ownership Assignment"]
        result = ProcureRAGPipeline().analyze_contract(doc, selected)
        for f, term in zip(result.findings, ("Insurance", "Price restrictions", "Intellectual property assignment")):
            self.assertIn(term, f.span_text)
            self.assertEqual(f.span_text, doc[f.start:f.end])
        self.assertEqual(len(result.findings), 3)

    def test_no_candidate_not_absence(self):
        result = ProcureRAGPipeline().analyze_contract("Routine delivery crates.", ["Non-Compete"])
        self.assertEqual(result.findings, [])
        self.assertEqual(result.categories_without_candidates, ["Non-Compete"])

    def test_empty_and_unknown(self):
        result = ProcureRAGPipeline().analyze_contract("", ["Cap On Liability"])
        self.assertFalse(result.findings)
        with self.assertRaises(ValueError):
            ProcureRAGPipeline().analyze_contract("Routine.", ["Unknown"])

    def test_long_input_bounded(self):
        with self.assertRaises(ValueError):
            ProcureRAGPipeline().analyze_contract("x" * 50001)
    
    def test_no_file_upload(self):
        with self.assertRaises(ValueError):
            load_fixture("../anything")

    def test_cli_json(self):
        command = [sys.executable, "-m", "procurerag", "--fixture", "agreement_a",
                   "--category", "Cap On Liability"]
        output = subprocess.check_output(command, cwd=ROOT, text=True)
        report = json.loads(output)
        self.assertTrue(report["synthetic"])
        self.assertTrue(report["findings"][0]["source_match"])
        self.assertIn("not legal", report["notice"])

    def test_cli_html(self):
        command = [sys.executable, "-m", "procurerag", "--fixture", "agreement_b",
                   "--category", "Insurance", "--format", "html"]
        output = subprocess.check_output(command, cwd=ROOT, text=True)
        self.assertIn("CANDIDATE EVIDENCE", output)
        self.assertIn("synthetic", output.lower())
        self.assertIn("Content-Security-Policy", output)
        self.assertNotIn("<script", output.lower())

if __name__ == "__main__":
    unittest.main()
