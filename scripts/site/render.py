"""Render research Markdown with explicit support for source disclosures."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from html import escape
from urllib.parse import urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token
from markupsafe import Markup


def _github_slug(text: str) -> str:
    """Create a GitHub-style heading slug that keeps CJK letters."""
    chars: list[str] = []
    for char in text.lower():
        if char == " ":
            chars.append("-")
        elif char in "-_":
            chars.append(char)
        else:
            category = unicodedata.category(char)
            if category[0] in {"L", "N", "M"}:
                chars.append(char)
    return "".join(chars)


class _Slugger:
    """Generate unique heading ids using GitHub's collision algorithm."""

    __slots__ = ("_seen",)

    def __init__(self) -> None:
        self._seen: dict[str, int] = {}

    def slug(self, text: str) -> str:
        base = _github_slug(text)
        slug = base
        while slug in self._seen:
            self._seen[base] += 1
            slug = f"{base}-{self._seen[base]}"
        self._seen[slug] = 0
        return slug


def _inline_text(tokens: list[Token] | None) -> str:
    if not tokens:
        return ""
    parts: list[str] = []
    for token in tokens:
        if token.type == "image":
            if token.children:
                parts.append(_inline_text(token.children))
            else:
                parts.append(token.content)
        elif token.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
        elif token.children:
            parts.append(_inline_text(token.children))
        elif token.type in {"text", "code_inline", "text_special"}:
            parts.append(token.content)
    return "".join(parts)


DISCLOSURE = re.compile(
    r"^<details>\s*\n<summary>([^<>\n]+)</summary>\s*\n"
    r"(.*?)^</details>[ \t]*$",
    re.M | re.S,
)


def rewrite_link(href: str, resolve: Callable[[str], str]) -> str:
    url = urlsplit(href)
    if (
        url.scheme
        or url.netloc
        or url.path.startswith("/")
        or not url.path.endswith(".md")
    ):
        return href
    return url._replace(path=resolve(url.path)).geturl()


def render_markdown(text: str, resolve: Callable[[str], str]) -> Markup:
    md = MarkdownIt("commonmark", {"html": False, "typographer": True})
    md.enable(["table", "smartquotes"])
    slugger = _Slugger()

    def render_part(src: str) -> str:
        tokens = md.parse(src)
        for i, token in enumerate(tokens):
            if token.type == "heading_open":
                title = _inline_text(tokens[i + 1].children)
                token.attrSet("id", slugger.slug(title))
            for child in token.children or ():
                if child.type == "link_open":
                    href = child.attrGet("href")
                    if href:
                        child.attrSet("href", rewrite_link(str(href), resolve))
        return md.renderer.render(tokens, md.options, {})

    # A closing tag inside a fenced Markdown example is literal text.
    lines = text.splitlines(keepends=True)
    for token in md.parse(text):
        if token.type == "fence" and token.map:
            for line in range(*token.map):
                lines[line] = lines[line].replace("<", " ")
    chunks = []
    offset = 0
    for match in DISCLOSURE.finditer("".join(lines)):
        chunks.append(render_part(text[offset : match.start()]))
        chunks.append(f"<details><summary>{escape(match[1])}</summary>")
        chunks.append(render_part(text[match.start(2) : match.end(2)]))
        chunks.append("</details>")
        offset = match.end()
    chunks.append(render_part(text[offset:]))
    return Markup("".join(chunks))
