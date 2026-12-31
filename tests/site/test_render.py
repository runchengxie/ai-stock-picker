from scripts.site.render import render_markdown


def test_links_and_anchors():
    html = render_markdown(
        "# Hello 世界？\n\n## Hello 世界？\n\n"
        "[note](a.md?q=1#top) [source](https://example.org/a.md)",
        lambda path: "/base/" + path.removesuffix(".md") + "/",
    )
    assert 'id="hello-世界"' in html
    assert 'id="hello-世界-1"' in html
    assert 'href="/base/a/?q=1#top"' in html
    assert 'href="https://example.org/a.md"' in html


def test_only_safe_disclosures_and_markdown_are_rendered():
    block = "<details>\n<summary>A & B</summary>\n\n**body**\n\n</details>\n"
    html = render_markdown("<script>test</script>\n\n" + block * 2, str)
    assert "<script>" not in html
    assert html.count("<details>") == 2
    assert "<summary>A &amp; B</summary>" in html
    assert "<strong>body</strong>" in html


def test_tables_smartquotes_and_raw_html_are_escaped() -> None:
    text = (
        "| Name | Note |\n"
        "| --- | --- |\n"
        '| Alice | "hi" |\n'
        "\n"
        '<div onclick="x">block</div>\n'
    )
    html = str(render_markdown(text, lambda path: path))

    assert "<table>" in html
    assert "<td>Alice</td>" in html
    assert "“hi”" in html
    assert "&lt;div onclick=“x”&gt;block&lt;/div&gt;" in html
    assert "<div" not in html


def test_relative_markdown_links_use_resolve_and_keep_query_fragment() -> None:
    calls: list[str] = []

    def resolve(path: str) -> str:
        calls.append(path)
        return path.removeprefix("./").removesuffix(".md") + ".html"

    text = (
        "[a](guide.md?x=1#sec) "
        "[b](./sub/b.md#top) "
        "[c](data.md?raw=1) "
        "[d](/root.md) "
        "[e](https://example.com/page.md) "
        "[f](diagram.png) "
        "[g](#local)"
    )
    html = str(render_markdown(text, resolve))

    assert 'href="guide.html?x=1#sec"' in html
    assert 'href="sub/b.html#top"' in html
    assert 'href="data.html?raw=1"' in html
    assert 'href="/root.md"' in html
    assert 'href="https://example.com/page.md"' in html
    assert 'href="diagram.png"' in html
    assert 'href="#local"' in html
    assert calls == ["guide.md", "./sub/b.md", "data.md"]


def test_heading_ids_follow_github_slugging_and_dedupe() -> None:
    text = (
        "# Hello, World!\n\n"
        "## 你好，世界！\n\n"
        "## Hello World\n\n"
        "## Hello World\n\n"
        "### foo\n"
        "### foo-1\n"
        "### foo\n"
        "### Use `pytest` **now**\n"
    )
    html = str(render_markdown(text, lambda path: path))

    assert 'id="hello-world"' in html
    assert 'id="你好世界"' in html
    assert 'id="hello-world-1"' in html
    assert 'id="hello-world-2"' in html
    assert 'id="foo"' in html
    assert 'id="foo-1"' in html
    assert 'id="foo-2"' in html
    assert 'id="use-pytest-now"' in html


def test_details_fence_can_contain_closing_tag() -> None:
    text = (
        "<details>\n"
        "<summary>Code</summary>\n"
        "```html\n"
        "</details>\n"
        "```\n"
        "after\n"
        "</details>\n"
    )
    html = str(render_markdown(text, lambda path: path))

    assert html.count("<details>") == 1
    assert "&lt;/details&gt;" in html
    assert "<p>after</p>" in html
    assert html.rstrip().endswith("</details>")


def test_unclosed_details_is_escaped() -> None:
    text = "<details>\n<summary>x</summary>\nbody\n"
    html = str(render_markdown(text, lambda path: path))

    assert "<details>" not in html
    assert "&lt;details&gt;" in html
    assert "&lt;summary&gt;x&lt;/summary&gt;" in html
