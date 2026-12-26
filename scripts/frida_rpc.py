import frida, sys, json
pid=int(sys.argv[1]); bundle=sys.argv[2]; call=sys.argv[3]; outpath=sys.argv[4]
src=open(bundle,'r',encoding='utf-8').read()
dev=frida.get_device_manager().get_device('127.0.0.1:16384')
sess=dev.attach(pid)
script=sess.create_script(src)
script.on('message', lambda m,d: print('MSG', json.dumps(m,ensure_ascii=False), flush=True) if m.get('type')=='error' else None)
script.load()
result=getattr(script.exports_sync, call)()
open(outpath,'w',encoding='utf-8').write(json.dumps(result,ensure_ascii=False,indent=2))
if isinstance(result,dict):
    print('identity',json.dumps(result.get('identity'),ensure_ascii=False),flush=True)
    if 'registered_native_methods' in result: print('registered_native_methods',json.dumps(result['registered_native_methods'],ensure_ascii=False)); print('native_call_getCpuCount',json.dumps(result.get('native_call_getCpuCount'),ensure_ascii=False))
    if 'steps' in result: print('experiment',json.dumps(result,ensure_ascii=False,indent=2))
    print('instance_count',result.get('instance_count'),'with_nondefault_actual',result.get('with_nondefault_actual'),flush=True)
    for r in result.get('instances',[]):
        if r.get('key') in ('allow_download','show_hint_new','trial_vip_quality','debug') or r.get('actual') != r.get('def'): print('setting',json.dumps(r,ensure_ascii=False),flush=True)
else: print(str(result)[:1000])
print('saved',outpath,flush=True)
sess.detach()