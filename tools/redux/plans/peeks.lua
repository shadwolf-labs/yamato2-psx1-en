-- Print YM_LEN bytes at YM_ADDR every YM_EVERY frames from YM_S0 to YM_S1.
local p = {}
local a, n = tonumber(os.getenv("YM_ADDR")), tonumber(os.getenv("YM_LEN") or "4")
local s1 = tonumber(os.getenv("YM_S1"))
for f = tonumber(os.getenv("YM_S0")), s1, tonumber(os.getenv("YM_EVERY") or "10") do
    p[#p + 1] = { frame = f, peek = a, len = n }
end
p[#p + 1] = { frame = s1 + 1, quit = true }
return p
