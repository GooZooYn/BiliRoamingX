import frida,sys,json,time,subprocess,os
pid=int(sys.argv[1]); bundle=sys.argv[2]; out=sys.argv[3]; secs=int(sys.argv[4]); trigger=sys.argv[5] if len(sys.argv)>5 else ""
src=open(bundle,"r",encoding="utf-8").read()
dev=frida.get_device_manager().get_device("127.0.0.1:16384")
sess=dev.attach(pid); script=sess.create_script(src)
script.on("message",lambda m,d: print("MSG",json.dumps(m,ensure_ascii=False),flush=True) if m.get("type")=="error" else None)
script.load(); print("ping",script.exports_sync.ping(),flush=True)
if trigger:
    r=subprocess.run(trigger,shell=True,capture_output=True,text=True,timeout=25)
    print("trigger_rc",r.returncode,(r.stdout or "")[-300:],(r.stderr or "")[-300:],flush=True)
for i in range(secs):
    time.sleep(1)
    try:
        r=script.exports_sync.report(); c=r.get("counters",{}); print("t",i+1,json.dumps(c,ensure_ascii=False),flush=True)
    except Exception as e: print("report_err",str(e),flush=True); break
r=script.exports_sync.report(); open(out,"w",encoding="utf-8").write(json.dumps(r,ensure_ascii=False,indent=2)); print("saved",out,flush=True); sess.detach()
