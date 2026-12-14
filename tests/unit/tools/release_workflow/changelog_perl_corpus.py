r"""Record Perl's results for the fix-rule corpus with the real Perl, outside pytest.

Step 5 of v0.14.0 changelog-management (design "Parity with dev_workflow on
frozen inputs", the differential corpus paragraph; design decision Q19;
requirement Q16 and Q18). Started by hand and never imported by a test, from
the project root, with Git for Windows' `perl` on `PATH`:

    python -m tests.unit.tools.release_workflow.changelog_perl_corpus
        --output tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json

Each case is a legacy `.changelog.fixes` text after `# PERL_CODE` and an
input. The recorder runs the legacy runner's statement on it,
`$content =~ s/$pattern/$replacement/gee` for each rule in order, with
`use strict` and `use warnings` as `update-changelog.fixes.tpl.pl` has them
and both handles in binary mode, in a temporary directory deleted at the
end, and records the bytes Perl prints. Three kinds of case:

- `equivalence`: patterns covering every construct of the accepted subset,
  with non-ASCII literals next to quantified groups, zero-width matches,
  captures and each flag, over inputs holding non-ASCII text, and the
  synthetic constructs of the 32-rule consumer (names starting with
  `consumer-`), all with `$N` replacements. The converted rules must give
  Perl's bytes exactly.
- `backreference`: the intended difference of design decision Q20, a
  matching rule whose replacement uses `\1`, where Perl wrote U+0001 and the
  converted rule writes the captured text.
- `built-in`: the three rules of the Perl template, which the Python
  built-ins must reproduce.

The recorder also runs the Python side and prints, per case, whether it
matches, so a divergence shows at recording time. The JSON holds the cases,
Perl's version, the local recording time and the LF-normalized SHA-256 of
`rules.py` and `legacy_rules.py`; its replay test refuses a record whose
digests differ from the current sources. It holds no path, user name or host
name.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.changelog_support import (
    CORPUS_SOURCES,
    source_digest,
)
from tools.release_workflow.changelog.legacy_rules import convert
from tools.release_workflow.changelog.rules import BUILT_IN_RULES, apply, read_rules
from tools.release_workflow.changelog.text import ChangelogError

if TYPE_CHECKING:
    from collections.abc import Sequence

_ROOT = Path(__file__).resolve().parents[4]
_RUNNER = """use strict;
use warnings;
binmode STDIN;
binmode STDOUT;
my @patterns = ();
my @replacements = ();
{rules}
my $content = do {{ local $/; <STDIN> }};
for my $i (0 .. $#patterns) {{
    my $pattern = $patterns[$i];
    my $replacement = $replacements[$i];
    my $match_count = ($content =~ s/$pattern/$replacement/gee);
}}
print $content;
"""
_BUILT_INS = (
    "push @patterns, qr/(?<!<)(https?:\\S+)(?<!>)\\b/m;\n"
    "push @replacements, '\"<$1>\"';\n"
    "push @patterns, qr/(\\S)(?: |\\t)(?=\\r|\\n)/m;\n"
    "push @replacements, '\"$1\"';\n"
    "push @patterns, qr/^\\* /m;\n"
    "push @replacements, '\"- \"';\n"
)
_CONSUMER_FILE = (
    "# Typo fix: one space between words.\n"
    "push @patterns, qr/(?<=\\S) {2,}(?=\\S)/;\n"
    "push @replacements, '\" \"';\n"
    "\n"
    "# Fill in the empty old heading.\n"
    "push @patterns, qr/(\\[v4\\.0\\.0\\] -)\\s*?[\\r\\n]/;\n"
    "push @replacements, '\"$1 Titre réécrit\\n\"';\n"
    "\n"
    "# Backticks around the identifier.\n"
    "push @patterns, qr/(?<!`)\\b(update_changelog)\\b(?!`)/;\n"
    "push @replacements, '\"`$1`\"';\n"
    "\n"
    "# One prefix for both spellings.\n"
    "push @patterns, qr/(?:Fixé|Fix)\\s+(\\S)/;\n"
    "push @replacements, '\"Fix: $1\"';\n"
)


@dataclass(frozen=True)
class Case:
    """One corpus case: its name, kind, legacy rules after `# PERL_CODE`, and input text."""

    name: str
    kind: str
    rules: str
    text: str


def _rules(*rules: tuple[str, str, str]) -> str:
    """Write legacy `push` pairs from (pattern, flags, text inside the double quotes) triples."""
    return "".join(f"push @patterns, qr/{pattern}/{flags};\npush @replacements, '\"{replacement}\"';\n"
                   for pattern, flags, replacement in rules)


def _equivalence(name: str, text: str, *rules: tuple[str, str, str]) -> Case:
    """Declare a case where the converted rules must give Perl's bytes."""
    return Case(name, "equivalence", _rules(*rules), text)


