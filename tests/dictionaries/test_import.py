"""Offline importer regression tests: no network or wordfreq installation required."""
import gzip
import importlib.util
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("dictionary_import", ROOT / "scripts/import_dictionaries.py")
importer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(importer)


class DictionaryImportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def test_locale_casing_nfc_and_rejection(self):
        for word, lang, expected in [
            ("incir", "tr", "İNCİR"), ("ırmak", "tr", "IRMAK"),
            ("I\u0307NCİR", "tr", "İNCİR"), ("s\u0327eker", "tr", "ŞEKER"),
            (" apple ", "en", "APPLE"), ("aßcd", "en", None),
            ("kâtip", "tr", None), ("12345", "en", None),
            ("café", "en", None), (None, "tr", None),
        ]:
            with self.subTest(word=word, lang=lang):
                self.assertEqual(importer.normalize(word, lang), expected)

    def test_scowl_metadata_size_names_and_literal_forms(self):
        path = self.root / "scowl.txt"
        path.write_text("35 [12dicts] 80 [enable]: apple <n>: apples\n"
                        "80: rebut <v>: -, rebutting, rebuts\n"
                        "85: xylyl <n>\n35: Paris <n/place>\n"
                        "35: house <n>: houses, house's\n"
                        "## comment around 6: other\n", encoding="utf8")
        heads, forms = importer.scowl_words(path)
        self.assertEqual(heads, {"APPLE": 35, "REBUT": 80, "HOUSE": 35})
        self.assertNotIn("XYLYL", heads)
        self.assertNotIn("PARIS", heads)
        self.assertNotIn("OTHER", heads)
        self.assertNotIn("HOUSE", forms)

    def test_wiktionary_language_names_missing_definitions_forms_and_unsafe_tags(self):
        path = self.root / "wiki.jsonl.gz"
        rows = [
            {"word": "incir", "lang_code": "tr", "pos": "noun", "senses": [{"glosses": ["Bir meyve."]}]},
            {"word": "elma", "lang_code": "tr", "pos": "noun", "senses": [{"glosses": ["Bir meyve."]}], "forms": [{"form": "elmam"}]},
            {"word": "sikiş", "lang_code": "tr", "pos": "noun", "senses": [{"glosses": ["fixture"], "tags": ["slang"]}]},
            {"word": "adnan", "lang_code": "tr", "pos": "noun", "senses": [{"tags": ["no-gloss"]}]},
            {"word": "İzmir", "lang_code": "tr", "pos": "name", "senses": [{"glosses": ["şehir"]}]},
            {"word": "apple", "lang_code": "en", "pos": "noun", "senses": [{"glosses": ["A fruit."]}]},
            {"word": "apfel", "lang_code": "de", "pos": "noun", "senses": [{"glosses": ["fruit"]}]},
            {"word": "aldım", "lang_code": "tr", "pos": "verb", "senses": [{"glosses": ["almak çekimi"], "form_of": [{"word": "almak"}]}]},
        ]
        with gzip.open(path, "wt", encoding="utf8") as output:
            output.write("\n".join(json.dumps(row, ensure_ascii=False) for row in rows))
        guesses, eligible, unsafe, _ = importer.wiki_words([path])
        self.assertIn("İNCİR", eligible["tr"])
        self.assertIn("ELMAM", guesses["tr"])
        self.assertNotIn("ELMAM", eligible["tr"])
        self.assertIn("SİKİŞ", unsafe["tr"])
        self.assertNotIn("ADNAN", guesses["tr"])
        self.assertNotIn("İZMİR", guesses["tr"])
        self.assertNotIn("ALDIM", eligible["tr"])
        self.assertEqual(guesses["en"], {"APPLE"})

    def test_scowl_spelling_prefixes_metadata_and_grouped_literal_inflections(self):
        path = self.root / "scowl.txt"
        path.write_text("35: A Cv: arbor <n>: arbors\n"
                        "35: A: saber <n>\n35: Av B: sabre <n>\n"
                        "35: _: pixie <n>\n50: _: lefty <n>\n"
                        "35: _V {2}: momma <n> {mother}: mommas\n\n"
                        "35: mint <n>\n35: - <n>: mints, mint's\n"
                        "35: A: -mint <v>: mints, minting\n", encoding="utf8")
        heads, forms = importer.scowl_words(path)
        self.assertEqual(heads, {"ARBOR": 35, "SABER": 35, "SABRE": 35,
                                 "PIXIE": 35, "LEFTY": 50, "MOMMA": 35})
        self.assertEqual(forms, {"MINTS"})

    def test_scowl_does_not_invent_words_from_affixes_names_or_orphan_continuations(self):
        path = self.root / "scowl.txt"
        path.write_text("35: - <n>: fakes\n\n"
                        "35: Alice <n/person>\n35: - <n>: alics\n\n"
                        "35: cyber-\n35: - <n>: cybes\n\n"
                        "35: mint <n>\n\n35: - <n>: mints\n\n"
                        "35: UNKNOWN: bogus <n>\n35: - <n>: bogus\n",
                        encoding="utf8")
        self.assertEqual(importer.scowl_words(path), ({}, set()))

    def test_wiktionary_obsolete_and_conjugated_categories_only_filter_answers(self):
        path = self.root / "categories.jsonl.gz"
        def entry(word, category=None, sense_category=None):
            return {"word": word, "lang_code": "tr", "pos": "verb",
                    "categories": [category] if category else [],
                    "senses": [{"glosses": ["fixture"],
                                "categories": [sense_category] if sense_category else []}]}
        rows = [entry("fazıl", sense_category="Türkçe dilinde artık kullanılmayan sözcükler"),
                entry("dikti", "Türkçe çekimli eylemler"),
                entry("inmiş", sense_category="Turkish verb forms"),
                entry("selim", sense_category="Turkish obsolete terms"),
                entry("şeker", sense_category="Turkish obsolete terms"),
                entry("şeker"),  # A separate living lexical entry remains eligible.
                entry("iptal", "Türkçe dilinde artık kullanılmayan sözcükler"),
                entry("kitap", "Arapça kökenli Türkçe sözcükler")]
        with gzip.open(path, "wt", encoding="utf8") as output:
            output.write("\n".join(json.dumps(row, ensure_ascii=False) for row in rows))
        guesses, eligible, unsafe, _ = importer.wiki_words([path])
        self.assertEqual(guesses["tr"], {"FAZIL", "DİKTİ", "İNMİŞ", "SELİM", "ŞEKER", "KİTAP", "İPTAL"})
        self.assertEqual(eligible["tr"], {"ŞEKER", "KİTAP", "İPTAL"})
        self.assertEqual(unsafe["tr"], set())

    def test_restricted_secondary_senses_do_not_veto_normal_heads_or_separate_entries(self):
        path = self.root / "mixed-senses.jsonl.gz"
        rows = [
            {"word": "köpek", "lang_code": "tr", "pos": "noun", "senses": [
                {"glosses": ["Bekçilik ve avcılık gibi işler için beslenen memeli hayvan."]},
                {"glosses": ["Sövgü sözü."], "tags": ["offensive"]}]},
            {"word": "ekmek", "lang_code": "tr", "pos": "noun", "senses": [
                {"glosses": ["Tahıl unundan yapılmış hamurun pişirilmesiyle yapılan yiyecek."]},
                {"glosses": ["yemek"], "tags": ["dialectal"]}]},
            {"word": "ekmek", "lang_code": "tr", "pos": "verb", "senses": [
                {"glosses": ["Birini uydurma bir sebeple bırakıp gitmek."], "tags": ["slang"]}]},
            {"word": "black", "lang_code": "en", "pos": "adj", "senses": [
                {"glosses": ["A color fixture."]},
                {"glosses": ["An uncommon sense fixture."], "tags": ["rare"]}]},
        ]
        for ordered in (rows, list(reversed(rows))):
            with gzip.open(path, "wt", encoding="utf8") as output:
                output.write("\n".join(json.dumps(row, ensure_ascii=False) for row in ordered))
            guesses, eligible, unsafe, _ = importer.wiki_words([path])
            self.assertEqual(eligible["tr"], {"KÖPEK", "EKMEK"})
            self.assertEqual(eligible["en"], {"BLACK"})
            self.assertEqual(unsafe, {"en": set(), "tr": set()})
            self.assertTrue(eligible["tr"] <= guesses["tr"])

    def test_only_restricted_senses_or_a_good_form_of_sense_never_qualify_answers(self):
        path = self.root / "restricted-senses.jsonl.gz"
        restrictions = [{"tags": [label]} for label in ("offensive", "slang", "dialectal", "rare", "obsolete")]
        restrictions += [{"raw_tags": ["argo"]}, {"glosses": ["(argo) fixture"]}]
        for restriction in restrictions:
            with self.subTest(restriction=restriction):
                rows = [{"word": word, "lang_code": lang, "pos": "noun", "senses": [
                    {"glosses": ["Restricted fixture."], **restriction},
                    {"glosses": ["A form, not an independent lemma."], "form_of": [{"word": "fixture"}]}]}
                    for word, lang in (("köpek", "tr"), ("black", "en"))]
                with gzip.open(path, "wt", encoding="utf8") as output:
                    output.write("\n".join(json.dumps(row, ensure_ascii=False) for row in rows))
                guesses, eligible, unsafe, _ = importer.wiki_words([path])
                self.assertEqual(eligible, {"en": set(), "tr": set()})
                self.assertEqual(unsafe, {"en": {"BLACK"}, "tr": {"KÖPEK"}})
                self.assertEqual(guesses, {"en": {"BLACK"}, "tr": {"KÖPEK"}})

    def test_missing_source_and_hash_mismatch_fail_without_fetching(self):
        spec = {"sha256": importer.digest(b"expected"), "url": "https://example.test/file"}
        with patch.object(importer.urllib.request, "urlopen") as fetch:
            with self.assertRaisesRegex(ValueError, "Missing"):
                importer.source_file(self.root, "source", spec)
            (self.root / "source").write_bytes(b"incorrect")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                importer.source_file(self.root, "source", spec)
            fetch.assert_not_called()

    def test_staging_cannot_bypass_backups_by_targeting_active_or_served_directories(self):
        for directory in ("words", "backend/src/main/resources/words", "packages/web/public",
                          "packages/web/public/candidates", "content/dictionaries"):
            with self.subTest(directory=directory), self.assertRaisesRegex(ValueError, "separate staging"):
                importer.staging_directory(self.root, self.root / directory)
        self.assertEqual(importer.staging_directory(self.root, self.root / "candidates"), self.root / "candidates")

    def backup_fixture(self):
        canonical = self.root / "backend/src/main/resources/words"
        canonical.mkdir(parents=True)
        (self.root / "words").mkdir()
        (self.root / "scripts").mkdir()
        (self.root / "scripts/dictionary-duplicates.json").write_text('{"old":2}')
        data = {name: b"ORIGI\n" for name in importer.NAMES}
        for name, content in data.items():
            (canonical / name).write_bytes(content)
            (self.root / "words" / name).write_bytes(content)
        return canonical, {"legacy": {name: importer.digest(content) for name, content in data.items()}}

    def test_apply_preserves_all_original_backups_and_is_repeatable(self):
        canonical, manifest = self.backup_fixture()
        lists = {name: b"APPLE\n" for name in importer.NAMES}
        with patch.object(importer.subprocess, "run") as pipeline:
            importer.apply_lists(self.root, lists, manifest, b"Attribution")
            importer.apply_lists(self.root, lists, manifest, b"Attribution")
            self.assertEqual(pipeline.call_count, 2)
        for name in importer.NAMES:
            self.assertEqual((self.root / "words" / (name + ".backup")).read_bytes(), b"ORIGI\n")
            self.assertEqual((canonical / name).read_bytes(), b"APPLE\n")
        self.assertEqual((self.root / "words/dictionary-duplicates.json.backup").read_text(), '{"old":2}')
        self.assertEqual((self.root / "scripts/dictionary-duplicates.json").read_text(), '{}\n')
        self.assertEqual((self.root / "packages/web/public/dictionaries/NOTICE.md").read_bytes(), b"Attribution")

    def test_backup_preflight_fails_before_any_dictionary_is_changed(self):
        canonical, manifest = self.backup_fixture()
        target = self.root / "words" / (importer.NAMES[-1] + ".backup")
        target.write_bytes(b"unknown backup")
        with self.assertRaisesRegex(ValueError, "unrecognized"):
            importer.apply_lists(self.root, {name: b"APPLE\n" for name in importer.NAMES}, manifest, b"Attribution")
        self.assertEqual(target.read_bytes(), b"unknown backup")
        self.assertFalse((self.root / "words" / (importer.NAMES[0] + ".backup")).exists())
        self.assertTrue(all((canonical / name).read_bytes() == b"ORIGI\n" for name in importer.NAMES))

    def test_change_report_uses_original_hashes_and_rejects_modified_originals(self):
        canonical, manifest = self.backup_fixture()
        lists = {name: b"APPLE\n" for name in importer.NAMES}
        changes = importer.change_summary(self.root, lists, manifest)
        self.assertEqual(changes[importer.NAMES[0]], {"old_entries": 1, "old_unique": 1, "new_unique": 1,
                                                   "added_unique": 1, "removed_unique": 1})
        (canonical / importer.NAMES[0]).write_bytes(b"ALTER\n")
        with self.assertRaisesRegex(ValueError, "comparison hash mismatch"):
            importer.change_summary(self.root, lists, manifest)

    def test_deterministic_selection_filters_frequency_metadata_and_explicit_exclusions(self):
        words = {"".join(word) for word in itertools.islice(itertools.product("ABCDE", repeat=5), 370)}
        ordered = sorted(words)
        policy = {"english_guess_maximum_scowl_size": 80, "english_answer_maximum_scowl_size": 60,
                  "answer_minimum_zipf": 3.5, "answer_exclusions": {"en": {ordered[0]: "test exclusion"}, "tr": {}}}
        heads = {word: 35 for word in words}
        heads[ordered[1]] = 80
        guesses = {lang: set(words) for lang in ("en", "tr")}
        eligible = {lang: set(words) for lang in guesses}
        unsafe = {lang: {ordered[2]} for lang in guesses}
        manifest = {"sources": {name: {} for name in ("scowl-pre.txt", "simple-extract.jsonl.gz", "tr-extract.jsonl.gz")}}
        with patch.object(importer, "source_file", return_value=self.root / "unused"), \
             patch.object(importer, "scowl_words", return_value=(heads, set())), \
             patch.object(importer, "wiki_words", side_effect=lambda _: ({l: set(v) for l, v in guesses.items()}, eligible, unsafe, {})):
            frequency = lambda word, lang: 2.0 if word.upper() == ordered[3] else 4.0
            first, _ = importer.build_lists(self.root, manifest, policy, frequency)
            second, _ = importer.build_lists(self.root, manifest, policy, frequency)
        self.assertEqual(first, second)
        answers = first["words_en.txt"].decode().splitlines()
        possible = first["words_en_possible.txt"].decode().splitlines()
        self.assertEqual(answers, sorted(set(answers)))
        self.assertTrue(set(answers) <= set(possible))
        self.assertTrue(all(word not in answers for word in ordered[:4]))


if __name__ == "__main__":
    unittest.main()
