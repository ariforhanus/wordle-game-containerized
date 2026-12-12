# Deterministic EN/TR dictionaries

## Source and outputs

The four existing files in **`backend/src/main/resources/words/`** are canonical:

- `words_en.txt`, `words_tr.txt`: eligible daily and online/offline practice answers.
- `words_en_possible.txt`, `words_tr_possible.txt`: accepted guesses.

Maven packages these resources directly, so backend builds need no new Node,
Python, plugin or generation dependency. `scripts/dictionaries.mjs` copies each
canonical file to both `words/` (legacy compatibility) and `packages/web/public/`
(release/offline assets). These eight generated copies remain committed so a
clean checkout has the required files. Do not edit generated copies independently.
The pipeline copies source bytes without changing ordering, casing or final newline.
The separately reviewed EN/TR content refresh is documented in
`content/dictionaries/README.md`; it changes active vocabulary and preserves the
original TXT files under `words/*.txt.backup`. Daily algorithms and saved puzzles
are unaffected by the file-import tooling.

## Local workflow

```sh
npm run dictionaries:check
npm run dictionaries:test
```

After an independently reviewed future canonical content change:

```sh
npm run dictionaries:generate
npm run dictionaries:check
```

Generation first validates all canonical inputs, then copies original bytes only
where outputs differ. It does not sort, normalize, deduplicate, annotate or curate
file contents. Repeated runs leave identical outputs untouched. `--check` is
strictly read-only and exits nonzero for missing or different generated files.
Both modes resolve paths from the script, independent of the caller's cwd.

Validation requires exactly the existing EN/TR dictionary filenames, nonempty
UTF-8 without BOM, LF line endings, NFC input, and exactly five letters from the
existing language alphabets. A final newline is optional and preserved. Blank
rows, surrounding whitespace, invalid UTF-8 and non-NFC text are rejected rather
than repaired. Input letters are checked before uppercasing to prevent Unicode
expansions masquerading as five allowed letters. Membership/duplicate comparisons
use `tr-TR` uppercase for Turkish (`i → İ`, `ı → I`) and English uppercase for EN.
Every normalized answer must belong to that language's normalized guess set.

`scripts/dictionary-duplicates.json` is an explicit content-debt baseline. The
original Turkish guess list had **4,769 rows / 4,755 unique normalized words**,
with fourteen words occurring twice. These rows remain in the immutable original
backup, together with `words/dictionary-duplicates.json.backup`. The content
refresh intentionally deduplicates the new lists and sets the active baseline
to `{}`. New duplicates fail validation. Future intentional curation must review
baseline changes explicitly; the synchronization script never removes rows.

## Build and test integration

The existing web npm `dev`, `build`, `test` and `test:coverage` workflows run the
read-only check first. `test:production` invokes `build`, so it is checked too.
Builds never silently repair drift; run generation explicitly when necessary.
CI also runs the standalone validator and its Node built-in test suite. All of
these commands work locally without Actions. The frontend Docker build copies the
canonical inputs, baseline/script and generated compatibility files needed by
the same check. The backend Docker context and Maven resource path are unchanged.

## Offline cache contract

The production Vite plugin hashes the actual emitted application bytes and every
explicitly precached public asset, including all four EN/TR dictionaries and the
two existing themed dictionaries. Names and byte lengths frame each hash input;
input order is deterministic. Absolute build paths, timestamps and source maps
are excluded. Changing only dictionary bytes changes both cache name and worker
source, enabling the browser's normal worker update check.

Installation populates the new owned cache before activation. Activation cleans
prior `wordle-static-*` and legacy Wordle caches, retaining unrelated cache names.
One dictionary update refreshes this small complete public cache once; ordinary
dictionary reads remain cache-first and neither redownload nor rewrite content.
Navigation retains the existing network-first/public-shell offline fallback.

Only a static allowlist is precached. API requests, non-GET requests, cross-origin
requests and non-allowlisted data bypass the worker. No API responses, JWTs or
user-specific data are cached. Practice continues using PR #2's curated fallback;
daily play stays server-authoritative with immutable persisted puzzle answers.

Regression tests exercise every EN/TR dictionary-only change, themed dictionaries,
determinism across timestamps/build directories, cache lifecycle replacement and
updated offline reads. Real Chromium offline checks complement these build/VM
tests; actual execution results and limitations are recorded in `VALIDATION.md`.
