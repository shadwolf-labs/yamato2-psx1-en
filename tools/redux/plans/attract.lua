-- Boot with no input; screenshots every 2 s and RAM dumps every 6 s between YM_S0 and YM_S1 seconds.
local s0 = tonumber(os.getenv("YM_S0") or "136")
local s1 = tonumber(os.getenv("YM_S1") or "200")
local p = {}
for s = s0, s1, 2 do p[#p + 1] = { frame = s * 60, shot = string.format("a%03d", s) } end
for s = s0, s1, 6 do p[#p + 1] = { frame = s * 60 + 1, dump = string.format("a%03d", s) } end
p[#p + 1] = { frame = s1 * 60 + 2, quit = true }
return p
