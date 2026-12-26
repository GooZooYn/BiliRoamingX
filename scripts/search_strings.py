import sys,re,glob,os
root=sys.argv[1]; pat=sys.argv[2]; maxn=int(sys.argv[3]) if len(sys.argv)>3 else 100
rx=re.compile(pat,re.I)
for f in sorted(glob.glob(os.path.join(root,"*.strings.txt"))):
    lines=open(f,encoding="utf-8",errors="replace").read().splitlines()
    hits=[(i+1,s) for i,s in enumerate(lines) if rx.search(s)]
    print("=== "+os.path.basename(f)+" hits="+str(len(hits)))
    for i,s in hits[:maxn]: print(str(i)+": "+s[:300])