CASES = (
    _equivalence("llm-shared-main", "resolves in the _main worktree, déjà _main ici\n", (r" _main ", "", r" `_main` ")),
    _equivalence("llm-shared-draft", "see draft.vX.Y.Z.<slug>.md, not `draft.vX.Y.Z.<slug>.md`, née\n",
                 (r"(?<!`)draft\.vX\.Y\.Z\.<slug>\.md", "", r"`draft.vX.Y.Z.<slug>.md`")),
    _equivalence("literal-non-ascii", "texte réécrit, réécrit.\n", (r"réécrit", "", r"rewritten")),
    _equivalence("dot-one-byte", "résumé and resume\n", (r"r.sum.", "", r"RESUME")),
    _equivalence("dot-with-s", "a\nb, a.b, aéb\n", (r"a.b", "s", r"a-b")),
    _equivalence("caret-without-m", "## [v1.0.0] é\n## next\n", (r"^## ", "", r"### ")),
    _equivalence("caret-with-m-consuming", "* un\n* deux é\n-* trois\n", (r"^\* ", "m", r"- ")),
    _equivalence("caret-with-m-empty", "un\n\ndeux é\n", (r"^", "m", r"> ")),
    _equivalence("caret-with-m-newline", "un\ndeux é\n", (r"\n^", "m", r"|")),
    _equivalence("caret-with-m-lookbehind", "un\ndeux\nun\n", (r"(?<=n)\n^", "m", r"|")),
    _equivalence("dollar-with-m", "été  \nfin \nend\n", (r" +$", "m", r"")),
    _equivalence("dollar-without-m", "end\nthe end\n", (r"end$", "", r"END")),
    _equivalence("dollar-before-bar-and-paren", "x end\n", (r"(end$|^x)", "", r"Y")),
    _equivalence("start-anchor", "# Titre é\n# deux\n", (r"\A# ", "", r"## ")),
    _equivalence("digits-and-groups", "v1.2 et v10.20 é\n", (r"v(\d+)\.(\d+)", "", r"version $1.$2")),
    _equivalence("non-digits", "a1é2\n", (r"\D+", "", r"-")),
    _equivalence("word-before-non-ascii", "caféé abcé é\n", (r"(\w+)é", "", r"[$1]é")),
    _equivalence("non-word-bytes", "é a\n", (r"\W", "", r"_")),
    _equivalence("space-classes", "clé  =valeur\n", (r"(\S+)\s+=", "", r"$1=")),
    _equivalence("word-boundary", "id, idé, éid, aid\n", (r"\bid\b", "", r"`id`")),
    _equivalence("non-boundary", "the end, legend, éend\n", (r"\Bend", "", r"END")),
    _equivalence("boundary-insertions", "é a\n", (r"\b", "", r"|")),
    _equivalence("carriage-return-and-newline", "a\r\nb é\r\n", (r"\r\n", "", r"\n")),
    _equivalence("tab-and-form-feed", "a\tb\fc é\n", (r"\t|\f", "", r" ")),
    _equivalence("hex-punctuation", "a--b, é--\n", (r"\x2d\x2d", "", r"-")),
    _equivalence("hex-bytes", "café\n", (r"\xc3\xa9", "", r"e")),
    _equivalence("class-range", "Alice et Éloïse, Bob\n", (r"[A-Z][a-z]+", "", r"Name")),
    _equivalence("negated-class", "abc éè d\n", (r"[^a-z ]+", "", r"#")),
    _equivalence("class-escapes", "v1. 2 é\n", (r"[\d\s.]+", "", r"_")),
    _equivalence("escaped-punctuation", "a+b (c) [d] {e} é\n", (r"\+|\(c\)|\[d\]|\{e\}", "", r"_")),
    _equivalence("alternation-non-ascii", "élève ééè\n", (r"(?:é|è)+", "", r"e")),
    _equivalence("quantified-non-ascii-group", "ééé\n", (r"(?:é){2}", "", r"E")),
    _equivalence("lookarounds", "xé éx x é\n", (r"x(?=é)", "", r"y"), (r"(?<=é)x", "", r"z"),
                 (r"x(?! )", "", r"w"), (r"(?<!é)x", "", r"v")),
    _equivalence("pattern-backreference", "aabbé cc\n", (r"(\w)\1", "", r"$1")),
    _equivalence("quantifiers", "aab ccc de e ff ggg hhh é\n", (r"a*?b", "", r"X"), (r"c+?", "", r"C"),
                 (r"d??e", "", r"E"), (r"f{2}", "", r"F"), (r"g{2,}", "", r"G"), (r"h{1,3}?", "", r"H")),
    _equivalence("zero-width-before-non-ascii", "aé ée\n", (r"(?=é)", "", r"<")),
    _equivalence("zero-width-star", "axb\n", (r"x*", "", r"-")),
    _equivalence("flag-i-ascii-folding", "Café CAFÉ café cafÉ\n", (r"café", "i", r"coffee")),
    _equivalence("flag-x", "50 % é\n", (r" (\d+) \s* % ", "x", r"$1 percent")),
    _equivalence("flags-m-and-s", "début\nfin\nautre\n", (r"début.fin$", "ms", r"X")),
    _equivalence("braced-groups", "ab é\n", (r"(a)(b)", "", r"${2}${1}")),
    _equivalence("braced-before-subscripts", "beta é\n",
                 (r"(beta)", "", r"${1}[0] ${1}{a} ${1}->[0] $1->x $1\'s $1::a $1 [0] a@.b a@ b")),
    _equivalence("replacement-escapes", "X é\n", (r"X", "", r"a\n\tb\\\\c\"d\$e\@f")),
    _equivalence("unmatched-group", "ab axb\n", (r"a(x)?b", "", r"[$1]")),
    _equivalence("at-sign-literal", "a @ b, x@y é\n", (r"a @ b", "", r"a at b"), (r"x\@y", "", r"x at y")),
    _equivalence("trailing-space-crlf", "été \r\nfin\t\n", (r"(\S)(?: |\t)(?=\r|\n)", "m", r"$1")),
    _equivalence("consumer-typo-lookbehind", "deux  espaces  ici é\n", (r"(?<=\S) {2,}(?=\S)", "", r" ")),
    _equivalence("consumer-heading-fill", "## [v4.1.0] -\n\n- Fixé\n",
                 (r"\[v4\.1\.0\] -\s*?[\r\n]", "", r"[v4.1.0] - New doc created instead of rereading inputPDF\n")),
    _equivalence("consumer-heading-fill-group", "## [v4.0.0] - \r\n- é\n",
                 (r"(\[v4\.0\.0\] -)\s*?[\r\n]", "", r"$1 Titre réécrit\n")),
    _equivalence("consumer-backticks", "update_changelog runs, `update_changelog` stays, déjà update_changelog.\n",
                 (r"(?<!`)\b(update_changelog)\b(?!`)", "", r"`$1`")),
    _equivalence("consumer-non-capturing", "Fixé  bug, Fix it\n", (r"(?:Fixé|Fix)\s+", "", r"Fix: ")),
    Case("consumer-file", "equivalence", _CONSUMER_FILE,
         "# Changelog\n\n## [v4.1.0] - Nouvelle version\n\n- Fixé  le bug  de update_changelog\n"
         "- `update_changelog` reste\n\n## [v4.0.0] -\r\n\n- Fix  début, Fix éclair\n"),
    Case("backreference-octal", "backreference", _rules((r"(beta)", "", r"<\1>")), "beta"),
    Case("built-ins", "built-in", _BUILT_INS, "see https://exemple.fr/é and <https://a.b> \n* item  \n* é\t\r\nhttp://x.y\n"),
)


