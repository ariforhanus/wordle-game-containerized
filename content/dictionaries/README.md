# EN/TR word content refresh

This is a data/import change on top of PR #3 (`feat/dictionary-pipeline`), not a
new language or a word-management service. PR #3 must be reviewed/merged first.
The application still uses local files; no new live API dependency is introduced.

## Original files and new files

The four original root `words/words_*.txt` files were renamed to
`words/words_*.txt.backup`. They were byte-identical to the corresponding backend
and frontend copies before the refresh. Their SHA-256 values are recorded in
`sources.json` and checked by regression tests. Existing backups are never
overwritten, and Git attributes disable line-ending conversion on them.
They retain their old content, including the fourteen Turkish guess duplicates.
The old duplicate baseline is also preserved as a `.backup` file.

New files use the original names. Canonical files remain under
`backend/src/main/resources/words/`; the existing Node pipeline produces the root
and frontend public copies. Backups stay outside backend resources/frontend
public assets and are not shipped in release JARs or the public offline cache.
The active duplicate baseline is explicitly changed to `{}` for the new unique
lists. Restoring old content should revert this content change, including its
report/baseline/tests, rather than mix old and new source files.

| Language | Original answers | New answers | Original unique guesses | New unique guesses |
| --- | ---: | ---: | ---: | ---: |
| EN | 2,315 | 1,266 | 14,855 | 9,088 |
| TR | 4,583 | 1,823 | 4,755 | 11,130 |

The English accepted vocabulary deliberately becomes narrower. These are new
source-derived pools, not an assertion that every former guess was invalid.
`report.json` records exact counts, output hashes and added/removed vocabulary
counts. Historical daily answers remain immutable; the existing server rule
accepts a saved puzzle's exact answer even if a later dictionary removes it.
The importer never connects to the database or rewrites saved puzzles.

## Actual sources and rules

- ESDB/SCOWL revision `7e99edab8e32f9f9ea2b15f249ca8d4d67237410`
  (`2026.02.25`): size <=80 lowercase lexical heads and standalone literal forms
  contribute English guesses. Proper-name/uppercase/abbreviation classes are
  skipped. Spelling/variant prefixes, brace metadata and literal continuation
  forms within a verified lexical group are parsed; complex source notation
  and bound affixes are skipped, not guessed at.
- Kaikki/Wiktextract raw Simple English and Turkish-edition Wiktionary exports:
  only `en`/`tr` lexical entries with a definition are considered. Five-letter
  headwords and attested forms contribute guesses. Romanizations and other
  languages are excluded.
- Optional batch tool `wordfreq==3.1.1`: minimum Zipf score **3.5** for answers.
  This is a frozen corpus-based heuristic, not a live usage statistic. English
  answers also require an ESDB lexical head at size <=60.
- Answers require at least one suitable lowercase, defined primary lexical sense.
  Restricted labels are evaluated **per sense**: an ordinary meaning survives a
  separate offensive/slang/dialectal/rare meaning, even across source entries.
  Explicit policy exclusions still veto the whole answer head. Form-of-only,
  proper-name and unsafe/rare/obsolete/dialectal annotations are filtered.
  Conjugated-form categories are also filtered for answers only. Obsolete
  **sense** categories are honored, but page-level obsolete categories alone
  do not exclude a word: this source also labels living words such as İPTAL,
  TAKAS and MEZUN that way;
  `policy.json` contains explicit reviewable exclusions for ambiguous or
  unsuitable answers. Commonness and metadata are imperfect: this is automated
  filtering, not comprehensive linguistic/human approval of every word.

NFC normalization and Turkish `i → İ`, `ı → I` casing precede deterministic
sorting/deduplication. Only five letters from the existing game alphabets are
accepted. Accents are not silently transliterated and new letters are not added.
Every answer belongs to its language's guess set. See [QUALITY_REVIEW.md](QUALITY_REVIEW.md)
for the bounded vocabulary spot check, source-parser fixes and remaining limits. Broad guess pools can retain
attested uncommon or vulgar guesses; these are not automatically answer candidates.

`sources.json` records actual source URLs, compressed/source-file hashes, sizes,
the frequency-tool version and the original file hashes. Kaikki URLs are mutable:
the importer rejects a different hash, even if the URL is unchanged. Preserve the
download cache to reproduce this snapshot; updating it requires source/policy
review. Raw dumps and Python packages are not committed or shipped with the game.

## Reproduce and test locally

```sh
python3 -m venv /tmp/wordle-dictionary-tools
/tmp/wordle-dictionary-tools/bin/pip install -r scripts/import-dictionaries.requirements.txt
/tmp/wordle-dictionary-tools/bin/python scripts/import_dictionaries.py \
  --cache-dir /path/to/dictionary-source-cache --fetch --output-dir /tmp/wordle-candidates
```

`report.json`'s `unsafe_tagged_answer_candidates` counts remaining restricted-sense
head exclusions without any independently qualifying primary sense, rather than
every word that has any restricted secondary sense.

The default writes candidates/report only. Add `--apply` to explicitly back up
originals, replace canonical files, preserve/replace the duplicate baseline,
install attribution copies and invoke the Node synchronization pipeline. Missing,
changed-hash or undersized inputs fail before active files are replaced.
Cache/candidate paths inside active resources, public assets, `words/` or content
metadata are rejected so staging cannot bypass the backup step.

```sh
python3 -m unittest discover -s tests/dictionaries -p 'test_*.py' -v
npm run dictionaries:check
npm run dictionaries:test
npm run test:production -w @wordle/web
```

Source packages/data have their own rights. `NOTICE.md` preserves upstream
copyright/attribution text and identifies the adapted dataset license; it does
not relicense application code or the historical backups. The notice accompanies
backend/root/public outputs and is available offline at `/dictionaries/NOTICE.md`.
Definitions and example sentences are used as source metadata for filtering;
this change does not add them to the game's UI or database.
