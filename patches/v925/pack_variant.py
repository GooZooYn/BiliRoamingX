from pathlib import Path
import sys, zipfile, hashlib, time
root=Path(sys.argv[1]).resolve(); src=root/'samples'/'Bili-v9.25.0-x1.28.8@bb_show.apk'; w=root/'work'/'v925'
mode=sys.argv[2]; out=Path(sys.argv[3])
z=zipfile.ZipFile(src); t=time.time(); n=0
with zipfile.ZipFile(out,'w',allowZip64=True) as zo:
    for i in z.infolist():
        payload=z.read(i.filename)
        if mode!='resign-only' and i.filename.endswith('/libbiliroamingx.so'):
            payload=(w/'native-investigation'/'libbiliroamingx.A.so').read_bytes(); assert hashlib.sha256(payload).hexdigest()=='feb289df9cd9c59de052df4744bc97c544e20dd57a5a73b8c75599f75b89d75b'
        if mode=='resign-only':
            zo.writestr(i,payload); n+=1; continue
        d36=(w/'variants'/(mode+'-classes36.dex')).read_bytes() if i.filename=='classes36.dex' else payload
        zo.writestr(i,d36); n+=1
        if i.filename=='classes41.dex':
            ni=zipfile.ZipInfo('classes42.dex',date_time=(2026,12,27,0,0,0)); ni.compress_type=zipfile.ZIP_STORED; ni.external_attr=0o100644<<16
            zo.writestr(ni,(w/'variants'/'classes42.dex').read_bytes()); n+=1
    zo.comment=z.comment
assert zipfile.ZipFile(out).testzip() is None
print('wrote',out,out.stat().st_size,n,'sec',round(time.time()-t,1))