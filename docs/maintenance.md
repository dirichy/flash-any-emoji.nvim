# Maintaining emoji sources

The contract follows flash-any.nvim's current main API:
[source reference](https://github.com/dirichy/flash-any.nvim/blob/main/docs/sources.md)
and [tutorial](https://github.com/dirichy/flash-any.nvim/blob/main/docs/writing-sources.md).
Use core main with the source table interface (introduced in `8b03433`).

Modules return `{ version = ..., build = function(opts) ... end }`. Build functions
declare `codetable` and the built-in
`prefix` matcher. Complete TSVs contain text, a real Tab and **one code per row**.
There is no Lua subset, scope, prefix metadata, custom matcher or runtime loader.

## Regenerate

Python 3 and its standard library are needed only by maintainers:

```sh
python scripts/build.py
python scripts/build.py --offline --check
```

The first command downloads missing inputs to `.cache/emoji/`. Each input is
verified against the SHA-256 in `scripts/sources.json`. Moving upstream URLs that
change cause an error. Retain cached originals for offline reproduction. Use
`--cache-dir /path/to/cache` for a different input directory.

To deliberately update all upstream snapshots:

```sh
python scripts/build.py --refresh
```

Review changed input hashes, licenses, counts, tables and source versions together.
The Unicode URL is pinned to Emoji 17.0, matching the core's Unicode 17 engine;
change that URL explicitly when upgrading the baseline. Add future datasets with
a locked input, a parser in `build()`, documentation and integration coverage.

Generation sorts and deduplicates codes and builds each dataset plus `emoji`.
Factory versions include a hash of their table. Bump the generator's version
prefix when changing factory semantics without changing table contents. Named
sources rely on these versions for binary cache invalidation. Restart Neovim
after module updates. For manual data changes use `require("flash-any").rebuild()`
or regenerate/bump the version and restart.

## Verify

```sh
python -m unittest discover -s tests
python scripts/build.py --offline --check
FLASH_ANY_ROOT=/path/to/flash-any.nvim nvim --clean -l tests/sources.lua
```

The Lua test compiles all sources with the actual C engine and checks aliases,
qualification variants, skin tones, ZWJ, flags, Emoji 17, adjacent emoji, matcher
overrides and cached binary reuse. It uses a temporary cache without flash.nvim.
The core C module must already be compiled, or the core checkout must be writable
for its automatic compiler.

For interactive local use, set `FLASH_ANY_ROOT` and `FLASH_NVIM_PATH` to local
core and flash.nvim checkouts, then run:

```sh
nvim --clean -u minimal.lua sample.txt
```

Press `s`, enter `technologist` and choose a label. Use `grinningsmiley` for two
adjacent emoji. Hash keycaps remain in the standard tables. Use an updated core
whose plain TSV reader preserves lines starting with `#`; ordinary TSV tables do
not support comments. Generator tests verify their data presence.

## Record and publish the demo

`demo.lua` reuses the real `emoji` factory's prefix matcher and complete table.
The two scenes select a label among several 😀, then match `😀😃 with flash`
while mixing keyword codes and literal ASCII.
Queries, labels and expected positions are derived by the core recorder.

From a checkout of the pinned core above:

```sh
nvim --clean -l demos/prepare-table.lua /path/to/flash-any-emoji.nvim/demo.lua
FLASH_NVIM_PATH=/path/to/flash.nvim TOKYONIGHT_PATH=/path/to/tokyonight.nvim \
  sh demos/record.sh table /path/to/flash-any-emoji.nvim/demo.lua
```

Inspect `demos/output/table-verification.json` for `verified: true`, both actual
cursor positions, intermediate candidate counts and the unchanged fixture. Check
the MP4/GIF frames for readable labels and correct emoji shaping. The recorder
also checks media codecs and dimensions and produces `README.local.md`.

The workflow in `.github/workflows/demo.yml` pins the reusable workflow and core
to the same published SHA. It follows this repository's existing `master` default
branch, runs on pushes/manual dispatch, and publishes only successful recordings
to the separate `demos` prerelease. Its stable attachments are `table.gif`,
`table.mp4`, `table.png`, `table-verification.json` and `table-media.json`.
Generated media stays outside Git. Both language READMEs must display the release
GIF and link to the MP4 and verification report after first publication.

The core's setup action supplies Nerd Fonts v3.4.0, Ubuntu 24.04 Noto CJK and Noto
Color Emoji. Local publication checks use those font files in an isolated
Fontconfig chain, including Ubuntu's Noto Color Emoji 2.042-1. The core checks all
non-ASCII text with `fc-query` before recording. ZWJ matching is covered by native
integration tests; this terminal recording uses simpler emoji because the recorder
did not shape `👩‍💻` correctly in local playback.

The plugin code is under [MIT](../LICENSE); dataset terms remain separate in
[THIRD_PARTY.md](../THIRD_PARTY.md).
