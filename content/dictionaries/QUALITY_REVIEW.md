# Bounded EN/TR vocabulary quality review

This follow-up to the initial content import addresses demonstrated parsing and
answer-selection problems. It does not certify the whole corpus as human-curated
or claim that a larger word count makes a better game. There is no universal
required Wordle pool size. The result is a usable beta corpus with editorial work
still outstanding before a broad public launch.

## Method and findings

The starting point was content commit `8f717ca`. For each language, 100 answers
were selected using Python `random.Random(74103).sample(sorted(pool), 100)` and
spot-checked for recognizable lexical senses. Separately, English guesses removed
relative to the immutable original backup were ranked by descending pinned
wordfreq 3.1.1 Zipf score, with alphabetical ties; the first 100 were inspected.
The same sample procedure was repeated on the intermediate corrected pools to
check for remaining homographs. These were assisted linguistic spot checks, not
native-speaker approval of every entry or statistically measured defect rates.

The high-frequency missing-English list includes JAMES, INDIA, PARIS and SPAIN.
Frequency alone is not evidence that a proper name should become a guess or
answer. The importer keeps its lowercase lexical-source requirement. It also
continues skipping complex ESDB notation and bound affixes such as `cyber-`.
Coverage is deliberately incomplete; previously accepted words are not all
invalid merely because this source policy omits them.

Two source-confirmed parser problems were fixed:

* ESDB spelling/variant prefixes (`A Cv:`, `Av B:`, `_:`, `_V {2}:`), brace
  metadata and separate literal-inflection rows were previously skipped. Parsing
  only these explicit fields restores 398 accepted English guesses, including
  ARBOR, SABER, PIXIE, LEFTY and MOMMA. It also makes 38 already-accepted guesses
  eligible answers, including NIGHT, STORY, COLOR and CHECK. Continuations require
  a verified lowercase lexical group; proper-name, orphan and affix rows do not
  create words. Existing size/frequency/answer-metadata rules still apply.
* Turkish Wiktionary's `Türkçe çekimli eylemler` category was not recognized when
  the structured `form_of` field was absent. Those entries now contribute guesses
  but cannot alone qualify an answer. Obsolete categories attached to an individual
  sense are handled similarly. This removes 82 answers with no qualifying primary
  sense; the valid-guess set is unchanged.

Page-level obsolete metadata is unreliable for automatic whole-word exclusion:
İPTAL means cancellation, TAKAS means exchange, MEZUN includes a current graduate
sense, and SADIK includes loyal, yet all have the obsolete page category in the
pinned source. They remain answers and have regression coverage. An independent
living lexical entry or sense remains eligible; Arabic/Ottoman origin and overlap
with personal names are not blanket exclusion criteria.

## Explicit editorial decisions

Thirteen additional Turkish answers are deferred in `policy.json` version 2 after
looking up their actual source senses. They remain accepted guesses. These are
conservative answer-pool decisions, not claims that the words are invalid.

| Deferred words | Source sense / reason |
| --- | --- |
| FAZIL, SELİM, NEŞET | Uncommon lexical senses competing with familiar personal names; source page also marked obsolete |
| MUMCU | Candle maker / historical matchlock soldier; surname frequency can overstate the everyday sense |
| ENVER, MELİH, SEMRA | Uncommon lexical senses (luminous / beautiful / dark-complexioned), mostly familiar as names |
| NEDİM | Companion / historical court companion, also a familiar name |
| MARAŞ | A particular cucumber variety, also a familiar place name |
| GELDİ, GİTTİ | Specialized land-registry nouns coexist with extremely common verb conjugations |
| İLHAN | Historical sovereign title, also a familiar name |
| FONDA | Nautical anchorage / anchor-dropping command, with misleading general/name frequency |

Normal current homographs such as SADIK, DENİZ and SEVGİ are not excluded just
because people share those names. Clinical anatomy and other ordinary dictionary
words have not silently acquired a new age/content rating; such product-wide
editorial policy remains to be agreed and reviewed separately.

