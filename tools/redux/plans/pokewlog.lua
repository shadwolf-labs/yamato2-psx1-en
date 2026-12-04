-- From a state: poke script variable $8A = YM_CHAP, log breakpoint YM_BPADDR (memory at YM_REG), Circle every 2 s.
local n = tonumber(os.getenv("YM_N") or "14")
local p = { { frame = tonumber(os.getenv("YM_POKEF") or "60"), poke = tonumber(os.getenv("YM_POKEA") or "0x801E8750"), value = tonumber(os.getenv("YM_CHAP")), size = 2 },
            { frame = 2, bp = tonumber(os.getenv("YM_BPADDR")), kind = "Write", width = 2, max = 40, reg = os.getenv("YM_REG") or "v1", a0bytes = tonumber(os.getenv("YM_NB") or "8") } }
for i = 1, n do p[#p + 1] = { frame = 20 + i * 120, press = "CIRCLE" } end
p[#p + 1] = { frame = 30 + n * 120, quit = true }
return p
