import sys, zipfile, struct, json
p=sys.argv[1]
mode=sys.argv[2] if len(sys.argv)>2 else "scan"
outdir=sys.argv[3] if len(sys.argv)>3 else None
z=zipfile.ZipFile(p)
dexes=sorted([n for n in z.namelist() if n.endswith(".dex")], key=lambda n:int(n[7:-4] or 0) if n!="classes.dex" else 1)
def uleb(d,o):
    r=0; s=0
    while True:
        b=d[o]; o+=1; r|=(b&0x7f)<<s
        if b<0x80: return r,o
        s+=7
def strings(d):
    cnt,off=struct.unpack_from("<II",d,0x38)
    for i in range(cnt):
        so=struct.unpack_from("<I",d,off+4*i)[0]
        n,o=uleb(d,so)
        e=d.index(b"\x00",o)
        raw=d[o:e]
        try: yield raw.replace(b"\xc0\x80",b"\x00").decode("utf-8","replace")
        except: yield repr(raw)
def typeclasses(d):
    cnt_types,off_types, cnt_cls,off_cls=struct.unpack_from("<IIII",d,0x40)
    # type_ids -> descriptor string idx; class_defs: class_idx, access, super,...
    def sid(i): return struct.unpack_from("<I",d,off_types+4*i)[0]
    # read string offs
    sc,so=struct.unpack_from("<II",d,0x38)
    for i in range(cnt_cls):
        ci,acc,sup,ifc,src,ann,data,sv=struct.unpack_from("<IIIIIIII",d,off_cls+32*i)
        yield sid(ci),acc,data
    # cannot retrieve strings without sc here
if mode=="scan":
    kws=[k.lower() for k in sys.argv[4:]] or ["biliroaming","bb_show","bbshow","xposed","revanced","roamingx","大会员","等级4","无限试","试用"]
    for n in dexes:
        d=z.read(n); o=n+".strings.txt"
        if outdir: open(outdir+"/"+o,"w",encoding="utf-8").write("\n".join(strings(d)))
        hits=[]
        for s in strings(d):
            sl=s.lower()
            if any(k in sl for k in kws): hits.append(s)
        if hits:
            print("=== "+n+" hits="+str(len(hits)))
            for s in hits[:60]: print(s[:300])
elif mode=="classes":
    kws=[k.lower() for k in sys.argv[4:]] or ["roam","bbshow","bb_show","xposed","revan","patch","hook"]
    for n in dexes:
        d=z.read(n)
        sc,so=struct.unpack_from("<II",d,0x38)
        so_list=[]
        def sget(i): return so_list[i]
        # load all strings needed lazily
        cnt_types,off_types=struct.unpack_from("<II",d,0x40)
        cnt_cls,off_cls=struct.unpack_from("<II",d,0x60)
        for i in range(cnt_cls):
            ci,acc,sup,ifc,src,ann,data,sv=struct.unpack_from("<IIIIIIII",d,off_cls+32*i)
            si=struct.unpack_from("<I",d,off_types+4*ci)[0]
            if si>=len(so_list): so_list.extend([None]*(si+1-len(so_list)))
            if so_list[si] is None:
                pos=struct.unpack_from("<I",d,so+4*si)[0]; _,pos=uleb(d,pos); e=d.index(b"\x00",pos); so_list[si]=d[pos:e].replace(b"\xc0\x80",b"\x00").decode("utf-8","replace")
            name=so_list[si]
            if any(k in name.lower() for k in kws): print(n, name)
elif mode=="extract":
    import os
    for n in dexes: os.makedirs(outdir,exist_ok=True); open(outdir+"/"+n,"wb").write(z.read(n))
    print("extracted",len(dexes),"dex to",outdir)
