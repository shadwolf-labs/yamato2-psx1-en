-- From a save state: Circle every 2 s (YM_N presses) with screenshots, logging every scene load ($8010A5A4, v1).
local n = tonumber(os.getenv("YM_N") or "60")
local p = { { frame = 2, bp = tonumber(os.getenv("YM_BPADDR") or "0x8010A5A4"), max = 200, reg = os.getenv("YM_REG") or "v1", a0bytes = tonumber(os.getenv("YM_NB") or "8") } }
for i = 1, n do
    local f = 20 + i * 120
    p[#p + 1] = { frame = f - 3, shot = string.format("p%04d", i) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = 30 + n * 120, quit = true }
return p
