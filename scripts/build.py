#!/usr/bin/env python3
"""Build complete emoji TSVs; Python is needed only by maintainers."""

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "scripts/sources.json"
SOURCES = ("gemoji", "cldr", "emoji-data", "unicode-emoji")
STOP_WORDS = frozenset("""
    a an the and or but nor for so yet as at by from in into of on onto per than
    to via with without is are was were be been being do does did has have had
    can could may might must shall should will would this that these those
    it its their our your his her my whose who whom which
""".split())
NUMBER_WORDS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),
    map(str, range(20)),
))
NUMBER_WORDS.update(dict(zip(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(),
    map(str, range(20, 100, 10)),
)))


def spellings(value):
    """Extract single keywords, numeric alternatives and short symbol codes."""
    value = value.strip().lower()
    result = set()
    if value.isascii() and not any(c in value for c in "\t\n\r\0") and (
        re.fullmatch(r"[+-]\d+", value) or re.fullmatch(r"[^\w\s]+", value)
    ):
        return {value}
    folded = re.sub(r"[\u2010-\u2015\u2018\u2019]", " ", value)
    folded = unicodedata.normalize("NFKD", folded).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", folded)
    if words:
        content_words = set(words) - STOP_WORDS
        # A name such as "A" remains searchable; "a face" does not add "a".
        result.update(content_words or words)
        result.update(NUMBER_WORDS[word] for word in words if word in NUMBER_WORDS)
    return result


def decode(value):
    return "".join(chr(int(cp, 16)) for cp in value.split("-"))


def key(text):
    return text.replace("\ufe0f", "")


def build(inputs):
    tables = {name: defaultdict(set) for name in SOURCES}
    variants = defaultdict(set)
    for line in inputs["unicode"].decode("utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        points, tail = line.split(";", 1)
        text = "".join(chr(int(cp, 16)) for cp in points.split())
        # The glyph is followed by E<version> and the official English name.
        name = re.search(r"#\s+\S+\s+E[\d.]+\s+(.+)$", tail)
        if not name:
            raise ValueError(f"invalid Unicode emoji row: {line}")
        variants[key(text)].add(text)
        tables["unicode-emoji"][text].update(spellings(name[1]))

    def add(source, text, values):
        # CLDR also annotates punctuation and ordinary symbols; keep only emoji.
        forms = variants.get(key(text), ())
        codes = set().union(*(spellings(value) for value in values))
        # Bare modifiers carry Fitzpatrick type metadata in both CLDR and
        # emoji-data. Numeric keywords on complete gestures (high five) stay.
        if len(text) == 1 and 0x1F3FB <= ord(text) <= 0x1F3FF:
            codes = {code for code in codes if not code.isdigit()}
        for form in forms:
            tables[source][form].update(codes)

    for row in json.loads(inputs["gemoji"]):
        add("gemoji", row["emoji"], row["aliases"] + row["tags"] + [row["description"]])
    # Preserve shorthand codes from the original released gemoji table.
    for text, codes in {
        "*️⃣": ["*"], "❎": ["x"], "❓": ["?"], "❔": ["?"],
        "❕": ["!"], "❗": ["!"], "➕": ["+"], "➖": ["-"],
        "➗": ["/"], "🚱": ["non-potable"],
    }.items():
        add("gemoji", text, codes)
    for name in ("cldr", "cldr-derived"):
        doc = json.loads(inputs[name])
        annotations = next(iter(doc.values()))["annotations"]
        for text, values in annotations.items():
            add("cldr", text, values.get("default", []) + values.get("tts", []))
    for row in json.loads(inputs["emoji-data"]):
        aliases = row["short_names"]
        values = aliases + ([row["name"]] if row.get("name") else [])
        add("emoji-data", decode(row["unified"]), values)
        for variation in row.get("skin_variations", {}).values():
            add("emoji-data", decode(variation["unified"]), values)

    combined = defaultdict(set)
    for table in tables.values():
        for text, codes in table.items():
            combined[text].update(codes)
    tables["emoji"] = combined
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, default=ROOT / ".cache/emoji")
    parser.add_argument("--offline", action="store_true", help="require cached original inputs")
    parser.add_argument("--refresh", action="store_true", help="download all inputs and update their locked hashes")
    parser.add_argument("--check", action="store_true", help="compare outputs without modifying them")
    args = parser.parse_args()
    if args.refresh and (args.offline or args.check):
        parser.error("--refresh cannot be combined with --offline or --check")
    manifest = json.loads(LOCK.read_text())
    inputs = {}
    for name, entry in manifest.items():
        path = args.cache_dir / entry["filename"]
        if args.refresh or not path.exists():
            if args.offline:
                parser.error(f"missing cached input: {path}")
            with urlopen(entry["url"], timeout=60) as response:
                data = response.read()
            digest = hashlib.sha256(data).hexdigest()
            if not args.refresh and digest != entry["sha256"]:
                raise ValueError(f"upstream changed: {name}; review and use --refresh")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if args.refresh:
            entry["sha256"] = digest
        elif digest != entry["sha256"]:
            raise ValueError(f"hash mismatch: {path}")
        inputs[name] = data
    tables = build(inputs)
    outputs = {}
    for name, table in tables.items():
        rows = [(text, code) for text in sorted(table) for code in sorted(table[text])]
        assert rows and all(text and code and code.isascii() and not any(c in code for c in "\t\r\n\0") for text, code in rows)
        outputs[ROOT / f"lua/flash-any/tables/{name}.tsv"] = "".join(f"{text}\t{code}\n" for text, code in rows)
        print(f"{name}: {len(table)} emoji forms, {len(rows)} codes")
    # A content-derived version invalidates the host's named-source binary cache.
    for name in tables:
        table = outputs[ROOT / f"lua/flash-any/tables/{name}.tsv"]
        version = "2-" + hashlib.sha256(table.encode()).hexdigest()[:16]
        outputs[ROOT / f"lua/flash-any/sources/{name}.lua"] = (
            "-- Generated by scripts/build.py; version tracks dictionary contents.\n"
            "return {\n"
            f'\tversion = "{version}",\n'
            '\tbuild = function()\n\t\treturn {\n'
            f'\t\t\tcodetable = "{name}",\n'
            '\t\t\tmatcher = "prefix",\n\t\t}\n\tend,\n}\n'
        )
    if args.refresh:
        outputs[LOCK] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    for path, content in outputs.items():
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise ValueError(f"outdated output: {path}")
        else:
            path.write_text(content)


if __name__ == "__main__":
    main()
