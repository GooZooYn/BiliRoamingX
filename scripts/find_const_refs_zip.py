import sys,zipfile,struct
p=sys.argv[1]; z=zipfile.ZipFile(p); ids=[int(a,16) for a in sys.argv[2:]]
dexes=sorted([n for n in z.namelist() if n.endswith(".dex")],key=lambda n:int(n[7:-4]) if n!="classes.dex" else 1)
for dex in dexes:
    d=z.read(dex)
    for rid in ids:
        pat=struct.pack("<I",rid); offs=[]; start=0
        while True:
            i=d.find(pat,start)
            if i<0: break
            offs.append(i); start=i+1
        if offs: print(dex,hex(rid),[hex(o) for o in offs[:40]])
