local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h")
vim.opt.runtimepath:append(root)
local source = require("flash-any.sources.emoji").build()
return vim.tbl_extend("force", source, {
	file = "lua/flash-any/tables/emoji.tsv",
	text_name = "emoji",
	text = "😀",
	mixed_text = "😀😃 with flash",
	comment = "Jump to emoji with English keywords; choose a label.",
	mixed_comment = "Mix emoji keywords and literal ASCII in one search.",
	title = "Emoji keywords + ASCII",
})
