from datetime import date

import pytest
import yaml

from scripts.site.generate import DOCS, resolve_document
from scripts.site.notes import collect_notes


def write(root, lang, name, **over):
    meta = {
        "title": "T",
        "summary": "S",
        "date": date(2024, 1, 2),
        "language": lang,
        "slug": name,
        **over,
    }
    p = root / ("" if lang == "en" else lang) / "research" / f"{name}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\n" + yaml.safe_dump(meta) + "---\nbody", encoding="utf-8")
    return p


def test_collects_pairs_sorted_and_ignores_readme(tmp_path):
    for lang in ("en", "zh-CN"):
        write(tmp_path, lang, "b-doc")
        write(tmp_path, lang, "a-doc")
    (tmp_path / "research/README.md").write_text("ignored", encoding="utf-8")
    notes = collect_notes(tmp_path)
    assert list(notes) == ["a-doc", "b-doc"]
    assert list(notes["a-doc"]) == ["en", "zh-CN"]


def test_requires_both_languages(tmp_path):
    write(tmp_path, "en", "lonely")
    with pytest.raises(ValueError, match="missing translation"):
        collect_notes(tmp_path)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", ""),
        ("summary", " "),
        ("date", "invalid"),
        ("language", "fr"),
        ("slug", "Bad_Slug"),
        ("slug", "duplicate"),
    ],
)
def test_rejects_invalid_metadata(tmp_path, field, value):
    for lang in ("en", "zh-CN"):
        write(tmp_path, lang, "duplicate")
    write(tmp_path, "en", "bad-doc", **{field: value})
    write(tmp_path, "zh-CN", "bad-doc")
    with pytest.raises(ValueError):
        collect_notes(tmp_path)


def test_resolve_document():
    source = DOCS / "research/daily.md"
    assert resolve_document(source, "models.md") == "/ai-stock-picker/research/models/"
    assert resolve_document(source, "../usage.md").endswith("/blob/main/docs/usage.md")
    with pytest.raises(ValueError):
        resolve_document(source, "../../private.md")
