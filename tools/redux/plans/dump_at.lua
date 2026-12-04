-- From a state: no input, dump RAM + video memory and a screenshot at YM_AT seconds.
local at = tonumber(os.getenv("YM_AT") or "5")
return { { frame = at * 60, dump = "d" }, { frame = at * 60 + 1, shot = "s" }, { frame = at * 60 + 2, quit = true } }
