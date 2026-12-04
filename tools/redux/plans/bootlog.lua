-- Boot from scratch, log every scene load ($8010A5A4: memory at v1 = {u32 file, u16 sector, u16 count}),
-- START + Circle at YM_T0 s (NEW GAME), then Circle every 2 s for YM_N presses with screenshots.
local T0 = tonumber(os.getenv("YM_T0") or "125")
local N = tonumber(os.getenv("YM_N") or "20")
local p = { { frame = 2, bp = 0x8010A5A4, max = 200, reg = "v1", a0bytes = 8 } }
p[#p + 1] = { frame = (T0 + 1) * 60, press = "START" }
p[#p + 1] = { frame = (T0 + 4) * 60, press = "CIRCLE" }
local f = (T0 + 7) * 60
for i = 1, N do
    p[#p + 1] = { frame = f - 2, shot = string.format("b%02d", i) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
    f = f + 120
end
p[#p + 1] = { frame = f, quit = true }
return p
