-- From a save state (YM_LOAD): press Circle every 2 s with a screenshot just before, print the game-mode word
-- ($801B87D0) each time, save a state every 60 presses. YM_N presses.
local n = tonumber(os.getenv("YM_N") or "300")
local p = {}
for i = 1, n do
    local f = 20 + i * 120
    p[#p + 1] = { frame = f - 3, shot = string.format("p%04d", i) }
    p[#p + 1] = { frame = f - 2, peek = 0x801B87D0, len = 4 }
    if i % (tonumber(os.getenv("YM_EVERYSTATE") or "60")) == 0 then p[#p + 1] = { frame = f - 1, state = string.format("p%04d", i) } end
    p[#p + 1] = { frame = f, press = os.getenv("YM_KEY") or "CIRCLE" }
end
p[#p + 1] = { frame = 30 + n * 120, quit = true }
return p
