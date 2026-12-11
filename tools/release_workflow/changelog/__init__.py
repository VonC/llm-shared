"""Generated and curated changelogs of a release project.

Item 4 of the v0.14.0 sibling release tooling umbrella. Step 1 ships the
changelog domain of `.release.ini` (`settings`). Step 3 adds the document
model over bytes: lines, line endings and fenced blocks (`text`), the
generated and curated heading grammars (`headings`), and preambles,
sections as byte spans and their arrangement (`document`). Step 4 adds the
classification of the version.txt version, the agreement of released
sections with the release history, the duplicate check and the safeguard
against a released-form target heading (`classification`). Step 5 adds the
fix rules run on bytes without Perl, with their built-ins and dry run
(`rules`), and the conversion of a legacy `.changelog.fixes` with the
transition reader of a release (`legacy_rules`). Step 6 adds the git-cliff
configuration chosen, checked against closed keys and copied privately
(`cliff_config`, with the default `cliff.toml`), the render of one range
into a commit list (`render`) and the composition of a generated section
(`compose`). Step 7 adds placement across the root and archives
(`placement`) and the provenance record (`provenance`); Step 8 the first
render of missing history (`first_render`) and the explicit revision
(`revision`). Step 9 adds curated validation and the read-only lookup
(`curated`), with the blocks of a curated file as CommonMark reads them
(`curated_blocks`) and the links they render (`curated_links`). Step 10
adds the one read of a generated plan's inputs (`inputs`), the generated
plan with its digest and preview (`planning`) and the bytes of the
preview record (`preview_record`). Step 11 adds the record's store in
the artifact home (`preview_record`) and the confirmed transition with
item 5's four entry points (`transition`). Step 13 adds the `changelog`
and `fixes` commands (`commands`, `fixes_command`). The package imports
nothing at load time, so configuration loading pays for it only when a
changelog value or archive is declared.
"""


# eof
