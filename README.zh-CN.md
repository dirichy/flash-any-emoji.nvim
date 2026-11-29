# flash-any-emoji.nvim

[English](README.md)

为 [flash-any.nvim](https://github.com/dirichy/flash-any.nvim) 提供多种 emoji source，
支持用英文别名、名称和关键词跳转，覆盖肤色、国旗及 `👩🏽‍💻` 等 ZWJ 组合。
默认 `emoji` 合并四类数据，共 5,225 种 emoji 形式；原有 `gemoji` 配置继续可用。

![搜索并跳转到 emoji](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table.gif)

[高清 MP4](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table.mp4) · [验证报告](https://github.com/dirichy/flash-any-emoji.nvim/releases/download/demos/table-verification.json)

## 安装

需要 Neovim 0.11+、C 编译器、flash-any.nvim 当前 `main` 接口及 flash.nvim。
lazy.nvim 配置：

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

扩展须在核心 setup 前加载，无需注册、下载数据或安装构建步骤。
核心的 `build` hook 可选，用于编译 C 引擎；省略时 setup 会按需自动编译。

## 可选 source

| Source | 数据内容 | emoji 形式数 |
| --- | --- | ---: |
| `emoji` | 下列全部 source 合并去重 | 5,225 |
| `gemoji` | GitHub 别名、标签和英文描述 | 2,234 |
| `cldr` | Unicode CLDR 英文名称、关键词及派生注解 | 5,225 |
| `emoji-data` | iamcal/emoji-data 短代码和英文名称 | 5,221 |
| `unicode-emoji` | Unicode Emoji 17.0 官方英文名称 | 5,225 |

通常启用 `emoji` 即可，也可只选需要的数据：

```lua
sources = { "gemoji", "cldr" }
```

可与其他已安装的 source 组合，例如 `sources = { "pinyin", "emoji", "unicode" }`。
`pinyin`、`unicode` 需要分别安装对应扩展。

所有 emoji source 默认使用 `matcher = "prefix"`，也可通过核心标准配置改为
`full_code`、`initial` 或 `letter`：

```lua
sources = { { name = "emoji", matcher = "full_code" } }
```

`full_code` 输入未完成时仍可能预览目标，但完整编码才能推进到后续文本。
`fallback`、`append_space_below` 等选项遵循核心语义；本扩展没有额外运行时选项。

## 使用

按 `s`，输入关键词，再选择跳转标签。输入无需包围关键词的冒号。

| 文本 | 使用 `emoji` 时的输入示例 |
| --- | --- |
| 😀 | `grinning`、`happy`、`smile` |
| 👩‍💻 | `coder`、`technologist`、`woman` |
| 👩🏽‍💻 | `technologist`、`woman`、`medium` |
| ❤️ / ❤ | `heart`、`love` |
| 🇨🇳 | `china`、`cn`、`flag` |
| 👍🏽 | `thumbsup`、`medium` |
| 🫪 | `distorted` |

名称、别名和标签统一拆成小写的单个关键词，不保存多词描述或复合别名，
例如 `woman_technologist` 只生成 `woman`、`technologist`。
过滤 `a`、`and`、`the`、`of` 等虚词；只有该描述全部由虚词组成时才保留，例如 🅰️ 的 `a`。
数字词额外生成数字编码，如 `one` → `1`、`two` → `2`、`twelve` → `12`；
保留 `+1`、`-1` 等符号短码，但不额外拆出裸数字 `1`。不生成肤色编号，
也过滤独立肤色修饰符的数字类型标签；手势本身的 `five`、`5` 等关键词仍保留。
默认也可输入 `grin`、`tech` 等前缀。
码表中的 qualification 变体共享编码；肤色变体包含其名称中的关键词。
匹配范围保持完整 ZWJ 组合。连续输入关键词可匹配相邻 emoji，例如 `grinningsmiley` 匹配 😀😃。

码表包含 `#️⃣`、`#⃣`；请更新 flash-any.nvim，使用将 `#` 作为数据读取的普通 TSV
解析器，即可通过名称编码匹配。普通 TSV 码表不支持注释。

生成和测试见[维护说明](docs/maintenance.md)，数据许可与输入哈希见
[THIRD_PARTY.md](THIRD_PARTY.md)。
