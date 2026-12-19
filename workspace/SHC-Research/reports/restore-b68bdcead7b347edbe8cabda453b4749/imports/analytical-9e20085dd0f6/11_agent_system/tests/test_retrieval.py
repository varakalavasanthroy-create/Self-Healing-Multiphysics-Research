import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from shm_agents.retrieval import CorpusIndex, citation_for, validate_citation


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.corpus = self.root / "literature"
        self.corpus.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def index(self):
        index = CorpusIndex([self.corpus])
        index.build(self.root / "index.json")
        return index

    def test_ranked_real_bm25_exact_contiguous_quotes_and_spans(self):
        source = self.corpus / "paper.md"
        source.write_text("# Shell rupture study\n\nEpoxy shell modulus E = 3.2 GPa.\n\nRupture by crack loading.\n", encoding="utf-8")
        (self.corpus / "other.md").write_text("# Food study\nTomatoes and oranges.", encoding="utf-8")
        index = self.index()
        passages = index.search("shell rupture epoxy")
        self.assertEqual(len(passages), 1)
        p = passages[0]
        original = "\n".join(source.read_text(encoding="utf-8").splitlines())
        self.assertIn(p["text"], original)
        self.assertEqual((p["line_start"], p["line_end"]), (1, 5))
        self.assertGreater(p["score"], 0)
        self.assertIsNone(validate_citation(citation_for(p), passages))

    def test_large_paragraph_chunks_overlap_without_newlines(self):
        body = "shell rupture " * 700
        (self.corpus / "long.txt").write_text(body, encoding="utf-8")
        index = self.index()
        passages = index.search("rupture", top_k=20)
        self.assertGreater(len(passages), 3)
        for p in passages:
            self.assertIn(p["text"], body)
            self.assertEqual((p["line_start"], p["line_end"]), (1, 1))
        chunks = index.data["passages"]
        self.assertEqual(chunks[0]["text"][-240:], chunks[1]["text"][:240])

    def test_identity_uses_filename_not_F_number_and_deduplicates(self):
        body = "# Capsule rupture\nE = 3.2 GPa in epoxy.\n"
        for name in ("F42_paper.pdf.md", "F99_paper.pdf.md"):
            (self.corpus / name).write_text(body, encoding="utf-8")
        inventory = self.root / "inventory.csv"
        inventory.write_text("Doc_ID,Filename\nD03,paper.pdf\n", encoding="utf-8")
        index = CorpusIndex([self.corpus], inventory)
        summary = index.build(self.root / "index.json")
        self.assertEqual(summary["coverage"]["indexed_unique_documents"], 1)
        self.assertEqual(summary["coverage"]["duplicate_files"], 1)
        self.assertEqual(index.search("rupture")[0]["Doc_ID"], "D03")
        self.assertEqual(index.documents()["D03"]["aliases"], ["D03", "F42", "F99"])

    def test_source_change_invalidates_cached_passages(self):
        source = self.corpus / "paper.md"
        source.write_text("shell E = 3.2 GPa", encoding="utf-8")
        index = self.index()
        source.write_text("shell E = 4.2 GPa", encoding="utf-8")
        self.assertEqual(index.search("shell"), [])
        self.assertTrue(any("STALE_SOURCE_HASH" in d["error"] for d in index.diagnostics))

    def test_forged_index_text_spans_and_identity_rejected(self):
        (self.corpus / "paper.md").write_text("shell E = 3.2 GPa", encoding="utf-8")
        self.index()
        original = json.loads((self.root / "index.json").read_text(encoding="utf-8"))
        for field, value in (("text", "shell E = 999 GPa"), ("line_start", 99), ("page", 14), ("Doc_ID", "D99")):
            forged = json.loads(json.dumps(original))
            forged["passages"][0][field] = value
            target = self.root / "forged.json"
            target.write_text(json.dumps(forged), encoding="utf-8")
            index = CorpusIndex([self.corpus]).load(target)
            self.assertEqual(index.search("shell"), [])
            self.assertTrue(any("INDEX_PASSAGE_NOT_SOURCE_GROUNDED" in d["error"] for d in index.diagnostics))

    def test_outside_configured_roots_index_source_is_excluded(self):
        (self.corpus / "paper.md").write_text("rupture shell", encoding="utf-8")
        self.index()
        other = self.root / "other"
        other.mkdir()
        index = CorpusIndex([other]).load(self.root / "index.json")
        self.assertEqual(index.search("rupture"), [])
        self.assertTrue(any("SOURCE_OUTSIDE_SELECTED_CORPUS" in d["error"] for d in index.diagnostics))

    def test_empty_corpus_no_hits_and_immutable_index(self):
        index = self.index()
        self.assertEqual(index.search("rupture"), [])
        self.assertFalse(index.data["coverage"]["complete"])
        with self.assertRaises(FileExistsError):
            index.build(self.root / "index.json")
        for query in ("", None, "x" * 10001):
            with self.assertRaises(ValueError):
                index.search(query)
        with self.assertRaises(ValueError):
            index.search("rupture", top_k=True)

    def test_unavailable_pdf_extractor_reports_partial_coverage(self):
        (self.corpus / "valid.txt").write_text("capsule rupture", encoding="utf-8")
        (self.corpus / "unreadable.pdf").write_bytes(b"invalid PDF")
        index = self.index()
        self.assertFalse(index.data["coverage"]["complete"])
        self.assertEqual(index.data["coverage"]["failed_files"], 1)
        self.assertTrue(index.search("rupture"))

    def test_pdf_page_provenance_with_optional_reader(self):
        (self.corpus / "paper.pdf").write_bytes(b"synthetic fixture")
        with patch.object(CorpusIndex, "_read", return_value=[(1, ["shell E = 3.2 GPa"]), (2, ["crack radius a = 5 mm"])]):
            index = self.index()
            passage = index.search("radius")[0]
            self.assertEqual(passage["page"], 2)
            self.assertIsNone(passage["line_start"])
            self.assertIsNone(passage["line_end"])


if __name__ == "__main__":
    unittest.main()
