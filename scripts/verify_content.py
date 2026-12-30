"""Validate public content hashes and documentation hygiene invariants."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
DOCS = ROOT / "docs"
MANIFEST = json.loads((CONTENT / "manifest.json").read_text(encoding="utf-8"))
DOCS_MANIFEST = json.loads((DOCS / "manifest.json").read_text(encoding="utf-8"))

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FORBIDDEN_PATTERNS = (
    (re.compile(r"diceframe\.com/(?:en/)?docs\?doc="), "legacy ?doc= website link"),
    (re.compile(r"(?:\]\([^)]*|https?://\S*)docs/internal/"), "link to private docs/internal/"),
)


def verify_content_file(path: object, expected: object) -> None:
    if not isinstance(path, str) or not isinstance(expected, str):
        raise ValueError("manifest requires a content path and SHA-256")
    target = (CONTENT / path).resolve()
    if CONTENT not in target.parents or not target.is_file():
        raise ValueError(f"invalid content path: {path}")
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")


def verify_public_content() -> None:
    for entry in MANIFEST.get("announcements", {}).values():
        if isinstance(entry, dict):
            verify_content_file(entry.get("path"), entry.get("sha256"))
        else:
            raise ValueError("invalid announcement manifest entry")

    documents = MANIFEST.get("documents")
    if not isinstance(documents, dict):
        raise ValueError("manifest requires legal documents")

    for document_name in ("terms", "privacy"):
        document = documents.get(document_name)
        if not isinstance(document, dict):
            raise ValueError(f"invalid legal document manifest entry: {document_name}")
        version = document.get("version")
        languages = document.get("languages")
        if not isinstance(version, str) or not version or not isinstance(languages, dict):
            raise ValueError(f"invalid legal document metadata: {document_name}")
        for language in ("zh", "en"):
            localized = languages.get(language)
            if not isinstance(localized, dict):
                raise ValueError("invalid legal language manifest entry")
            expected_path = f"legal/{document_name}/{version}/{language}.md"
            if localized.get("path") != expected_path:
                raise ValueError(f"legal path does not match version: {expected_path}")
            verify_content_file(localized.get("path"), localized.get("sha256"))


def verify_docs_hygiene() -> None:
    if DOCS_MANIFEST.get("schema_version") != 1:
        raise ValueError("docs/manifest.json schema_version must be 1")

    entries = DOCS_MANIFEST.get("documents")
    if not isinstance(entries, list) or not entries:
        raise ValueError("docs/manifest.json must list public documents")

    manifest_files: set[str] = set()
    seen_ids: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("each docs/manifest.json entry must be an object")
        doc_id = entry.get("id")
        filename = entry.get("file")
        if not isinstance(doc_id, str) or not doc_id or doc_id in seen_ids:
            raise ValueError(f"invalid or duplicate doc id in docs/manifest.json: {doc_id!r}")
        if not isinstance(filename, str) or not filename.endswith(".md") or "/" in filename:
            raise ValueError(f"invalid doc filename in docs/manifest.json: {filename!r}")
        seen_ids.add(doc_id)
        manifest_files.add(filename)

    zh_files = {p.name for p in (DOCS / "zh").glob("*.md")}
    en_files = {p.name for p in (DOCS / "en").glob("*.md")}
    if zh_files != en_files:
        only_zh = sorted(zh_files - en_files)
        only_en = sorted(en_files - zh_files)
        raise ValueError(f"docs/zh and docs/en mismatch: only_zh={only_zh}, only_en={only_en}")

    if zh_files != manifest_files:
        unlisted = sorted(zh_files - manifest_files)
        missing = sorted(manifest_files - zh_files)
        raise ValueError(f"docs/manifest.json out of sync: unlisted={unlisted}, missing={missing}")

    docs_readme = (DOCS / "README.md").read_text(encoding="utf-8")
    for filename in sorted(manifest_files):
        if f"zh/{filename}" not in docs_readme or f"en/{filename}" not in docs_readme:
            raise ValueError(f"docs/README.md missing bilingual entry for {filename}")

    md_files = [ROOT / "README.md", DOCS / "README.md", *(DOCS / "zh").glob("*.md"), *(DOCS / "en").glob("*.md")]
    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        rel_path = md_path.relative_to(ROOT).as_posix()
        for pattern, label in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                raise ValueError(f"{rel_path} contains forbidden pattern ({label})")
        for match in LINK_RE.finditer(text):
            href = match.group(1).strip().split()[0]
            if href.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target_part = href.split("#", 1)[0].split("?", 1)[0]
            if not target_part:
                continue
            resolved = (md_path.parent / target_part).resolve()
            if not resolved.exists():
                raise ValueError(f"broken relative link in {rel_path}: {href}")


if __name__ == "__main__":
    verify_public_content()
    verify_docs_hygiene()
    print("OK: public content hashes and docs hygiene verified.")
