-- From a state: Circle every 2 s with a screenshot before each press (YM_N presses). No pokes.
local n = tonumber(os.getenv("YM_N") or "60")
local p = {}
for i = 1, n do
    local f = 20 + i * 120
    p[#p + 1] = { frame = f - 3, shot = string.format("c%03d", i) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = 30 + n * 120, quit = true }
return p
