import sys, os, zipfile, hashlib, time
src, dex35, dex41, out = map(os.path.abspath, sys.argv[1:5]) if False else sys.argv[1:5]
src=os.path.abspath(src); dex35=os.path.abspath(dex35); dex41=os.path.abspath(dex41); out=os.path.abspath(out)
for f in (src,dex35,dex41): assert os.path.isfile(f), f
d35=open(dex35,"rb").read(); d41=open(dex41,"rb").read()
assert d35[:4]==b"dex\n" and d41[:4]==b"dex\n"
assert d35[4:8]==b"037\x00" and d41[4:8]==b"037\x00", (d35[4:8],d41[4:8])
# verify adler32 + sha1 of both generated dex
import struct, zlib
for name,d in (("classes35.dex",d35),("classes41.dex",d41)):
    stored_sum=struct.unpack_from("<I",d,8)[0]; calc=zlib.adler32(d[12:]) & 0xffffffff
    sig=d[12:32]; csig=hashlib.sha1(d[32:]).digest()
    print(name,"size",len(d),"adler_ok",stored_sum==calc,"sha1_ok",sig==csig,"method_ids",struct.unpack_from("<I",d,0x58)[0],"string_ids",struct.unpack_from("<I",d,0x38)[0],"class_defs",struct.unpack_from("<I",d,0x60)[0])
    assert stored_sum==calc and sig==csig
os.makedirs(os.path.dirname(out),exist_ok=True)
zin=zipfile.ZipFile(src); names=[i.filename for i in zin.infolist()]
assert "classes41.dex" not in names
assert "classes40.dex" in names, "expected classes40 anchor"
zout=zipfile.ZipFile(out,"w",allowZip64=True); t0=time.time(); n=0
for zi in zin.infolist():
    if zi.filename=="classes35.dex": payload=d35
    else: payload=zin.read(zi.filename)
    zout.writestr(zi,payload); n+=1
    if zi.filename=="classes40.dex":
        ni=zipfile.ZipInfo("classes41.dex",date_time=(2025,1,1,0,0,0)); ni.compress_type=zipfile.ZIP_STORED; ni.external_attr=0o100644 << 16
        zout.writestr(ni,d41); n+=1; print("inserted classes41.dex after classes40.dex")
zout.comment=zin.comment; zout.close(); zin.close()
print("wrote",out,os.path.getsize(out),"entries",n,"in",round(time.time()-t0,1),"s")
print("sha256",hashlib.sha256(open(out,"rb").read()).hexdigest())
