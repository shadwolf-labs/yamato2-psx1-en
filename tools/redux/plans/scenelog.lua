-- Log every "load scene" entry read ($8010A5A4, v1 = {u32 file, u16 sector, u16 count}) from boot for YM_SECS s.
local secs = tonumber(os.getenv("YM_SECS") or "160")
return { { frame = 2, bp = 0x8010A5A4, max = 50, reg = "v1", a0bytes = 8 },
         { frame = secs * 60, shot = "end" }, { frame = secs * 60 + 1, quit = true } }
