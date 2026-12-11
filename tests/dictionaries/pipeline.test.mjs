import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { inspectDictionaries, synchronizeDictionaries, repositoryRoot } from "../../scripts/dictionaries.mjs";

function fixture(t) {
  const root = mkdtempSync(resolve(tmpdir(), "wordle-dictionaries-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const canonical = resolve(root, "backend/src/main/resources/words");
  mkdirSync(canonical, { recursive: true });
  mkdirSync(resolve(root, "scripts"));
  writeFileSync(resolve(root, "scripts/dictionary-duplicates.json"), "{}");
  for (const [name, content] of Object.entries({
    "words_en.txt": "apple", "words_en_possible.txt": "apple\ncigar\n",
    "words_tr.txt": "incir\nırmak\n", "words_tr_possible.txt": "incir\nırmak\nkalem\n",
  })) writeFileSync(resolve(canonical, name), content);
  return { root, source: name => resolve(canonical, name), baseline: resolve(root, "scripts/dictionary-duplicates.json") };
}

test("new EN/TR files match the import report and original backup hashes remain intact", () => {
  const lists = inspectDictionaries();
  const report = JSON.parse(readFileSync(resolve(repositoryRoot, "content/dictionaries/report.json"), "utf8"));
  const hash = bytes => createHash("sha256").update(bytes).digest("hex");
  for (const list of lists) {
    assert.equal(list.entries, report.outputs[list.name].entries);
    assert.equal(list.counts.size, list.entries);
    assert.equal(hash(list.bytes), report.outputs[list.name].sha256);
    assert.equal(hash(readFileSync(resolve(repositoryRoot, "words", list.name + ".backup"))), report.sources.legacy[list.name]);
  }
  const original = readFileSync(resolve(repositoryRoot, "words/words_tr_possible.txt.backup"), "utf8").trim().split("\n");
  assert.equal(original.length - new Set(original.map(word => word.toLocaleUpperCase("tr-TR"))).size, 14);
});

test("reviewed source variants and living Turkish heads survive answer filtering", () => {
  const pools = Object.fromEntries(inspectDictionaries().map(list => [list.name, list.counts]));
  for (const word of ["ARBOR", "SABER", "PIXIE", "LEFTY", "MOMMA"])
    assert.ok(pools["words_en_possible.txt"].has(word), `${word} remains an accepted guess`);
  for (const word of ["NIGHT", "STORY", "COLOR", "CHECK"])
    assert.ok(pools["words_en.txt"].has(word), `${word} remains an eligible answer`);
  for (const word of ["İPTAL", "TAKAS", "MEZUN", "SADIK"])
    assert.ok(pools["words_tr.txt"].has(word), `${word} is not removed by a page-level obsolete category`);
  for (const word of ["DİKTİ", "İNMİŞ", "İÇMİŞ", "KALDI", "FAZIL", "SELİM", "MUMCU", "NEŞET",
    "ENVER", "MELİH", "SEMRA", "NEDİM", "MARAŞ", "GELDİ", "GİTTİ", "İLHAN", "FONDA"]) {
    assert.ok(pools["words_tr_possible.txt"].has(word), `${word} remains a valid guess`);
    assert.ok(!pools["words_tr.txt"].has(word), `${word} is not selected as an answer`);
  }
});

test("ordinary primary meanings survive restricted secondary senses in shipped pools", () => {
  const pools = Object.fromEntries(inspectDictionaries().map(list => [list.name, list.counts]));
  for (const [lang, words] of Object.entries({
    tr: ["KÖPEK", "EKMEK", "YEMEK", "HAYAT", "SICAK"],
    en: ["AFTER", "BLACK"],
  })) for (const word of words) {
    assert.ok(pools[`words_${lang}.txt`].has(word), `${word} can be selected as an answer`);
    assert.ok(pools[`words_${lang}_possible.txt`].has(word), `${word} remains an accepted guess`);
  }
  const policy = JSON.parse(readFileSync(resolve(repositoryRoot, "content/dictionaries/policy.json"), "utf8"));
  for (const lang of ["en", "tr"])
    for (const word of Object.keys(policy.answer_exclusions[lang]))
      assert.ok(!pools[`words_${lang}.txt`].has(word), `${word} still respects the explicit answer exclusion`);
});

test("generation creates all eight copies and is byte-identical and idempotent", t => {
  const { root } = fixture(t);
  assert.equal(synchronizeDictionaries(root, { write: true }).drift.length, 8);
  for (const list of inspectDictionaries(root))
    for (const directory of ["words", "packages/web/public"])
      assert.deepEqual(readFileSync(resolve(root, directory, list.name)), list.bytes);
  assert.deepEqual(synchronizeDictionaries(root, { write: true }).drift, []);
  assert.deepEqual(synchronizeDictionaries(root).drift, []);
});

for (const directory of ["words", "packages/web/public"]) {
  test(`check-only reports ${directory} drift without repairing it`, t => {
    const { root } = fixture(t);
    synchronizeDictionaries(root, { write: true });
    const target = resolve(root, directory, "words_en.txt");
    writeFileSync(target, "cigar");
    assert.throws(() => synchronizeDictionaries(root), /Generated dictionary drift/);
    assert.equal(readFileSync(target, "utf8"), "cigar");
    synchronizeDictionaries(root, { write: true });
    assert.equal(readFileSync(target, "utf8"), "apple");
  });
}

test("missing generated files fail check-only but can be generated", t => {
  const { root } = fixture(t);
  assert.throws(() => synchronizeDictionaries(root), /Generated dictionary drift/);
  assert.equal(existsSync(resolve(root, "words")), false);
  synchronizeDictionaries(root, { write: true });
  assert.doesNotThrow(() => synchronizeDictionaries(root));
});

test("canonical-only changes are detected and propagated without changing ordering or final newline", t => {
  const { root, source } = fixture(t);
  synchronizeDictionaries(root, { write: true });
  writeFileSync(source("words_en.txt"), "cigar\napple");
  assert.throws(() => synchronizeDictionaries(root), /Generated dictionary drift/);
  assert.equal(readFileSync(resolve(root, "packages/web/public/words_en.txt"), "utf8"), "apple");
  synchronizeDictionaries(root, { write: true });
  for (const directory of ["words", "packages/web/public"])
    assert.equal(readFileSync(resolve(root, directory, "words_en.txt"), "utf8"), "cigar\napple");
});

for (const [label, content] of [
  ["empty", ""], ["blank", "\n"], ["short", "pear"], ["long", "apples"],
  ["invalid character", "appl1"], ["whitespace", " apple"],
  ["non-NFC", "I\u0307NCİR"], ["BOM", "\uFEFFapple"], ["CRLF", "apple\r\n"],
  ["invalid UTF-8", Buffer.from([0xff])],
]) {
  test(`rejects ${label} canonical content without writing any output`, t => {
    const { root, source } = fixture(t);
    writeFileSync(source("words_tr.txt"), content);
    assert.throws(() => synchronizeDictionaries(root, { write: true }));
    assert.equal(existsSync(resolve(root, "words")), false);
  });
}

test("missing canonical file or unsupported language fails validation", t => {
  const { root, source } = fixture(t);
  rmSync(source("words_en.txt"));
  assert.throws(() => inspectDictionaries(root), /exactly the EN\/TR/);
  writeFileSync(source("words_en.txt"), "apple");
  writeFileSync(source("words_de.txt"), "apfel");
  assert.throws(() => inspectDictionaries(root), /exactly the EN\/TR/);
});

test("Turkish dotted/dotless casing determines answer membership without rewriting source bytes", t => {
  const { root, source } = fixture(t);
  writeFileSync(source("words_tr_possible.txt"), "İNCİR\nIRMAK\nkalem");
  const lists = inspectDictionaries(root);
  assert.deepEqual([...lists[2].counts.keys()], ["İNCİR", "IRMAK"]);
  synchronizeDictionaries(root, { write: true });
  assert.equal(readFileSync(resolve(root, "packages/web/public/words_tr.txt"), "utf8"), "incir\nırmak\n");
  writeFileSync(source("words_tr_possible.txt"), "INCIR\nIRMAK\nkalem");
  assert.throws(() => inspectDictionaries(root), /answers absent.*İNCİR/);
});

test("answers outside accepted guesses are rejected", t => {
  const { root, source } = fixture(t);
  writeFileSync(source("words_en_possible.txt"), "cigar");
  assert.throws(() => inspectDictionaries(root), /answers absent.*APPLE/);
});

for (const [lang, invalid] of [["en", "aßcd"], ["tr", "ſeker"]]) {
  test(`rejects non-${lang} letters that would masquerade as valid words after uppercasing`, t => {
    const { root, source } = fixture(t);
    const path = source(`words_${lang}_possible.txt`);
    writeFileSync(path, readFileSync(path, "utf8") + invalid);
    assert.throws(() => inspectDictionaries(root), /exactly five valid NFC letters/);
  });
}

test("duplicate baseline is explicit: preserve allowed rows and reject additions/removals", t => {
  const { root, source, baseline } = fixture(t);
  writeFileSync(source("words_en_possible.txt"), "apple\nAPPLE\ncigar");
  assert.throws(() => inspectDictionaries(root), /duplicate counts/);
  writeFileSync(baseline, JSON.stringify({ "words_en_possible.txt": { APPLE: 2 } }));
  synchronizeDictionaries(root, { write: true });
  assert.equal(readFileSync(resolve(root, "packages/web/public/words_en_possible.txt"), "utf8"), "apple\nAPPLE\ncigar");
  writeFileSync(source("words_en_possible.txt"), "apple\nAPPLE\napple\ncigar");
  assert.throws(() => inspectDictionaries(root), /duplicate counts/);
  writeFileSync(source("words_en_possible.txt"), "apple\ncigar");
  assert.throws(() => inspectDictionaries(root), /duplicate counts/);
});

test("baseline cannot conceal an unsupported dictionary", t => {
  const { root, baseline } = fixture(t);
  writeFileSync(baseline, JSON.stringify({ "words_de.txt": {} }));
  assert.throws(() => inspectDictionaries(root), /unsupported dictionary/);
});

test("CLI resolves paths independently of the caller's working directory and rejects unknown modes", () => {
  const command = resolve(repositoryRoot, "scripts/dictionaries.mjs");
  assert.equal(spawnSync(process.execPath, [command, "--check"], { cwd: tmpdir() }).status, 0);
  assert.equal(spawnSync(process.execPath, [command, "--repair-content"], { cwd: tmpdir() }).status, 1);
});

test("Git Windows autocrlf checkouts preserve canonical and generated LF dictionary bytes", t => {
  const { root } = fixture(t);
  synchronizeDictionaries(root, { write: true });
  writeFileSync(resolve(root, ".gitattributes"), readFileSync(resolve(repositoryRoot, ".gitattributes")));
  const paths = inspectDictionaries(root).flatMap(list => [
    `backend/src/main/resources/words/${list.name}`, `words/${list.name}`, `packages/web/public/${list.name}`,
  ]);
  const backup = "words/words_tr_possible.txt.backup";
  writeFileSync(resolve(root, backup), readFileSync(resolve(root, "words/words_tr_possible.txt")));
  paths.push(backup);
  const expected = paths.map(path => readFileSync(resolve(root, path)));
  const git = (...args) => {
    const result = spawnSync("git", ["-C", root, ...args], { encoding: "utf8" });
    assert.equal(result.status, 0, result.stderr);
  };
  git("init", "--quiet");
  git("config", "core.autocrlf", "true");
  git("config", "user.name", "Dictionary Fixture");
  git("config", "user.email", "fixture@example.test");
  paths.forEach((path, index) => {
    if (!path.endsWith(".backup")) writeFileSync(resolve(root, path), expected[index].toString("utf8").replaceAll("\n", "\r\n"));
  });
  git("add", "."); git("commit", "--quiet", "-m", "Fixture");
  paths.forEach(path => rmSync(resolve(root, path)));
  git("checkout", "--", ...paths);
  paths.forEach((path, index) => assert.deepEqual(readFileSync(resolve(root, path)), expected[index]));
  assert.doesNotThrow(() => synchronizeDictionaries(root));
});
