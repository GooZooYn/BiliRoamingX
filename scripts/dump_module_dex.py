import sys, zipfile, struct, os
p=sys.argv[1]; outdir=sys.argv[2]; wanted=sys.argv[3:]
z=zipfile.ZipFile(p); os.makedirs(outdir,exist_ok=True)
def uleb(d,o):
    r=0;s=0
    while True:
        b=d[o];o+=1;r|=(b&0x7f)<<s
        if b<0x80:return r,o
        s+=7
for n in wanted:
    d=z.read(n); open(outdir+"/"+n,"wb").write(d)
    cnt,off=struct.unpack_from("<II",d,0x38); out=[]
    for i in range(cnt):
        so=struct.unpack_from("<I",d,off+4*i)[0]; _,o=uleb(d,so); e=d.index(b"\x00",o); raw=d[o:e]
        out.append(raw.replace(b"\xc0\x80",b"\x00").decode("utf-8","replace"))
    open(outdir+"/"+n+".strings.txt","w",encoding="utf-8").write("\n".join(out))
    print(n,"strings",cnt)
