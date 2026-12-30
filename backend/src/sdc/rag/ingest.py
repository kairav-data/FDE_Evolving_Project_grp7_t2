"""Load SOP / policy Markdown and split into section-level chunks with citation metadata.

Increment 2.3: upload ``data/sops`` + ``data/policies`` to S3 and index them in a Bedrock
Knowledge Base. This module is the local equivalent and also produces the chunk metadata you
may want to attach as KB metadata files.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

FRONT_MATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$", re.MULTILINE)


@dataclass
class Chunk:
    doc_id: str
    title: str
    section: str
    source: str
    text: str
    metadata: dict


def parse_front_matter(text: str) -> tuple[dict, str]:
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[m.end() :]


def chunk_markdown(text: str, source: str) -> list[Chunk]:
    meta, body = parse_front_matter(text)
    doc_id = meta.get("doc_id", Path(source).stem)
    title = meta.get("title", doc_id)
    headings = list(HEADING_RE.finditer(body))
    chunks: list[Chunk] = []
    if not headings:
        return [Chunk(doc_id, title, "", source, body.strip(), meta)]
    for i, h in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(body)
        section_text = body[h.end() : end].strip()
        if not section_text:
            continue
        chunks.append(Chunk(doc_id, title, h.group(2).strip(), source, section_text, meta))
    return chunks


def load_corpus(*dirs: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for d in dirs:
        for path in sorted(Path(d).glob("*.md")):
            chunks.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.name))
    return chunks
