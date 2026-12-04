-- From a pre-jump state: poke the jump number YM_JUMP, press Circle every 2 s (YM_N times), screenshots every
-- YM_EVERY frames.
local p = { { frame = 3, poke = 0x800FFFFC, value = tonumber(os.getenv("YM_JUMP")), size = 2 } }
local n = tonumber(os.getenv("YM_N") or "10")
for i = 1, n do p[#p + 1] = { frame = 20 + i * 120, press = "CIRCLE" } end
local last = 30 + n * 120
for g = 10, last, tonumber(os.getenv("YM_EVERY") or "10") do p[#p + 1] = { frame = g, shot = string.format("j%05d", g) } end
if os.getenv("YM_DUMPF") then p[#p + 1] = { frame = tonumber(os.getenv("YM_DUMPF")), dump = "dump" } end
if os.getenv("YM_DUMPF") then p[#p + 1] = { frame = tonumber(os.getenv("YM_DUMPF")), shot = "dumpshot" } end
p[#p + 1] = { frame = last + 1, quit = true }
return p
