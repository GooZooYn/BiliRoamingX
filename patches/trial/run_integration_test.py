import frida,sys,json,time,subprocess,os
ADB=r"D:\Tools\Android\platform-tools\adb.exe"; SERIAL="127.0.0.1:16384"
bundle,out=sys.argv[1],sys.argv[2]
src=open(bundle,"r",encoding="utf-8").read()
def sh(*a): return subprocess.run([ADB,"-s",SERIAL]+list(a),capture_output=True,text=True,timeout=20)
last=None
for attempt in range(1,7):
    sh("logcat","-c"); sh("shell","am","force-stop","tv.danmaku.bili")
    r=sh("shell","monkey","-p","tv.danmaku.bili","-c","android.intent.category.LAUNCHER","1")
    pid=None; t0=time.time()
    while time.time()-t0<4:
        o=sh("shell","pidof","tv.danmaku.bili").stdout.strip().split()
        if o and o[0].isdigit(): pid=int(o[0]); break
        time.sleep(0.08)
    print("attempt",attempt,"pid",pid,"found_after",round(time.time()-t0,2),flush=True)
    if not pid: continue
    try:
        dev=frida.get_device_manager().get_device(SERIAL); sess=dev.attach(pid); sc=sess.create_script(src)
        msgs=[]; sc.on("message",lambda m,d: msgs.append(m)); sc.load()
        ping=sc.exports_sync.ping(); r=sc.exports_sync.run(); r["frida_messages"]=msgs; r["pid"]=pid; r["attempt"]=attempt; last=r
        print(json.dumps(r,ensure_ascii=False,indent=2),flush=True)
        try: sess.detach()
        except Exception: pass
        open(out,"w",encoding="utf-8").write(json.dumps(r,ensure_ascii=False,indent=2))
        if r.get("ok"): break
    except Exception as e:
        print("attempt_error",repr(e),flush=True)
        try: sess.detach()
        except Exception: pass
        time.sleep(0.2)
if last is None: raise SystemExit("no test result")
print("RESULT_OK",last.get("ok"))
