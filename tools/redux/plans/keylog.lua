-- From a state: log breakpoint YM_BP (memory at register YM_REG) while pressing YM_KEYS 2 s apart, shot before each.
local p = { { frame = 2, bp = tonumber(os.getenv("YM_BP")), kind = os.getenv("YM_KIND"), width = tonumber(os.getenv("YM_WIDTH") or "4"), max = 60, reg = os.getenv("YM_REG") or "v1", a0bytes = 8 } }
local f = 20
local i = 0
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    f = f + 120
    i = i + 1
    p[#p + 1] = { frame = f - 3, shot = string.format("k%03d", i) }
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
end
p[#p + 1] = { frame = f + 60, quit = true }
return p
