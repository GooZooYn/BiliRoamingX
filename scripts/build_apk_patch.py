import sys, os, struct, zlib, hashlib, zipfile, time
src, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
assert mode in ("gateoff","forceelig")
zin = zipfile.ZipFile(src)
data = bytearray(zin.read("classes35.dex"))
def decheck(d):
    stored_sig = bytes(d[12:32]); calc_sig = hashlib.sha1(bytes(d[32:])).digest()
    stored_sum = struct.unpack_from("<I", d, 8)[0]; calc_sum = zlib.adler32(bytes(d[12:])) & 0xffffffff
    return stored_sig == calc_sig, stored_sum == calc_sum, stored_sum, calc_sum
print("before", decheck(data))
if mode == "gateoff":
    off = 0x78b242
    old = bytes.fromhex("39000500"); new = bytes.fromhex("28050000")
    desc = "nNob.BN if-nez v0,+5 -> goto +5 ; nop (remainder of old instruction)"
else:
    off = 0x7a4448
    old = bytes.fromhex("6300b671"); new = bytes.fromhex("12100000")
    desc = "xEab.Xxo sget-boolean v0,FWH -> const/4 v0,1 ; nop"
assert bytes(data[off:off+4]) == old, (mode, hex(off), bytes(data[off:off+4]).hex())
data[off:off+4] = new
data[12:32] = hashlib.sha1(bytes(data[32:])).digest()
struct.pack_into("<I", data, 8, zlib.adler32(bytes(data[12:])) & 0xffffffff)
print("after", decheck(data), "patch", desc, "offset", hex(off))
assert all(decheck(data)[:2])
os.makedirs(os.path.dirname(out), exist_ok=True)
zout = zipfile.ZipFile(out, "w", allowZip64=True)
t0=time.time()
for zi in zin.infolist():
    if zi.filename == "classes35.dex":
        payload = bytes(data)
    else:
        payload = zin.read(zi.filename)
    zout.writestr(zi, payload)
zout.comment = zin.comment
zout.close(); zin.close()
print("wrote", out, os.path.getsize(out), "in", round(time.time()-t0,1), "s")
