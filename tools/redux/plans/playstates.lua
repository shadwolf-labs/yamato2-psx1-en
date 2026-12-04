-- From a state: Circle every 2 s (YM_N presses), a shot before each, a save state every 20 presses.
local n = tonumber(os.getenv("YM_N") or "60")
local p = {}
if os.getenv("YM_CHAP") then p[1] = { frame = 60, poke = tonumber(os.getenv("YM_POKEA") or "0x801E8750"), value = tonumber(os.getenv("YM_CHAP")), size = 2 } end   -- script variable $8A = chapter
for i = 1, n do
    local f = 20 + i * 120
    p[#p + 1] = { frame = f - 3, shot = string.format("p%04d", i) }
    if i % 20 == 0 then p[#p + 1] = { frame = f - 2, state = string.format("p%04d", i) } end
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = 30 + n * 120, quit = true }
return p
