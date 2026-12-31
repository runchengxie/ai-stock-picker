"""Build a self-contained copy of the public research site."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .build import ROOT, parse_snapshot
from .notes import collect_notes
from .render import render_markdown

BASE = "/ai-stock-picker/"
DOCS = ROOT / "docs"
SOURCE = "https://github.com/runchengxie/ai-stock-picker/blob/main/docs/"


def resolve_document(source: Path, link: str) -> str:
    relative = (source.parent / link).resolve().relative_to(DOCS).as_posix()
    if re.fullmatch(r"(zh-CN/)?research/[a-z0-9-]+\.md", relative):
        return BASE + relative.removesuffix(".md") + "/"
    return SOURCE + relative


def write_page(output: Path, route: str, html: str) -> None:
    folder = output / route
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html, encoding="utf-8")


def generate(snapshot: Path, output: Path) -> None:
    output = output.resolve()
    if output == ROOT or ROOT in output.parents:
        raise ValueError("build outside the checkout")
    raw = snapshot.read_bytes()
    pin = json.loads((ROOT / "site/research-source.json").read_bytes())
    data = parse_snapshot(raw, pin["sha256"])
    notes = collect_notes(DOCS)
    templates = Environment(
        loader=FileSystemLoader(ROOT / "src/templates"),
        undefined=StrictUndefined,
        autoescape=True,
    )
    page = templates.get_template("note.html")
    catalogs = {
        lang: json.loads((ROOT / f"public/locales/{lang}.json").read_bytes())
        for lang in ("en", "zh-CN")
    }
    home = templates.get_template("index.html").render(
        base=BASE, snapshot=data, notes=notes, cat=catalogs["en"]
    )
    output.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ROOT / "public", output, dirs_exist_ok=True)
    (output / "data").mkdir()
    (output / "data/research.json").write_bytes(raw)
    write_page(output, "", home)
    for slug, pair in notes.items():
        for lang, note in pair.items():
            prefix = "zh-CN/" if lang == "zh-CN" else ""
            route = f"{prefix}research/{slug}/"
            content = render_markdown(
                note.body, lambda link, path=note.path: resolve_document(path, link)
            )
            html = page.render(
                base=BASE,
                lang=lang,
                slug=slug,
                title=note.title,
                summary=note.summary,
                date=note.date,
                cat=catalogs["en"] | catalogs[lang],
                body=content,
            )
            write_page(output, route, html)
            # Legacy Markdown language links were resolved relative to the page.
            old = "research/zh-CN/research" if prefix else "zh-CN/research"
            redirect = f'<meta http-equiv="refresh" content="0;url={BASE}{route}">'
            write_page(output, f"{old}/{slug}.md", redirect)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outDir", required=True, type=Path)
    args = parser.parse_args()
    generate(Path(os.environ["AIPICK_RESEARCH_SNAPSHOT"]), args.outDir)
