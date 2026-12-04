-- Diagnostic: disc 3 boot, NEW GAME, swap to YM_D1 with the lid at YM_SWAP s; screenshots every second.
local d1 = os.getenv("YM_D1")
local p = {}
local t0 = tonumber(os.getenv("YM_T0") or "140")
p[#p + 1] = { frame = t0 * 60, press = "START" }
p[#p + 1] = { frame = (t0 + 3) * 60, press = "CIRCLE" }
local sw = tonumber(os.getenv("YM_SWAP") or "150") * 60
p[#p + 1] = { frame = sw, openlid = true }
p[#p + 1] = { frame = sw + 60, iso = d1 }
p[#p + 1] = { frame = sw + 180, closelid = true }
for s = t0 - 10, t0 + 60 do p[#p + 1] = { frame = s * 60 + 30, shot = string.format("s%03d", s) } end
for s = t0 + 12, t0 + 60, 2 do p[#p + 1] = { frame = s * 60, press = "CIRCLE" } end
p[#p + 1] = { frame = (t0 + 61) * 60, quit = true }
return p
