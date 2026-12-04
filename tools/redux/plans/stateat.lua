-- From a state: run YM_F frames, save a state "s" (and a shot), quit.
local f = tonumber(os.getenv("YM_F"))
return { { frame = f, state = "s" }, { frame = f, shot = "s" }, { frame = f + 2, quit = true } }
