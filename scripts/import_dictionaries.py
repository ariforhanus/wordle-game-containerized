"""Build EN/TR word lists from pinned public sources; runtime gameplay stays local.

Default: write candidates/report to --output-dir. --apply explicitly preserves the
old root TXT files as .txt.backup, installs canonical files and invokes the Node
dictionary pipeline. Never overwrite an existing backup.
"""
import argparse
import gzip
import hashlib
import importlib.metadata
import json
import re
import subprocess
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = [f"words_{lang}{suffix}.txt" for lang in ("en", "tr") for suffix in ("", "_possible")]
POS = {"noun", "verb", "adj", "adv", "pron", "det", "prep", "postp", "conj", "intj", "particle", "num", "article"}
UNSAFE = re.compile(r"\b(vulgar|offensive|derogatory|pejorative|obscene|profanity|taboo|slang|archaic|obsolete|rare|dialectal|nonstandard|kaba|argo|hakaret|küfür|eskimiş|nadir)\b", re.I)
PROPER = re.compile(r"proper.?noun|personal.?name|given.?name|surname|özel ad|kişi adı|erkek adı|kadın adı|soyadı", re.I)
INFLECTION_CATEGORY = re.compile(r"\b(?:inflected forms|verb forms)\b|çekimli eylemler", re.I)
OBSOLETE_CATEGORY = re.compile(r"\b(?:archaic|obsolete)\b|artık kullanılmayan", re.I)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normalize(word, lang):
    if not isinstance(word, str):
        return None
    word = unicodedata.normalize("NFC", word.strip())
    pattern = r"[a-zA-ZçÇğĞıİöÖşŞüÜ]{5}" if lang == "tr" else r"[a-zA-Z]{5}"
    if not re.fullmatch(pattern, word):
        return None
    return word.translate(str.maketrans({"i": "İ", "ı": "I"})).upper() if lang == "tr" else word.upper()


def lower(word, lang):
    return word.translate(str.maketrans({"İ": "i", "I": "ı"})).lower() if lang == "tr" else word.lower()


def source_file(cache, name, spec, fetch=False):
    path = cache / name
    if not path.exists():
        if not fetch:
            raise ValueError(f"Missing {name}; use --fetch to download the pinned source")
        cache.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            request = urllib.request.Request(spec["url"], headers={"User-Agent": "WordleDictionaryImporter/1.0 (ariforhanus/wordle-game-containerized)"})
            with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as output:
                if not response.geturl().startswith("https://"):
                    raise ValueError("Source redirected outside HTTPS")
                size = 0
                while block := response.read(65536):
                    size += len(block)
                    if size > 100 * 1024 * 1024:
                        raise ValueError(f"Source {name} exceeds 100 MiB limit")
                    output.write(block)
            if digest(temporary.read_bytes()) != spec["sha256"]:
                raise ValueError(f"Source hash mismatch: {name}; review a new snapshot before updating sources.json")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    if digest(path.read_bytes()) != spec["sha256"]:
        raise ValueError(f"Source hash mismatch: {name}")
    return path


def scowl_words(path, maximum=80):
    heads, forms = {}, set()
    lexical_context = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            lexical_context = False
            continue
        if line.lstrip().startswith("#") or ":" not in line:
            continue
        header, body = line.split(":", 1)
        sizes = [int(value) for value in re.findall(r"\b\d+\b", re.sub(r"\[[^]]*\]", "", header))]
        if not sizes or min(sizes) > maximum:
            lexical_context = False
            continue
        # ESDB uses spelling/variant prefixes (A, Av B, _, _V) and separate
        # brace metadata. Parse these fields, never strip punctuation from words.
        body = re.sub(r"(?<!\S)\{[^{}]*\}", "", body).strip()
        prefix, separator, remainder = body.partition(":")
        if separator and prefix.split() and all(re.fullmatch(r"[ABCDZ_][vV]?", token) for token in prefix.split()):
            body = remainder.strip()
        match = re.fullmatch(r"\s*(-?[a-z]+|-)\s*(?:<([^>]*)>)?(?:\s*:\s*(.*))?", body)
        if not match or any(tag in (match[2] or "") for tag in ("name", "upper", "person", "place", "abbr")):
            lexical_context = False
            continue
        if not match[1].startswith("-"):
            lexical_context = True
            word = normalize(match[1], "en")
            if word:
                heads[word] = min(heads.get(word, 100), min(sizes))
        elif not lexical_context:
            continue
        # Only standalone literal forms. Do not guess at complex ESDB syntax,
        # clipped forms, parenthesized alternatives or annotations.
        for form in (match[3] or "").split(","):
            form = form.strip()
            if re.fullmatch(r"[a-z]{5}", form):
                forms.add(form.upper())
    return heads, forms


