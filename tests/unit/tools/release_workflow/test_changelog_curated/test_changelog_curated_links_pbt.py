"""Properties of the working-link scan over arbitrary Markdown-like text.

Step 9 of v0.14.0 changelog-management (design "Curated archive links"). The
scan (`curated_links`) is pure and its input domain large, so two properties
hold for any text of link, code, fence, escape, list, quote, HTML and
reference characters:

- The scan lists links whose lines lie within the file, or fails naming a
  fenced block left open.
- The same text inside a tilde fence renders no link.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.curated_links import working_links
from tools.release_workflow.changelog.text import ChangelogError, split_lines

_ROOT = "CHANGELOG.md"
_ALPHABET = "[]()<>!`\\#: \t\n\"'ab/.%-*&;=1"


@settings(max_examples=25)
@given(st.text(alphabet=_ALPHABET + "~", max_size=80))
def test_the_scan_lists_links_within_the_file_or_names_an_open_fence(text: str) -> None:
    """Every link's line is a line of the file; the only failure is a fence left open."""
    content = text.encode()
    failure = ""
    try:
        links = working_links(_ROOT, content)
    except ChangelogError as error:
        failure, links = str(error), ()
    assert not failure or "a fenced code block opens here and never closes" in failure
    assert all(1 <= link.line <= len(split_lines(content)) for link in links)


@settings(max_examples=25)
@given(st.text(alphabet=_ALPHABET, max_size=80))
def test_text_inside_a_tilde_fence_renders_no_link(text: str) -> None:
    """Without a tilde, nothing inside can close the fence: no line is scanned for links."""
    assert working_links(_ROOT, f"~~~~\n{text}\n~~~~\n".encode()) == ()


# eof
