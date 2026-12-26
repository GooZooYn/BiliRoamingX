from pathlib import Path
import re, shutil, sys
W=Path(sys.argv[1]).resolve()
SM=W/'smali36'; ORIG=W/'orig-smali36'
targets=['kofua/kCN.smali','kofua/oZt.smali','kofua/nyy.smali','kofua/Jzr.smali','kofua/mcO.smali','app/revanced/bilibili/utils/Utils.smali']
for rel in targets:
    src=SM/rel; bak=ORIG/rel
    if not src.exists(): raise SystemExit('missing '+str(src))
    if not bak.exists():
        bak.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,bak)
    else: shutil.copy2(bak,src)
def read(rel): return (SM/rel).read_text(encoding='utf-8')
def write(rel,s): (SM/rel).write_text(s,encoding='utf-8',newline='\n')
def rep(s,old,new,name,expect=1):
    n=s.count(old)
    if n!=expect: raise SystemExit(f'{name}: expected {expect}, got {n}')
    return s.replace(old,new)
# A. Central eligibility predicate always true (all consumers see eligible).
rel='kofua/kCN.smali'; s=read(rel)
pat=re.compile(r'\.method public static final vYab\(\)Z\n.*?^\s*\.end method',re.S|re.M)
m=pat.findall(s); assert len(m)==1,('vYab',len(m))
body='.method public static final vYab()Z\n    .locals 1\n\n    const/4 v0, 0x1\n\n    return v0\n.end method'
s=pat.sub(body,s,count=1); write(rel,s)
# B. Integrity self-check shortcut: return genuine result without fragile native ART scan.
rel='app/revanced/bilibili/utils/Utils.smali'; s=read(rel)
pat=re.compile(r'\.method public static c\(\)Z\n.*?^\s*\.end method',re.S|re.M)
assert len(pat.findall(s))==1,('Utils.c count',len(pat.findall(s)))
body='.method public static c()Z\n    .locals 1\n\n    const/4 v0, 0x1\n\n    return v0\n.end method'
s=pat.sub(body,s,count=1); write(rel,s)
# C. Unite request: trial + maximum explicit capability mask on non-download.
rel='kofua/oZt.smali'; s=read(rel)
old='''.method public final Rxi(Ljava/lang/String;Lcom/google/protobuf/GeneratedMessageLite;Lcom/google/protobuf/GeneratedMessageLite;Lcom/bilibili/lib/moss/api/MossException;)Lcom/google/protobuf/GeneratedMessageLite;
    .locals 24

    move-object/from16 v0, p4

    move-object/from16 v1, p2

    check-cast v1, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;
'''; new='''.method public final Rxi(Ljava/lang/String;Lcom/google/protobuf/GeneratedMessageLite;Lcom/google/protobuf/GeneratedMessageLite;Lcom/bilibili/lib/moss/api/MossException;)Lcom/google/protobuf/GeneratedMessageLite;
    .locals 25

    move-object/from16 v0, p4

    move-object/from16 v1, p2

    check-cast v1, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;

    # Keep the typed request alive for the reply gate, independent of temporary registers.
    move-object/from16 v24, v1
'''; s=rep(s,old,new,'oZt.Rxi pinned request')
old='''    .method public final kbb(Lcom/google/protobuf/GeneratedMessageLite;)Ljava/lang/Object;
    .locals 3

    check-cast p1, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;
'''.lstrip()
new='''.method public final kbb(Lcom/google/protobuf/GeneratedMessageLite;)Ljava/lang/Object;
    .locals 3

    check-cast p1, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;

    invoke-static {p1}, Lkofua/TrialQuality;->markNeedTrialUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;)V
'''
s=rep(s,old,new,'oZt.kbb insert')
old='''    :cond_7c
    return-object v2
'''.lstrip(); new='''    :cond_7c
    move-object/from16 v0, v24
    invoke-static {v0, v2}, Lkofua/TrialQuality;->makeVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V

    return-object v2
'''.lstrip(); s=rep(s,old,new,'oZt.Rxi insert'); write(rel,s)
# D. Legacy playurl request quality lift, response rewrite before normal return.
rel='kofua/nyy.smali'; s=read(rel)
old='''.method public final Rxi(Ljava/lang/String;Lcom/google/protobuf/GeneratedMessageLite;Lcom/google/protobuf/GeneratedMessageLite;Lcom/bilibili/lib/moss/api/MossException;)Lcom/google/protobuf/GeneratedMessageLite;
    .locals 3

    check-cast p2, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;
'''; new='''.method public final Rxi(Ljava/lang/String;Lcom/google/protobuf/GeneratedMessageLite;Lcom/google/protobuf/GeneratedMessageLite;Lcom/bilibili/lib/moss/api/MossException;)Lcom/google/protobuf/GeneratedMessageLite;
    .locals 4

    check-cast p2, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;

    # p2 is overwritten by the original loopback policy branch; pin the typed request separately.
    move-object v3, p2
'''; s=rep(s,old,new,'nyy.Rxi pinned request')
old='''.method public final kbb(Lcom/google/protobuf/GeneratedMessageLite;)Ljava/lang/Object;
    .locals 1

    check-cast p1, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;
'''.lstrip(); new='''.method public final kbb(Lcom/google/protobuf/GeneratedMessageLite;)Ljava/lang/Object;
    .locals 1

    check-cast p1, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;

    invoke-static {p1}, Lkofua/TrialQuality;->forceHighQualityOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;)V
'''; s=rep(s,old,new,'nyy.kbb insert')
old='''    if-nez p4, :cond_7

    return-object p3
'''.lstrip(); new='''    if-nez p4, :cond_7

    invoke-static {v3, p3}, Lkofua/TrialQuality;->makeVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V

    return-object p3
'''; s=rep(s,old,new,'nyy.Rxi insert'); write(rel,s)
# F. Diagnostic: record which hook instance the RPC engine selects for PlayViewUnite.
rel='kofua/mcO.smali'; s=read(rel)
old='''    if-eqz v4, :cond_2

    :try_start_1
'''.lstrip(); new='''    if-eqz v4, :cond_2

    invoke-static {p0, v4}, Lkofua/TrialQuality;->traceHook(Ljava/lang/String;Ljava/lang/Object;)V

    :try_start_1
'''.lstrip(); s=rep(s,old,new,'mcO selected hook trace'); write(rel,s)
# E. Network metadata: pin WIFI before the network protobuf is serialized into x-bili-network-bin.
rel='kofua/Jzr.smali'; s=read(rel)
old='''    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B
'''.lstrip(); new='''    invoke-static {v0}, Lkofua/TrialQuality;->forceWifiIfTrial(Lcom/bapis/bilibili/metadata/network/Network;)V

    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B
'''; s=rep(s,old,new,'Jzr network insert'); write(rel,s)
print('PATCH OK: eligibility, integrity shortcut, guarded Unite req/reply, guarded legacy req/reply, network = 5 files')