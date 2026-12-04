-- Boot; START at YM_T0 s, then YM_KEYS; breakpoint YM_BP (log YM_MAX hits, memory at register YM_REG) from frame YM_BPF.
local t0 = tonumber(os.getenv("YM_T0") or "126")
local p = { { frame = t0 * 60, press = "START" } }
local f = t0 * 60 + 120
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
    f = f + 120
end
p[#p + 1] = { frame = tonumber(os.getenv("YM_BPF")), bp = tonumber(os.getenv("YM_BP")), max = tonumber(os.getenv("YM_MAX") or "40"),
              reg = os.getenv("YM_REG") or "sp", a0bytes = 32 }
p[#p + 1] = { frame = f + 1, quit = true }
return p