def _perl(perl: str, scratch: Path, case: Case) -> str:
    """Run the legacy runner's statement on the case and return the bytes Perl prints, as UTF-8 text."""
    script = scratch / f"{case.name}.pl"
    script.write_text(_RUNNER.format(rules=case.rules), encoding="utf-8", newline="\n")
    completed = subprocess.run([perl, str(script)], input=case.text.encode(), capture_output=True, check=True)  # noqa: S603
    return completed.stdout.decode()


def _python(case: Case) -> str:
    """Run the Python side of a case: the built-ins, or the converted rules."""
    if case.kind == "built-in":
        return apply(case.text.encode(), BUILT_IN_RULES).decode()
    conversion = convert(f"# PERL_CODE\n{case.rules}".encode())
    return apply(case.text.encode(), read_rules(conversion.toml, path=".changelog-fixes.toml")).decode()


def record(perl: str) -> dict[str, object]:
    """Record every case with Perl, printing for each whether the Python side gives the same text."""
    version = subprocess.run([perl, "-e", "print $^V"], capture_output=True, text=True, check=True).stdout  # noqa: S603
    cases: list[dict[str, str]] = []
    with tempfile.TemporaryDirectory() as directory:
        for case in CASES:
            expected = _perl(perl, Path(directory), case)
            try:
                verdict = "same" if _python(case) == expected else "differs"
            except ChangelogError as exc:
                verdict = f"refused: {exc}"
            sys.stdout.write(f"{case.kind} {case.name}: {verdict}\n")
            cases.append({"name": case.name, "kind": case.kind, "rules": case.rules, "input": case.text, "perl": expected})
    sources = {source: source_digest((_ROOT / source).read_bytes()) for source in CORPUS_SOURCES}
    recorded = datetime.now(UTC).astimezone().isoformat(timespec="seconds")
    return {"format": 1, "recorded": recorded, "perl": version, "sources": sources, "cases": cases}


def main(argv: Sequence[str] | None = None) -> int:
    """Record the corpus with the `perl` on `PATH` and write it as JSON with LF endings."""
    parser = argparse.ArgumentParser(description="Record Perl's results for the fix-rule corpus.")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv)
    perl = shutil.which("perl")
    if perl is None:
        sys.stderr.write("perl is not on PATH\n")
        return 2
    text = json.dumps(record(perl), indent=2, ensure_ascii=False) + "\n"
    arguments.output.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# eof