def wiki_words(paths):
    guesses = {lang: set() for lang in ("en", "tr")}
    eligible = {lang: set() for lang in guesses}
    unsafe = {lang: set() for lang in guesses}
    stats = Counter()
    for path in paths:
        with gzip.open(path, "rt", encoding="utf-8") as source:
            for line in source:
                entry = json.loads(line)
                lang = entry.get("lang_code")
                if lang not in guesses or entry.get("pos") not in POS:
                    continue
                stats[f"{lang}_lexical_records"] += 1
                senses = entry.get("senses", [])
                defined = [sense for sense in senses if any(str(gloss).strip() for gloss in sense.get("glosses", []))]
                if not defined:
                    continue
                title = entry.get("word", "")
                word = normalize(title, lang)
                categories = " ".join(map(str, entry.get("categories", [])))
                if not isinstance(title, str) or not title.islower() or PROPER.search(categories):
                    continue
                if word:
                    guesses[lang].add(word)
                    suitable = []
                    for sense in defined:
                        labels = " ".join(str(value) for key in ("tags", "raw_tags") for value in sense.get(key, []))
                        if UNSAFE.search(labels) or any(re.search(r"\((?:[^)]*\b)?(?:vulgar|offensive|kaba|argo)\b", gloss, re.I) for gloss in sense.get("glosses", [])):
                            unsafe[lang].add(word)
                        else:
                            suitable.append(sense)
                    primary = [sense for sense in suitable
                               if not sense.get("form_of") and "form-of" not in sense.get("tags", [])
                               and not INFLECTION_CATEGORY.search(categories + " " + " ".join(map(str, sense.get("categories", []))))
                               # Entry-level obsolete categories also label living
                               # senses (e.g. iptal). Only sense-scoped evidence is
                               # automatic; reviewed ambiguous heads use policy.json.
                               and not OBSOLETE_CATEGORY.search(" ".join(map(str, sense.get("categories", []))))]
                    if primary and not PROPER.search(" ".join(gloss for sense in primary for gloss in sense.get("glosses", []))):
                        eligible[lang].add(word)
                for form in entry.get("forms", []):
                    if set(form.get("tags", [])) & {"romanization", "transliteration"}:
                        continue
                    candidate = normalize(form.get("form"), lang)
                    if candidate and str(form.get("form", "")).islower():
                        guesses[lang].add(candidate)
    # A restricted secondary sense (or separate homograph entry) must not veto
    # an independently qualifying primary sense. Explicit policy exclusions
    # still apply later, regardless of how many suitable senses a word has.
    for lang in guesses:
        unsafe[lang].difference_update(eligible[lang])
    return guesses, eligible, unsafe, stats


def build_lists(cache, manifest, policy, frequency, fetch=False):
    files = {name: source_file(cache, name, spec, fetch) for name, spec in manifest["sources"].items()}
    heads, forms = scowl_words(files["scowl-pre.txt"], policy["english_guess_maximum_scowl_size"])
    guesses, eligible, unsafe, stats = wiki_words([files["simple-extract.jsonl.gz"], files["tr-extract.jsonl.gz"]])
    guesses["en"].update(heads)
    guesses["en"].update(forms)
    lists, selections = {}, {}
    for lang in ("en", "tr"):
        answers = set()
        for word in eligible[lang]:
            if word in unsafe[lang] or word in policy["answer_exclusions"][lang]:
                continue
            if lang == "en" and heads.get(word, 100) > policy["english_answer_maximum_scowl_size"]:
                continue
            if frequency(lower(word, lang), lang) >= policy["answer_minimum_zipf"]:
                answers.add(word)
        guesses[lang].update(answers)
        if len(answers) < 365 or len(guesses[lang]) < len(answers):
            raise ValueError(f"Insufficient {lang} pool: {len(answers)} answers, {len(guesses[lang])} guesses")
        for suffix, pool in (("", answers), ("_possible", guesses[lang])):
            lists[f"words_{lang}{suffix}.txt"] = ("\n".join(sorted(pool)) + "\n").encode("utf-8")
        selections[lang] = {"answers": len(answers), "accepted_guesses": len(guesses[lang]), "unsafe_tagged_answer_candidates": len(unsafe[lang])}
    return lists, {"counts": selections, "source_records": dict(sorted(stats.items()))}


