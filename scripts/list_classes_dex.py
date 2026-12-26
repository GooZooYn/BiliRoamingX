import sys,zipfile,struct,collections,os
p=sys.argv[1]; z=zipfile.ZipFile(p)
names=[a for a in sys.argv[2:] if not a.startswith('--')] or [n for n in z.namelist() if n.endswith(".dex")]
def uleb(d,o):
    r=0;s=0
    while True:
        b=d[o];o+=1;r|=(b&0x7f)<<s
        if b<0x80:return r,o
        s+=7
def s_at(d,so,idx):
    pos=struct.unpack_from("<I",d,so+4*idx)[0]; _,pos=uleb(d,pos); e=d.index(b"\x00",pos); return d[pos:e].decode("utf-8","replace")
for n in names:
    d=z.read(n); sc,so=struct.unpack_from("<II",d,0x38); tc,to=struct.unpack_from("<II",d,0x40); cc,co=struct.unpack_from("<II",d,0x60)
    rows=[]; pk=collections.Counter()
    for i in range(cc):
        ci,acc,sup,ifc,src,ann,data,sv=struct.unpack_from("<IIIIIIII",d,co+32*i)
        desc=s_at(d,so,struct.unpack_from("<I",d,to+4*ci)[0]); srcname=s_at(d,so,src) if src!=0xffffffff else ""
        rows.append((desc,srcname,data))
        pk["/".join(desc[1:].split("/")[:3])]+=1
    print("=== "+n+" classes="+str(cc))
    if "--verbose" in sys.argv:
        for desc,srcname,data in rows: print(desc+"\t"+srcname+"\t"+str(data))
    else:
        for k,v in pk.most_common(30): print("  "+str(v)+" "+k)
