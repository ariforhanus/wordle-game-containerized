import { readFileSync, readdirSync, mkdirSync, writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

export const repositoryRoot = fileURLToPath(new URL("../", import.meta.url));
const canonicalDirectory = "backend/src/main/resources/words";
const languages = ["en", "tr"];
const names = languages.flatMap(lang => [`words_${lang}.txt`, `words_${lang}_possible.txt`]);

/** Validate without repairing content: generation must preserve the original bytes. */
export function inspectDictionaries(root = repositoryRoot) {
  const source = resolve(root, canonicalDirectory);
  const actualNames = readdirSync(source).filter(name => /^words_.*\.txt$/.test(name)).sort();
  if (JSON.stringify(actualNames) !== JSON.stringify([...names].sort()))
    throw new Error("Canonical dictionaries must contain exactly the EN/TR answer and guess files");
  const baseline = JSON.parse(readFileSync(resolve(root, "scripts/dictionary-duplicates.json"), "utf8"));
  if (Object.keys(baseline).some(name => !names.includes(name)))
    throw new Error("Duplicate baseline refers to an unsupported dictionary");
  const lists = names.map(name => {
    const lang = name.includes("_tr") ? "tr" : "en";
    const bytes = readFileSync(resolve(source, name));
    const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
    if (!text || text.startsWith("\uFEFF") || text.includes("\r"))
      throw new Error(`${name}: requires nonempty UTF-8 without BOM and LF line endings`);
    const lines = text.split("\n");
    if (lines.at(-1) === "") lines.pop(); // Preserve either existing final-newline convention.
    const counts = new Map();
    for (const [index, line] of lines.entries()) {
      const word = line.toLocaleUpperCase(lang === "tr" ? "tr-TR" : "en-US");
      const pattern = lang === "tr" ? /^[A-ZÇĞİÖŞÜ]{5}$/ : /^[A-Z]{5}$/;
      const inputPattern = lang === "tr" ? /^[a-zA-ZçÇğĞıİöÖşŞüÜ]{5}$/ : /^[a-zA-Z]{5}$/;
      if (line !== line.trim() || line !== line.normalize("NFC") || !inputPattern.test(line) || !pattern.test(word))
        throw new Error(`${name}:${index + 1}: expected exactly five valid NFC letters without surrounding whitespace`);
      counts.set(word, (counts.get(word) ?? 0) + 1);
    }
    const duplicates = Object.fromEntries([...counts].filter(([, count]) => count > 1).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0));
    const expected = Object.fromEntries(Object.entries(baseline[name] ?? {}).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0));
    if (JSON.stringify(duplicates) !== JSON.stringify(expected))
      throw new Error(`${name}: duplicate counts differ from the explicit baseline: ${JSON.stringify(duplicates)}`);
    return { name, lang, bytes, counts, duplicates, entries: lines.length };
  });
  for (const lang of languages) {
    const answers = lists.find(list => list.name === `words_${lang}.txt`);
    const guesses = lists.find(list => list.name === `words_${lang}_possible.txt`);
    const missing = [...answers.counts.keys()].filter(word => !guesses.counts.has(word));
    if (missing.length) throw new Error(`${lang}: answers absent from accepted guesses: ${missing.join(", ")}`);
  }
  return lists;
}

/** --check never writes; --write copies bytes and leaves already-identical files alone. */
export function synchronizeDictionaries(root = repositoryRoot, { write = false } = {}) {
  const lists = inspectDictionaries(root); // Validate every source before writing any output.
  const drift = [];
  for (const list of lists) {
    for (const directory of ["words", "packages/web/public"]) {
      const relative = `${directory}/${list.name}`;
      const target = resolve(root, relative);
      let existing;
      try { existing = readFileSync(target); }
      catch (error) { if (error.code !== "ENOENT") throw error; }
      if (existing?.equals(list.bytes)) continue;
      drift.push(relative);
      if (write) {
        mkdirSync(dirname(target), { recursive: true });
        writeFileSync(target, list.bytes);
      }
    }
  }
  if (drift.length && !write)
    throw new Error(`Generated dictionary drift: ${drift.join(", ")}. Run npm run dictionaries:generate.`);
  return { lists, drift };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const args = process.argv.slice(2);
    if (args.length !== 1 || !["--check", "--write"].includes(args[0]))
      throw new Error("Usage: node scripts/dictionaries.mjs --check|--write");
    const result = synchronizeDictionaries(repositoryRoot, { write: args[0] === "--write" });
    for (const list of result.lists) {
      console.log(`${list.name}: ${list.entries} entries, ${list.counts.size} unique`);
      if (Object.keys(list.duplicates).length)
        console.log(`Known duplicate content debt (preserved): ${JSON.stringify(list.duplicates)}`);
    }
    console.log(args[0] === "--check" ? "All generated dictionaries match canonical sources." : `Updated ${result.drift.length} generated files.`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
