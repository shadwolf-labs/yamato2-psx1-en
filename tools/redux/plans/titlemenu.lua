-- Boot; at YM_T0 s press START, then the keys in YM_KEYS 2 s apart (screenshot before each and at the end).
-- Glyph log (main font) from frame 2 if YM_GLYPHS is set (needs -debugger).
local t0 = tonumber(os.getenv("YM_T0") or "126")
local p = {}
if os.getenv("YM_GLYPHS") then p[#p + 1] = { frame = 2, bp = 0x801121AC, max = 5000, uniq = "a1" } end
p[#p + 1] = { frame = t0 * 60, press = "START" }
local f = t0 * 60 + 120
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    p[#p + 1] = { frame = f - 3, shot = string.format("t%05d", f) }
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + 120
end
p[#p + 1] = { frame = f, shot = "tend" }
p[#p + 1] = { frame = f + 1, quit = true }
return p
