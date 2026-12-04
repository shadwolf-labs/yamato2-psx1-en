-- Boot a test disc with no state: Circle every 2 s, screenshot before each press (YM_N presses, default 60).
-- For boot-triggered scene jumps (YM_JUMPFROM=0,5139 builds on discs 2/3).
local n = tonumber(os.getenv("YM_N") or "60")
local p = {}
for i = 1, n do
    local f = 60 + i * 120
    p[#p + 1] = { frame = f - 3, shot = string.format("j%03d", i) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = 70 + n * 120, quit = true }
return p
