"""Zero-dependency SQLite FTS5 / BM25 retriever for curated NYC DEP policy corpus."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from ._bm25_fallback import ChunkRecord, score_bm25_fallback

try:
    import sqlite3
except ImportError:  # Cloud Run minimal python313 base image omits libsqlite3.so.0
    sqlite3 = None  # type: ignore[assignment]

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT_DIR / "corpus" / "manifest.yaml"
DEFAULT_SOURCES_DIR = ROOT_DIR / "corpus" / "sources"

_HEADING_RE = re.compile(r"^##\s+(.+?)(?:\s*\{#([a-z0-9_-]+)\})?\s*$")
_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")
_STOPWORDS = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "what",
        "when",
        "where",
        "how",
        "does",
        "can",
        "are",
        "was",
        "were",
        "will",
        "have",
        "has",
        "about",
        "into",
        "your",
        "our",
        "you",
    }
)


@dataclass(frozen=True)
class RetrievedPassage:
    citation_id: str
    doc_id: str
    section: str
    title: str
    url: str
    verified_date: str
    bureau: str
    topics: tuple[str, ...]
    text: str
    score: float


def _slugify(heading: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
    return slug or "overview"


def _split_markdown_sections(markdown_text: str) -> list[tuple[str, str, str]]:
    """Split markdown on level-2 headings into (anchor, heading_title, body_text)."""
    sections: list[tuple[str, str, str]] = []
    cur_anchor = "overview"
    cur_heading = "Overview"
    buf: list[str] = []

    for line in markdown_text.splitlines():
        if line.startswith("# "):
            continue
        match = _HEADING_RE.match(line)
        if match:
            body = "\n".join(buf).strip()
            if body:
                sections.append((cur_anchor, cur_heading, body))
            cur_heading = match.group(1).strip()
            cur_anchor = match.group(2) or _slugify(cur_heading)
            buf = []
        else:
            buf.append(line)

    tail = "\n".join(buf).strip()
    if tail:
        sections.append((cur_anchor, cur_heading, tail))
    return sections


class CorpusRetriever:
    """In-memory SQLite FTS5 BM25 retriever over corpus/manifest.yaml + corpus/sources/*.md."""

    def __init__(
        self,
        manifest_path: Path | None = None,
        sources_dir: Path | None = None,
    ) -> None:
        self._manifest_path = manifest_path or DEFAULT_MANIFEST
        self._sources_dir = sources_dir or DEFAULT_SOURCES_DIR
        self._conn: Any = (
            sqlite3.connect(":memory:", check_same_thread=False) if sqlite3 is not None else None
        )
        self._fallback_chunks: list[ChunkRecord] = []
        self.manifest_version = "2026.12"
        self.corpus_last_verified = "2026-12-30"
        self.doc_count = 0
        self.chunk_count = 0
        self._build_index()

    def _build_index(self) -> None:
        cur: Any = None
        if self._conn is not None:
            cur = self._conn.cursor()
            cur.execute(
                """
                CREATE TABLE chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    citation_id TEXT NOT NULL,
                    doc_id TEXT NOT NULL,
                    section TEXT NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    verified_date TEXT NOT NULL,
                    bureau TEXT NOT NULL,
                    topics TEXT NOT NULL,
                    body TEXT NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE VIRTUAL TABLE chunks_fts USING fts5(
                    title,
                    topics,
                    body,
                    content='chunks',
                    content_rowid='id',
                    tokenize='porter unicode61'
                )
                """
            )

        manifest_raw: dict[str, Any] = yaml.safe_load(
            self._manifest_path.read_text(encoding="utf-8")
        )
        self.manifest_version = str(manifest_raw.get("version") or self.manifest_version)
        sources: list[dict[str, Any]] = manifest_raw.get("sources") or []
        verified_dates: list[str] = []

        for src in sources:
            doc_id = str(src["doc_id"])
            md_path = self._sources_dir / f"{doc_id}.md"
            if not md_path.exists():
                continue
            self.doc_count += 1
            vdate = str(src.get("last_verified") or "2026-12-30")
            verified_dates.append(vdate)
            topics_tuple = tuple(str(t) for t in (src.get("topics") or []))
            topics_str = " ".join(topics_tuple)
            bureau = str(src.get("bureau") or "NYC DEP")
            url = str(src["url"])
            md_text = md_path.read_text(encoding="utf-8")
            for anchor, heading, body in _split_markdown_sections(md_text):
                citation_id = f"DOC:{doc_id}#{anchor}"
                full_title = f"{src['title']} — {heading}"
                if cur is not None:
                    cur.execute(
                        """
                        INSERT INTO chunks (
                            citation_id, doc_id, section, title, url,
                            verified_date, bureau, topics, body
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            citation_id,
                            doc_id,
                            anchor,
                            full_title,
                            url,
                            vdate,
                            bureau,
                            topics_str,
                            body,
                        ),
                    )
                    rowid = cur.lastrowid
                    cur.execute(
                        "INSERT INTO chunks_fts(rowid, title, topics, body) VALUES (?, ?, ?, ?)",
                        (rowid, full_title, topics_str, body),
                    )
                else:
                    self._fallback_chunks.append(
                        ChunkRecord(
                            citation_id=citation_id,
                            doc_id=doc_id,
                            section=anchor,
                            title=full_title,
                            url=url,
                            verified_date=vdate,
                            bureau=bureau,
                            topics=topics_tuple,
                            body=body,
                        )
                    )
                self.chunk_count += 1

        if verified_dates:
            self.corpus_last_verified = max(verified_dates)
        if self._conn is not None:
            self._conn.commit()

    def _tokenize_query(self, query: str) -> list[str]:
        tokens = [
            tok.lower()
            for tok in _TOKEN_RE.findall(query)
            if len(tok) >= 2 and tok.lower() not in _STOPWORDS
        ]
        return list(dict.fromkeys(tokens))[:14]

    def _build_fts_query(self, query: str) -> str:
        return " OR ".join(self._tokenize_query(query))

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievedPassage]:
        """Retrieve top-k curated DEP passages ranked via SQLite FTS5 or pure-Python BM25."""
        tokens = self._tokenize_query(query)
        if not tokens:
            return []
        if self._conn is None:
            return [
                RetrievedPassage(
                    citation_id=ch.citation_id,
                    doc_id=ch.doc_id,
                    section=ch.section,
                    title=ch.title,
                    url=ch.url,
                    verified_date=ch.verified_date,
                    bureau=ch.bureau,
                    topics=ch.topics,
                    text=ch.body,
                    score=score,
                )
                for ch, score in score_bm25_fallback(tokens, self._fallback_chunks, top_k=top_k)
            ]

        fts_query = " OR ".join(tokens)
        rows = self._conn.execute(
            """
            SELECT
                c.citation_id, c.doc_id, c.section, c.title, c.url,
                c.verified_date, c.bureau, c.topics, c.body,
                bm25(chunks_fts, 2.0, 2.5, 1.0) AS rank_score
            FROM chunks_fts
            JOIN chunks c ON c.id = chunks_fts.rowid
            WHERE chunks_fts MATCH ?
            ORDER BY rank_score ASC
            LIMIT ?
            """,
            (fts_query, top_k),
        ).fetchall()

        results: list[RetrievedPassage] = []
        for row in rows:
            raw_bm25 = abs(float(row[9]))
            calibrated = round(min(1.0, raw_bm25 / (raw_bm25 + 2.0)), 4)
            results.append(
                RetrievedPassage(
                    citation_id=str(row[0]),
                    doc_id=str(row[1]),
                    section=str(row[2]),
                    title=str(row[3]),
                    url=str(row[4]),
                    verified_date=str(row[5]),
                    bureau=str(row[6]),
                    topics=tuple(str(row[7]).split()),
                    text=str(row[8]),
                    score=calibrated,
                )
            )
        return results
