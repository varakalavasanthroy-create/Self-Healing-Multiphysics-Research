"""Reproducible local literature retrieval with source-level provenance.

No LLM or vector service is required. BM25 operates on exact source passages;
optional pypdf extraction is explicitly reported when unavailable.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tokenize(text):
    return re.findall(r"[^\W_]+(?:[-'][^\W_]+)*", text.casefold(), re.UNICODE)


def materials_in(text):
    """Literal mentions only; mentions do not establish the tested system."""
    vocabulary = ("epoxy", "polymer", "concrete", "cement", "silicone", "polyurethane",
                  "urea-formaldehyde", "carbon fiber", "glass fiber", "DCPD", "PMMA")
    return [term for term in vocabulary if re.search(r"\b" + re.escape(term) + r"\b", text, re.I)]


class CorpusIndex:
    VERSION = 1

    def __init__(self, corpus_roots, inventory_path=None):
        if isinstance(corpus_roots, (str, Path)):
            corpus_roots = [corpus_roots]
        self.corpus_roots = [Path(p).resolve() for p in corpus_roots]
        self.inventory_path = Path(inventory_path).resolve() if inventory_path else None
        self.data = {"documents": [], "passages": [], "diagnostics": []}
        self.diagnostics = []
        self._verified_documents = {}

    def _identities(self):
        mapping = {}
        if self.inventory_path:
            with self.inventory_path.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    if row.get("Filename") and row.get("Doc_ID"):
                        mapping.setdefault(row["Filename"].casefold(), []).append(row["Doc_ID"])
        return mapping

    @staticmethod
    def _read(path):
        if path.suffix.casefold() != ".pdf":
            return [(None, path.read_text(encoding="utf-8-sig").splitlines())]
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF_UNSUPPORTED: install optional pypdf for PDF extraction") from exc
        reader = PdfReader(str(path))
        return [(number, (page.extract_text() or "").splitlines())
                for number, page in enumerate(reader.pages, 1)]

    @staticmethod
    def _chunks(lines, max_chars=1800, overlap_chars=240):
        # Character windows keep exact source substrings, including blank lines.
        # Prefer paragraph boundaries, but split long OCR lines without inventing
        # a newline inside them. Both halves retain the original line number.
        source = "\n".join(lines)
        position = 0
        while position < len(source):
            end = min(len(source), position + max_chars)
            if end < len(source):
                boundary = source.rfind("\n", position + max_chars // 2, end)
                if boundary >= 0:
                    end = boundary
            text = source[position:end]
            if text.strip():
                yield source.count("\n", 0, position) + 1, source.count("\n", 0, end - 1) + 1, text
            if end == len(source):
                break
            position = max(position + 1, end - overlap_chars)

    def build(self, index_path):
        aliases = self._identities()
        diagnostics, documents, passages, fingerprints, seen_paths = [], [], [], {}, set()
        scanned = 0
        for root in self.corpus_roots:
            if not root.exists():
                diagnostics.append({"source_path": str(root), "error": "CORPUS_ROOT_MISSING"})
                continue
            paths = [root] if root.is_file() else sorted(root.rglob("*"))
            for path in paths:
                if not path.is_file() or path.suffix.casefold() not in {".md", ".txt", ".pdf"}:
                    continue
                path = path.resolve()
                if path in seen_paths:
                    continue
                seen_paths.add(path)
                scanned += 1
                try:
                    checksum = sha256_file(path)
                    pages = self._read(path)
                    body = "\n".join("\n".join(lines) for _, lines in pages)
                    if not body.strip():
                        raise ValueError("EMPTY_EXTRACTION: scanned PDF may require OCR")
                    body_hash = hashlib.sha256(re.sub(r"\s+", " ", body).strip().encode()).hexdigest()
                    match = re.match(r"((?:F|D)\d+)[_ -](.+)", path.name, re.I)
                    local_alias = match[1].upper() if match else None
                    filename = match[2] if match else path.name
                    if filename.casefold().endswith(".pdf.md"):
                        filename = filename[:-3]
                    elif path.suffix.casefold() in {".md", ".txt"}:
                        filename = Path(filename).stem
                    canonical = aliases.get(filename.casefold(), [])
                    identity = canonical[0] if len(canonical) == 1 else "DOC-" + body_hash[:16]
                    doc_aliases = sorted(set(canonical + ([local_alias] if local_alias else [])))
                    if body_hash in fingerprints:
                        existing = fingerprints[body_hash]
                        existing["aliases"] = sorted(set(existing["aliases"] + doc_aliases))
                        existing["duplicate_sources"].append({"source_path": str(path), "source_sha256": checksum})
                        continue
                    titles = [re.sub(r"^#+\s*", "", line).strip() for line in body.splitlines()
                              if line.startswith("#") and len(line.strip()) > 12]
                    doc = {"Doc_ID": identity, "aliases": doc_aliases, "title": titles[0] if titles else path.name,
                           "source_path": str(path), "source_sha256": checksum, "body_sha256": body_hash,
                           "source_kind": "PDF_FULLTEXT" if path.suffix.casefold() == ".pdf" else "ARTICLE_TEXT_EXTRACTION",
                           "material_mentions": materials_in(body), "duplicate_sources": []}
                    fingerprints[body_hash] = doc
                    documents.append(doc)
                    for page, lines in pages:
                        for start, end, text in self._chunks(lines):
                            digest = hashlib.sha256(f"{body_hash}:{page}:{start}:{end}:{text}".encode()).hexdigest()[:24]
                            passages.append({"passage_id": "PASS-" + digest, "Doc_ID": identity,
                                             "source_path": str(path), "source_sha256": checksum,
                                             "line_start": start if page is None else None,
                                             "line_end": end if page is None else None, "page": page,
                                             "text": text, "material_mentions": materials_in(text)})
                except Exception as exc:
                    diagnostics.append({"source_path": str(path), "error": str(exc)})
        self.data = {"version": self.VERSION, "corpus_roots": [str(p) for p in self.corpus_roots],
                     "documents": documents, "passages": passages, "diagnostics": diagnostics,
                     "coverage": {"selected_files": scanned, "indexed_unique_documents": len(documents),
                                  "duplicate_files": sum(len(d["duplicate_sources"]) for d in documents),
                                  "failed_files": len([d for d in diagnostics if d["error"] != "CORPUS_ROOT_MISSING"]),
                                  "complete": bool(scanned and documents and not diagnostics)}}
        index_path = Path(index_path)
        # Never overwrite a source file, including when a caller selects .json
        # files indirectly in future versions.
        if index_path.resolve() in seen_paths:
            raise ValueError("Index output cannot overwrite a corpus source")
        index_path.parent.mkdir(parents=True, exist_ok=True)
        with index_path.open("x", encoding="utf-8") as handle:
            json.dump(self.data, handle, ensure_ascii=False, indent=2)
        self.diagnostics = diagnostics.copy()
        return {"status": "INDEXED" if documents else "EMPTY_CORPUS", "coverage": self.data["coverage"],
                "diagnostics": diagnostics, "index_path": str(index_path.resolve()), "passage_count": len(passages)}

    def load(self, index_path):
        data = json.loads(Path(index_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("version") != self.VERSION or not isinstance(data.get("passages"), list) or not isinstance(data.get("documents"), list):
            raise ValueError("Unsupported corpus index")
        required_doc_keys = {"Doc_ID", "source_path", "source_sha256", "body_sha256", "aliases", "duplicate_sources"}
        for doc in data["documents"]:
            if not isinstance(doc, dict) or not required_doc_keys <= doc.keys():
                raise ValueError("Malformed corpus document")
            if not all(isinstance(doc[key], str) for key in ("Doc_ID", "source_path", "source_sha256", "body_sha256")):
                raise ValueError("Malformed corpus document fields")
            if not isinstance(doc["aliases"], list) or not isinstance(doc["duplicate_sources"], list):
                raise ValueError("Malformed corpus aliases")
        self.data = data
        self.diagnostics = list(data.get("diagnostics", []))
        return self

    def search(self, query, top_k=5):
        if isinstance(top_k, bool) or not isinstance(top_k, int) or not 1 <= top_k <= 100:
            raise ValueError("top_k must be an integer from 1 to 100")
        if not isinstance(query, str) or not query.strip() or len(query) > 10000:
            raise ValueError("query must be nonempty text of at most 10000 characters")
        terms = set(tokenize(query))
        self.diagnostics = list(self.data.get("diagnostics", []))
        if not terms:
            return []
        fresh, verified_passages = {}, {}
        self._verified_documents = {}
        inventory = self._identities()
        for doc in self.data["documents"]:
            try:
                source_path = Path(doc["source_path"]).resolve()
                if not any(source_path == root or root in source_path.parents for root in self.corpus_roots):
                    raise ValueError("SOURCE_OUTSIDE_SELECTED_CORPUS")
                fresh[doc["source_path"]] = sha256_file(source_path) == doc["source_sha256"]
                if not fresh[doc["source_path"]]:
                    self.diagnostics.append({"source_path": doc["source_path"], "error": "STALE_SOURCE_HASH: rebuild index"})
                    continue
                pages = self._read(source_path)
                body = "\n".join("\n".join(lines) for _, lines in pages)
                body_hash = hashlib.sha256(re.sub(r"\s+", " ", body).strip().encode()).hexdigest()
                filename_match = re.match(r"((?:F|D)\d+)[_ -](.+)", source_path.name, re.I)
                filename = filename_match[2] if filename_match else source_path.name
                if filename.casefold().endswith(".pdf.md"):
                    filename = filename[:-3]
                elif source_path.suffix.casefold() in {".md", ".txt"}:
                    filename = Path(filename).stem
                canonical = inventory.get(filename.casefold(), [])
                expected_identity = canonical[0] if len(canonical) == 1 else "DOC-" + body_hash[:16]
                if doc["body_sha256"] != body_hash or doc["Doc_ID"] != expected_identity:
                    raise ValueError("INDEX_DOCUMENT_IDENTITY_TAMPERED")
                titles = [re.sub(r"^#+\s*", "", line).strip() for line in body.splitlines()
                          if line.startswith("#") and len(line.strip()) > 12]
                clean_aliases = canonical + ([filename_match[1].upper()] if filename_match else [])
                for duplicate in doc["duplicate_sources"]:
                    try:
                        duplicate_path = Path(duplicate["source_path"]).resolve()
                        if not any(duplicate_path == root or root in duplicate_path.parents for root in self.corpus_roots):
                            continue
                        if sha256_file(duplicate_path) != duplicate["source_sha256"]:
                            continue
                        duplicate_body = "\n".join("\n".join(lines) for _, lines in self._read(duplicate_path))
                        duplicate_hash = hashlib.sha256(re.sub(r"\s+", " ", duplicate_body).strip().encode()).hexdigest()
                        if duplicate_hash != body_hash:
                            continue
                        duplicate_match = re.match(r"((?:F|D)\d+)[_ -](.+)", duplicate_path.name, re.I)
                        duplicate_filename = duplicate_match[2] if duplicate_match else duplicate_path.name
                        if duplicate_filename.casefold().endswith(".pdf.md"):
                            duplicate_filename = duplicate_filename[:-3]
                        elif duplicate_path.suffix.casefold() in {".md", ".txt"}:
                            duplicate_filename = Path(duplicate_filename).stem
                        clean_aliases.extend(inventory.get(duplicate_filename.casefold(), []))
                        if duplicate_match:
                            clean_aliases.append(duplicate_match[1].upper())
                    except (KeyError, TypeError, OSError, RuntimeError):
                        continue
                self._verified_documents[doc["Doc_ID"]] = {
                    **doc, "title": titles[0] if titles else source_path.name,
                    "aliases": sorted(set(clean_aliases)), "material_mentions": materials_in(body),
                    "source_kind": "PDF_FULLTEXT" if source_path.suffix.casefold() == ".pdf" else "ARTICLE_TEXT_EXTRACTION"}
                for page, lines in pages:
                    for start, end, text in self._chunks(lines):
                        digest = hashlib.sha256(f"{body_hash}:{page}:{start}:{end}:{text}".encode()).hexdigest()[:24]
                        passage_id = "PASS-" + digest
                        verified_passages[(doc["source_path"], passage_id)] = {
                            "passage_id": passage_id, "Doc_ID": doc["Doc_ID"],
                            "source_path": doc["source_path"], "source_sha256": doc["source_sha256"],
                            "line_start": start if page is None else None,
                            "line_end": end if page is None else None, "page": page,
                            "text": text, "material_mentions": materials_in(text)}
            except (OSError, ValueError, KeyError, RuntimeError) as exc:
                fresh[doc["source_path"]] = False
                self.diagnostics.append({"source_path": doc["source_path"], "error": "SOURCE_UNAVAILABLE: " + str(exc)})
        passages = []
        seen = set()
        for passage in self.data["passages"]:
            if not isinstance(passage, dict):
                self.diagnostics.append({"error": "MALFORMED_INDEX_PASSAGE"})
                continue
            key = (passage.get("source_path"), passage.get("passage_id"))
            actual = verified_passages.get(key) if fresh.get(key[0], False) else None
            if actual is None or any(passage.get(field) != value for field, value in actual.items()):
                self.diagnostics.append({"passage_id": passage.get("passage_id"), "error": "INDEX_PASSAGE_NOT_SOURCE_GROUNDED"})
                continue
            if key not in seen:
                seen.add(key)
                passages.append(actual)
        if not passages:
            return []
        counts = [Counter(tokenize(p["text"])) for p in passages]
        lengths = [sum(c.values()) for c in counts]
        average = sum(lengths) / max(len(lengths), 1) or 1
        frequencies = {term: sum(term in c for c in counts) for term in terms}
        scored = []
        for passage, count, length in zip(passages, counts, lengths):
            score = sum(math.log(1 + (len(passages) - frequencies[t] + .5) / (frequencies[t] + .5))
                        * count[t] * 2.5 / (count[t] + 1.5 * (.25 + .75 * length / average))
                        for t in terms if count[t])
            if score > 0:
                scored.append({**passage, "score": round(score, 8)})
        return sorted(scored, key=lambda p: (-p["score"], p["passage_id"]))[:top_k]

    def documents(self):
        return dict(self._verified_documents)


def citation_for(passage, quote=None):
    quote = quote or passage["text"]
    citation = {key: passage.get(key) for key in ("passage_id", "Doc_ID", "source_path", "source_sha256",
                                                "line_start", "line_end", "page")} | {"quote": quote}
    if passage.get("page") is None and quote in passage["text"]:
        offset = passage["text"].find(quote)
        citation["line_start"] = passage["line_start"] + passage["text"].count("\n", 0, offset)
        citation["line_end"] = citation["line_start"] + quote.count("\n")
    return citation


def validate_citation(record, passages):
    """Reject invented source identity, quote, or span; never repair an LLM citation."""
    by_id = {p["passage_id"]: p for p in passages}
    passage = by_id.get(record.get("passage_id"))
    if passage is None:
        return "UNKNOWN_PASSAGE_ID"
    quote = record.get("quote")
    if not isinstance(quote, str) or not quote.strip() or quote not in passage["text"]:
        return "QUOTE_NOT_IN_PASSAGE"
    actual = citation_for(passage, quote)
    for key in ("Doc_ID", "source_path", "source_sha256", "line_start", "line_end", "page"):
        if key in record and record[key] != actual.get(key):
            return "CITATION_FIELD_MISMATCH:" + key
    return None
