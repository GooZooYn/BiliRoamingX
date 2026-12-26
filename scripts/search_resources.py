import re,sys
root=sys.argv[1]; mode=sys.argv[2]; pat=sys.argv[3]
res=[]; cur=None
for line in open(root,encoding="utf-8",errors="replace"):
    if line.lstrip().startswith("resource "):
        cur=[line.rstrip(),[]]; res.append(cur)
    elif cur is not None: cur[1].append(line.rstrip())
rx=re.compile(pat,re.I)
for head,vals in res:
    text="\n".join(vals)
    if mode=="name" and rx.search(head):
        print(head); print("\n".join(vals[:8]))
    elif mode=="bili" and "biliroaming" in head and rx.search(text):
        print(head); print("\n".join(vals[:8]))
    elif mode=="any" and rx.search(text):
        print(head); print("\n".join(vals[:8]))
