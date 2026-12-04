-- From the title state: START, then CIRCLE (NEW GAME), then dump RAM + video memory and a screenshot at YM_AT s.
local at = tonumber(os.getenv("YM_AT") or "12")
return { { frame = 60, press = "START" }, { frame = 240, press = "CIRCLE" },
         { frame = at * 60, dump = "d" }, { frame = at * 60 + 1, shot = "s" }, { frame = at * 60 + 2, quit = true } }
