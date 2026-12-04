-- From a state: keys YM_KEYS 2 s apart (font into RAM: YM_LOADFILE/YM_LOADADDR); log voice requests ($8015EA54:
-- a0 bank, a1 clip); screenshots every YM_EVERY frames.
local p = { { frame = 2, bp = 0x8015EA54, max = 200 } }
if os.getenv("YM_LOADFILE") then p[#p + 1] = { frame = 1, load = os.getenv("YM_LOADFILE"), addr = tonumber(os.getenv("YM_LOADADDR")) } end
local f = 20
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    f = f + 120
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
end
for g = 30, f + 60, tonumber(os.getenv("YM_EVERY") or "20") do p[#p + 1] = { frame = g, shot = string.format("v%05d", g) } end
p[#p + 1] = { frame = f + 61, quit = true }
return p
