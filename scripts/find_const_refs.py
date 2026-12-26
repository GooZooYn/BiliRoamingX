import sys,os,struct
dexdir=sys.argv[1]; ids=[int(a,16) for a in sys.argv[2:]]
for dex in ["classes35.dex","classes36.dex","classes40.dex"]:
    d=open(os.path.join(dexdir,dex),"rb").read()
    for rid in ids:
        pat=struct.pack("<I",rid); offs=[]; start=0
        while True:
            i=d.find(pat,start)
            if i<0: break
            offs.append(i); start=i+1
        if offs: print(dex,hex(rid),[hex(o) for o in offs[:30]])