def apply_lists(root, lists, manifest, notice):
    canonical = root / "backend/src/main/resources/words"
    # Verify the complete backup operation before moving or replacing anything.
    for name in NAMES:
        backup = root / "words" / (name + ".backup")
        old = backup if backup.exists() else root / "words" / name
        if digest(old.read_bytes()) != manifest["legacy"][name]:
            raise ValueError(f"Refusing to overwrite an unrecognized backup/source: {old}")
        if not backup.exists() and old.read_bytes() != (canonical / name).read_bytes():
            raise ValueError(f"Existing source/output drift before backup: {name}")
    for name in NAMES:
        old = root / "words" / name
        backup = old.with_name(name + ".backup")
        if not backup.exists():
            old.rename(backup)
        (canonical / name).write_bytes(lists[name])
    baseline = root / "scripts/dictionary-duplicates.json"
    old_baseline = root / "words/dictionary-duplicates.json.backup"
    if not old_baseline.exists():
        old_baseline.write_bytes(baseline.read_bytes())
    baseline.write_text("{}\n", encoding="utf-8", newline="\n")
    for destination in (canonical / "NOTICE.md", root / "words/NOTICE.md", root / "packages/web/public/dictionaries/NOTICE.md"):
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(notice)
    subprocess.run(["node", str(root / "scripts/dictionaries.mjs"), "--write"], check=True)


def change_summary(root, lists, manifest):
    changes = {}
    for name, data in lists.items():
        backup = root / "words" / (name + ".backup")
        original = backup if backup.exists() else root / "backend/src/main/resources/words" / name
        before = original.read_bytes()
        if digest(before) != manifest["legacy"][name]:
            raise ValueError(f"Legacy comparison hash mismatch: {name}")
        lang = "tr" if "_tr" in name else "en"
        old_rows = before.decode("utf-8").splitlines()
        old_words = {normalize(word, lang) for word in old_rows}
        new_words = set(data.decode("utf-8").splitlines())
        changes[name] = {"old_entries": len(old_rows), "old_unique": len(old_words),
                         "new_unique": len(new_words), "added_unique": len(new_words - old_words),
                         "removed_unique": len(old_words - new_words)}
    return changes


def staging_directory(root, path):
    path = path.resolve()
    for relative in ("words", "backend/src/main/resources", "packages/web/public", "content/dictionaries"):
        protected = (root / relative).resolve()
        if path == protected or protected in path.parents:
            raise ValueError(f"Use a separate staging/cache directory outside active dictionaries and metadata: {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    args.cache_dir = staging_directory(ROOT, args.cache_dir)
    args.output_dir = staging_directory(ROOT, args.output_dir)
    manifest = json.loads((ROOT / "content/dictionaries/sources.json").read_text())
    policy = json.loads((ROOT / "content/dictionaries/policy.json").read_text())
    if importlib.metadata.version("wordfreq") != manifest["wordfreq"]["version"]:
        raise ValueError("Use the pinned optional importer requirements")
    from wordfreq import zipf_frequency
    lists, report = build_lists(args.cache_dir, manifest, policy, zipf_frequency, args.fetch)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, data in lists.items():
        (args.output_dir / name).write_bytes(data)
    report.update({"schema": 1, "policy_sha256": digest((ROOT / "content/dictionaries/policy.json").read_bytes()), "sources": manifest,
                   "changes": change_summary(ROOT, lists, manifest),
                   "outputs": {name: {"sha256": digest(data), "entries": len(data.splitlines())} for name, data in lists.items()}})
    (args.output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    if args.apply:
        notice = (ROOT / "content/dictionaries/NOTICE.md").read_bytes()
        apply_lists(ROOT, lists, manifest, notice)
        (ROOT / "content/dictionaries/report.json").write_bytes((args.output_dir / "report.json").read_bytes())
    print(json.dumps(report["counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
