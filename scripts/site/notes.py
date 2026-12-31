"""Read and pair the research notes used by both language routes."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import yaml

LANGS = ("en", "zh-CN")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


@dataclass(frozen=True)
class Doc:
    slug: str
    language: str
    title: str
    summary: str
    date: date
    path: Path
    body: str


def _load(path: Path, lang: str) -> Doc:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise ValueError(f"{path}: invalid YAML") from e
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: invalid front matter")
    title, summary, d = meta.get("title"), meta.get("summary"), meta.get("date")
    if not all(isinstance(x, str) and x.strip() for x in (title, summary)):
        raise ValueError(f"{path}: title/summary required")
    if not isinstance(d, date) or isinstance(d, datetime):
        raise ValueError(f"{path}: date required")
    slug = path.stem
    if (
        meta.get("language") != lang
        or meta.get("slug") != slug
        or not SLUG.fullmatch(slug)
    ):
        raise ValueError(f"{path}: language/slug mismatch")
    body = text[m.end() :]
    # Repository navigation is replaced by the language selector on the site.
    body = re.sub(
        r"^(?:English · \[简体中文\]\([^)]+\)|"
        r"\[English\]\([^)]+\) · 简体中文参考译文；如有差异，以英文为准。)$",
        "",
        body,
        count=1,
        flags=re.M,
    )
    return Doc(slug, lang, title.strip(), summary.strip(), d, path, body)


def collect_notes(root: Path) -> dict[str, dict[str, Doc]]:
    pairs: dict[str, dict[str, Doc]] = {}
    for lang, directory in (("en", "research"), ("zh-CN", "zh-CN/research")):
        for path in sorted((root / directory).glob("*.md")):
            if path.name == "README.md":
                continue
            note = _load(path, lang)
            pairs.setdefault(note.slug, {})[lang] = note
    if not pairs:
        raise ValueError("no research notes")
    for slug, pair in pairs.items():
        if set(pair) != set(LANGS):
            raise ValueError(f"missing translation for {slug}")
    return pairs
