#!/usr/bin/env python3
"""Repack v9.25.0 with the selected classes36.dex and patched native library, without classes42.
usage: python pack_inline.py <project-root> <output-unsigned.apk> [replacement-classes36.dex]
"""
from pathlib import Path
import sys, zipfile, hashlib
root=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]).resolve()
w=root/'work/v925'; src=root/'samples/Bili-v9.25.0-x1.28.8@bb_show.apk'
dex_path=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else w/'variants/inline-classes36.dex'
dex=dex_path.read_bytes()
native=(w/'native-investigation/libbiliroamingx.A.so').read_bytes()
assert hashlib.sha256(native).hexdigest()=='feb289df9cd9c59de052df4744bc97c544e20dd57a5a73b8c75599f75b89d75b'
replaced=0
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(out,'w',allowZip64=True) as zo:
    for info in zi.infolist():
        data=zi.read(info.filename)
        if info.filename=='classes36.dex':
            data=dex; replaced+=1
        elif info.filename.endswith('/libbiliroamingx.so'):
            data=native; replaced+=1
        zo.writestr(info,data)
    zo.comment=zi.comment
assert replaced==2,replaced
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    names=z.namelist(); assert len(names)==len(set(names)); assert 'classes42.dex' not in names
    assert hashlib.sha256(z.read('classes36.dex')).hexdigest()==hashlib.sha256(dex).hexdigest()
    assert b'Lkofua/TrialQuality;' not in z.read('classes36.dex')
print('wrote',out,out.stat().st_size,'entries',len(names),'replaced',replaced)
print('classes36',dex_path,'bytes',len(dex),'sha256',hashlib.sha256(dex).hexdigest())
