-- Boot (jump at power-on test discs), then Circle every 2 s from YM_S0 s for YM_N presses with screenshots,
-- states every YM_EVERYSTATE presses; glyph log if YM_GLYPHS (needs -debugger, keep under ~12000 frames).
local p = {}
if os.getenv("YM_GLYPHS") then p[#p + 1] = { frame = 2, bp = 0x801121AC, max = 5000, uniq = "a1" } end
local f = tonumber(os.getenv("YM_S0") or "30") * 60
local every = tonumber(os.getenv("YM_EVERYSTATE") or "20")
for i = 1, tonumber(os.getenv("YM_N") or "60") do
    p[#p + 1] = { frame = f - 3, shot = string.format("g%04d", i) }
    if i % every == 0 then p[#p + 1] = { frame = f - 2, state = string.format("g%04d", i) } end
    p[#p + 1] = { frame = f, press = os.getenv("YM_KEY") or "CIRCLE" }
    f = f + 120
end
p[#p + 1] = { frame = f, quit = true }
return p
