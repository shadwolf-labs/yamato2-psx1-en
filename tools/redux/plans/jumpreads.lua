-- From a state before the NEW GAME scene jump: poke jump YM_JUMP, Circle every 2 s, log every disc read
-- ($801319B8: a0 buffer, a1 file entry, a2 sector, a3 bytes). Screenshots every 2 s.
local p = { { frame = 2, bp = 0x801319B8, max = 400 },
            { frame = 3, poke = 0x800FFFFC, value = tonumber(os.getenv("YM_JUMP")), size = 2 } }
for f = 140, 3600, 120 do
    p[#p + 1] = { frame = f - 3, shot = string.format("s%05d", f) }
    p[#p + 1] = { frame = f, press = "CIRCLE" }
end
p[#p + 1] = { frame = 3610, quit = true }
return p
