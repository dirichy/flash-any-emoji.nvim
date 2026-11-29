# flash-any-emoji.nvim

[简体中文](README.zh-CN.md)

Emoji sources for [flash-any.nvim](https://github.com/dirichy/flash-any.nvim).
Search by aliases, English names and keywords, including skin tones, flags and
ZWJ sequences such as `👩🏽‍💻`. The combined `emoji` source covers 5,225 emoji
forms from four datasets. Existing `gemoji` configurations continue to work.

![Search and jump to emoji](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table.gif)

[HD MP4](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table.mp4) · [Verification report](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table-verification.json)

## Installation

Requires Neovim 0.11+, a C compiler, the current flash-any.nvim `main` API and
flash.nvim. With lazy.nvim:

```lua
{
  "dirichy/flash-any.nvim",
  branch = "main",
  version = false,
  build = "lua/flash-any/compiler.lua",
  dependencies = {
    "folke/flash.nvim",
    "dirichy/flash-any-emoji.nvim",
  },
  opts = { sources = { "emoji" } },
  keys = {
    {
      "s",
      mode = { "n", "x", "o" },
      function() require("flash-any").jump() end,
      desc = "Flash any",
    },
  },
}
```

Load this package before core setup. No registration, downloads or source build
hook is needed. The optional core build hook compiles its C engine; setup also
compiles automatically when needed.

## Sources

| Source | Data | Emoji forms |
| --- | --- | ---: |
| `emoji` | Union of all sources below, deduplicated | 5,225 |
| `gemoji` | GitHub aliases, tags and English descriptions | 2,234 |
| `cldr` | Unicode CLDR English names and keywords, including derived annotations | 5,225 |
| `emoji-data` | iamcal/emoji-data short names and English names | 5,221 |
| `unicode-emoji` | Unicode Emoji 17.0 official English names | 5,225 |

Choose `emoji` for all encodings, or select individual datasets:

```lua
sources = { "gemoji", "cldr" }
```

Combine with other installed packages, e.g. `sources = { "pinyin", "emoji", "unicode" }`.
`pinyin` and `unicode` require their own packages.

All emoji sources default to `matcher = "prefix"`. Override with the core's
`full_code`, `initial` or `letter` rules:

```lua
sources = { { name = "emoji", matcher = "full_code" } }
```

`full_code` can preview unfinished input, but only a complete code can advance to
the next text. Options such as `fallback` and `append_space_below` retain their
core meanings. There are no package-specific runtime options.

## Usage

Press `s`, type a keyword without surrounding colons, then choose a label.

| Text | Example input with `emoji` |
| --- | --- |
| 😀 | `grinning`, `happy`, `smile` |
| 👩‍💻 | `coder`, `technologist`, `woman` |
| 👩🏽‍💻 | `technologist`, `woman`, `medium` |
| ❤️ / ❤ | `heart`, `love` |
| 🇨🇳 | `china`, `cn`, `flag` |
| 👍🏽 | `thumbsup`, `medium` |
| 🫪 | `distorted` |

Names, aliases and tags are split into individual lowercase keywords. Full
descriptions and compound aliases are not stored: `woman_technologist` contributes
`woman` and `technologist`. Function words such as `a`, `and`, `the` and `of` are
omitted unless that description consists entirely of function words (e.g. `a`
for 🅰️). Number words also add digit codes, e.g. `one` → `1`, `two` → `2`,
`twelve` → `12`. Short symbol codes such as `+1` and `-1` are retained without
adding a bare `1` code. Numeric skin identifiers are excluded; meaningful hand
keywords such as `five`/`5` remain.
Prefixes such as `grin` and `tech` work by default. Supplied qualification variants
share codes; skin variants include keywords from their own names. Matching keeps
ZWJ sequences whole. Concatenating keywords can match adjacent emoji, for example
`grinningsmiley` matches 😀😃.

Tables include `#️⃣` and `#⃣`. Update flash-any.nvim to a version whose plain TSV
reader treats `#` as data so their named codes work. Ordinary TSV tables do not
support comments.

See [maintenance instructions](docs/maintenance.md) for generation and tests, and
[THIRD_PARTY.md](THIRD_PARTY.md) for data licenses and locked inputs.
