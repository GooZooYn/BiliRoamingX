import re, sys, struct
p=sys.argv[1]
d=open(p,"rb").read()
ss=[m.group().decode("ascii","ignore") for m in re.finditer(rb"[ -~]{4,}",d)]
print("ascii_strings",len(ss))
keys=["roam","bili","vip","member","level","grade","quality","jni","hook","demo","trial","xposed","sign","licen","dex","class","assets","data/","/data","load","config","pref","expire","valid","check","debug","frida","ptrace","maps","magisk","root","syscall","proc/","android","bb_"]
out=[s for s in ss if any(k in s.lower() for k in keys) or len(s)>80]
for s in out[:400]: print(s[:500])
print("--- unicode strings ---")
txt=d.decode("utf-8","ignore")
for m in re.finditer(r"(?:[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]|[\x20-\x7e]){4,}", txt):
    s=m.group()
    if re.search(r"[\u4e00-\u9fff]",s) and len(s)<300: print(s)
