-- From a state taken before the NEW GAME scene jump (test disc with YM_JUMPEXTRA battles): set the jump number
-- (YM_JUMP) at JUMP_ADDR, press Circle YM_N1 times 2 s apart (into the battle), then YM_KEYS 2 s apart.
-- Glyph log of the main font from frame 2, screenshots before each press. Keep under ~12000 frames.
local p = { { frame = 2, bp = 0x801121AC, max = 5000, uniq = "a1" },
            { frame = 3, poke = tonumber(os.getenv("YM_JUMPADDR") or "0x800FFFFC"), value = tonumber(os.getenv("YM_JUMP")), size = 2 } }
local f = 20
for i = 1, tonumber(os.getenv("YM_N1") or "30") do
    f = f + 120
    p[#p + 1] = { frame = f - 3, shot = string.format("a%05d", f) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
for k in string.gmatch(os.getenv("YM_KEYS") or "", "%S+") do
    f = f + 120
    p[#p + 1] = { frame = f - 3, shot = string.format("b%05d", f) }
    if k ~= "WAIT" then p[#p + 1] = { frame = f, press = k } end
end
p[#p + 1] = { frame = f + 60, shot = "end" }
p[#p + 1] = { frame = f + 61, quit = true }
return p
