local root = vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":p:h")
vim.opt.runtimepath:prepend(assert(vim.env.FLASH_ANY_ROOT, "set FLASH_ANY_ROOT to flash-any.nvim"))
vim.opt.runtimepath:prepend(assert(vim.env.FLASH_NVIM_PATH, "set FLASH_NVIM_PATH to flash.nvim"))
vim.opt.runtimepath:append(root)
vim.opt.swapfile = false
vim.opt.shadafile = "NONE"
require("flash-any").setup({ sources = { "emoji" } })
vim.keymap.set({ "n", "x", "o" }, "s", function()
	require("flash-any").jump()
end)
