# Emoji data provenance

This package distributes generated text/code tables, not emoji artwork. Dataset
terms are separate from the plugin's code. Original input URLs, filenames and
SHA-256 hashes are locked in [scripts/sources.json](scripts/sources.json).
Snapshots were retrieved on 2026-11-29. Moving upstream URLs are hash-checked;
cached originals are required if those URLs no longer serve the locked content.

| Dataset | Input | Terms |
| --- | --- | --- |
| [GitHub Gemoji](https://github.com/github/gemoji) | `db/emoji.json` | MIT, Copyright GitHub, Inc.; [license](licenses/gemoji.txt) |
| [Unicode CLDR JSON](https://github.com/unicode-org/cldr-json) | English annotations and annotationsDerived | Unicode License v3; [license](licenses/unicode.txt) |
| [iamcal/emoji-data](https://github.com/iamcal/emoji-data) | `emoji.json` | MIT, Copyright Cal Henderson; [license](licenses/emoji-data.txt) |
| [Unicode Emoji 17.0](https://www.unicode.org/Public/17.0.0/emoji/emoji-test.txt) | `emoji-test.txt`, Version 17.0, dated 2025-08-04 | Unicode License v3; [license](licenses/unicode.txt) |

## Transformations

- Gemoji contributes aliases, tags and English descriptions. Legacy symbol
  shorthand codes from this project's original gemoji table remain available.
- CLDR contributes English `tts` names and `default` keywords from both base and
  derived annotations. Non-emoji annotations, such as ordinary punctuation, are
  excluded using the official Emoji 17 repertoire.
- emoji-data contributes `short_names` and English `name` fields. Skin variants
  inherit their base keywords; no numeric skin identifiers are generated.
- Numeric skin-type codes on standalone U+1F3FB–U+1F3FF modifiers are excluded
  from all imported datasets. Numeric keywords on complete hand gestures are
  retained, e.g. `five`/`5` for a raised hand.
- Unicode contributes English names for all listed qualification statuses and
  components, including qualified, minimally qualified and unqualified forms.
- Names, aliases and tags are lowercased, transliterated to ASCII via NFKD and
  split into individual words. Full descriptions and compound aliases are not
  retained. Short symbol codes such as `+1`, `*` and `?` are preserved.
  Signed numeric aliases such as `+1` and `-1` do not contribute bare `1` codes.
  Function words are omitted when the input description contains content words;
  all-function-word descriptions keep their words. Number words
  zero–nineteen and the tens twenty–ninety also contribute their corresponding
  digit codes. These are per-word alternatives, not compound-number parsing.
  This is an English encoding
  dataset; it does not expose CLDR's non-English annotations.
- Emoji forms listed by Unicode with the same sequence after removing VS16 share
  dataset codes. Other modifiers, ZWJ, regional indicators and tag characters are
  preserved. No glyph variants are synthesized outside the official repertoire.
- Tables are sorted and deduplicated. The `emoji` table unions the four datasets.
  Each row contains text and one ASCII code, separated by a Tab. Duplicate modes
  and codes are also deduplicated by flash-any during compilation.

Generated source versions incorporate each table's content hash. Original inputs
stay in an ignored maintenance cache; installations use only the bundled TSVs.
