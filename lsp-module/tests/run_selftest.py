import frida, sys, json, time, os, subprocess
bundle_path, out_path = sys.argv[1], sys.argv[2]
serial = '127.0.0.1:16384'
adb = r'D:\Tools\Android\platform-tools\adb.exe'
pid = subprocess.check_output([adb, '-s', serial, 'shell', 'pidof tv.danmaku.bili'], text=True).strip()
print('target_pid', pid, flush=True)
pid = int(pid)
dev = frida.get_device_manager().get_device(serial)
sess = dev.attach(pid)
messages=[]
def on_message(m,d):
    messages.append(m)
    if m.get('type')=='error': print('FRIDA_ERROR', json.dumps(m, ensure_ascii=False), flush=True)
bundle = open(bundle_path, encoding='utf-8').read()
script = sess.create_script(bundle, name='biliunlock-module-selftest')
script.on('message', on_message)
script.load()
ping = script.exports_sync.ping()
print('ping', ping, flush=True)
result = script.exports_sync.run()
result['_meta']={'pid':pid,'ping':ping,'messages':messages}
with open(out_path,'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result, ensure_ascii=False, indent=2)[:14000], flush=True)
try: sess.detach()
except Exception as e: print('detach',e)