## Prior checkpoint pools and limits (`fd314af`)

Counts are the unique normalized lines of the four canonical TXT files, verified
against `report.json`, not API estimates. Daily and online/offline practice share
the answer files; all answers belong to the larger accepted-guess pool.

| Language | Answers | Accepted guesses | Change from initial import |
| --- | ---: | ---: | --- |
| EN | 1,210 | 9,088 | +38 answers, +398 guesses |
| TR | 1,699 | 11,130 | -95 answers (82 primary-sense filtering, 13 explicit deferrals), unchanged guesses |

These counts exceed three years of distinct daily answers per language, but do
not guarantee a repeat-free schedule: the existing rotation algorithm determines
actual reuse. It was not changed. Saved daily puzzles and all four original TXT
backups are untouched; no migration or live API dependency was introduced.

Before a broad launch, native-speaker editorial review should check the whole
answer corpus, especially surname/inflection frequency contamination, specialist
senses and sensitive words. Complex-source guess omissions and mutable Kaikki
snapshot retention remain documented risks. This review does not close those
tasks or claim complete dictionary coverage. Actual automated validation is
recorded in `../../VALIDATION.md`.

## Mixed-sense exclusion correction

The review of KÖPEK and EKMEK revealed a word-wide veto in the original importer.
The pinned Turkish source gives KÖPEK an ordinary animal sense and a separate
`offensive` insult sense. EKMEK has a normal food sense and a `dialectal` food
sense, plus a separate verb entry with normal and `slang` senses. A label from
any one of those senses previously vetoed every sense of that headword. The
frequency threshold was not the cause (pinned Zipf: KÖPEK 4.98, EKMEK 4.81).

The same diagnostic ranked qualifying heads rejected by that veto by descending
pinned Zipf, with alphabetical ties. It confirmed broader omissions, including
YEMEK, HAYAT and SICAK in Turkish, and AFTER and BLACK in English. This is a
source-parser defect, so the correction is shared by both languages rather than
a two-word allowlist. At least one independently suitable primary sense must
qualify; a good inflected-form-only sense cannot rescue an unsuitable primary
sense. A restricted secondary sense cannot poison a good sense in another entry,
and source-entry ordering does not affect the result.

Policy version 3 preserves all previous explicit exclusions. Four additional
heads stay excluded explicitly after inspecting their source senses: KAHPE and
IDIOT are derogatory even in otherwise unlabelled translated senses; HORNY has
an explicit sexual/common versus rare horned sense; PRICK is deferred as a
vulgar/derogatory homograph despite its ordinary needle sense. These were all
already absent from the preceding answer pool. These are transparent editorial
exceptions, not a new blanket rule for mixed-sense words or a claim of exhaustive
moderation. Their accepted-guess membership is unchanged.

| Language | Current answers | Current guesses | Change from `fd314af` |
| --- | ---: | ---: | --- |
| EN | 1,266 | 9,088 | +56 answers; no removals; unchanged guesses |
| TR | 1,823 | 11,130 | +124 answers; no removals; unchanged guesses |

Counts come from the regenerated canonical normalized unique lines and are
checked against `report.json`. Thresholds, ESDB size policy, source snapshots,
normalization, the 13 earlier editorial deferrals, rotation and saved daily
puzzles are unchanged. The report's restricted-head diagnostic now counts words
without any independently suitable primary sense. Remaining whole-corpus
native-speaker review is still open; these added heads are not all human-approved.

New regressions cover KÖPEK/EKMEK, shared EN/TR semantics, raw and structured tags,
gloss markers, restricted-only senses, form-only non-rescue, reversed entry order,
shipped answer/guess membership and all explicit exclusions. The mixed-sense
regression demonstrably fails against the published importer. Browser regressions
use real cached Turkish answer artifacts and offline selection, with only the
random draw controlled, and win with KÖPEK/EKMEK on the first guess. Actual test
commands and results are recorded in the latest VALIDATION.md checkpoint.
