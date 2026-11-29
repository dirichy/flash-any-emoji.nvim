-- FLASH_ANY_ROOT=/path/to/flash-any.nvim nvim --clean -l tests/sources.lua
local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h:h")
vim.opt.runtimepath:prepend(assert(vim.env.FLASH_ANY_ROOT, "set FLASH_ANY_ROOT"))
vim.opt.runtimepath:append(root)
local temporary = vim.fn.tempname()
vim.fn.mkdir(temporary, "p")
vim.env.XDG_CACHE_HOME = temporary
vim.api.nvim_create_autocmd("VimLeavePre", {
	once = true,
	callback = function()
		vim.fn.delete(temporary, "rf")
	end,
})
local native = require("flash-any.native")
local function matches(book, text, code)
	return book:new_state():scan(0, 0, 0, 1, 1, { text }, code, "ab")
end
local function accepts(book, text, code)
	assert(#matches(book, text, code) == 1, text .. " must match " .. code)
end
local samples = {
	gemoji = { "😀", "happy" },
	cldr = { "👩🏽‍💻", "technologist" },
	["emoji-data"] = { "👍", "+1" },
	["unicode-emoji"] = { "🫩", "bags" },
}
for name, sample in pairs(samples) do
	local source_module = require("flash-any.factory").load(name)
	assert(type(source_module.version) == "string" and source_module.version ~= "0")
	assert(source_module.build({}).codetable == name)
	local book = native.load(nil, { name })
	accepts(book, sample[1], sample[2])
	assert(#matches(book, sample[1], "unrelated_keyword") == 0)
end
local book = native.load(nil, { "emoji" })
for _, sample in pairs(samples) do
	accepts(book, sample[1], sample[2])
end
for _, text in ipairs({ "❤️", "❤" }) do
	accepts(book, text, "heart")
end
for _, text in ipairs({ "👩‍💻", "👩🏽‍💻" }) do
	accepts(book, text, "technologist")
end
accepts(book, "🇨🇳", "china")
accepts(book, "1️⃣", "1")
accepts(book, "2️⃣", "2")
accepts(book, "🔟", "10")
accepts(book, "🕛", "12")
accepts(book, "🅰️", "a")
-- Function words from descriptions must not become standalone codes.
assert(#matches(book, "👩‍💻", "and") == 0)
accepts(book, "#️⃣", "hash")
accepts(book, "#⃣", "hash")
accepts(book, "👍🏽", "thumbsup")
accepts(book, "👍🏽", "+1")
accepts(book, "👎🏿", "-1")
assert(#matches(book, "👍🏽", "4") == 0)
assert(#matches(book, "👍🏽", "1") == 0)
accepts(book, "✋🏿", "5") -- CLDR's high-five keyword is not a skin identifier.
accepts(book, "🫪", "distorted") -- Emoji 17
accepts(book, "😀", "hap")
accepts(book, "😀😃", "grinningsmiley")
assert(#matches(book, "👩🏽‍💻", "woman_skin_tone") == 0)
assert(#matches(book, "👩🏽‍💻", "woman_technologist") == 0)
assert(#matches(book, "👩🏽‍💻", "woman technologist") == 0)
-- Ordinary punctuation annotated by CLDR must not enter this emoji package.
assert(#matches(book, "{", "open_curly_bracket") == 0)
local full = native.load(nil, { { name = "emoji", matcher = "full_code" } })
-- Full-code mode can preview a partial code, but cannot consume it before x.
accepts(book, "😀x", "hapx")
assert(#matches(full, "😀x", "hapx") == 0)
accepts(full, "😀", "happy")
-- A cached binary must load without constructing its dictionary again.
local source = require("flash-any.source")
local original = source.resolve
rawset(source, "resolve", function()
	error("cached load must not resolve sources")
end)
local ok, cached = pcall(native.load, nil, { "emoji" })
rawset(source, "resolve", original)
assert(ok, cached)
accepts(cached, "👩🏽‍💻", "technologist")
print("emoji sources: native compilation, aliases, variants, matcher overrides and cache passed")
