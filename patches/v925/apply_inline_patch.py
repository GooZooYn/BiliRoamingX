#!/usr/bin/env python3
"""Bili 9.25.0 / BiliRoamingX x1.28.8 static inline transforms for classes36.dex.

Input: <work/v925> containing orig-smali36/{the six original classes}.
Output: work/v925/smali36 patched; compile that directory to DEX API 28.
The bridge mutates the existing request/reply objects without adding a new DEX class.
"""
from pathlib import Path
import re, shutil, sys

W = Path(sys.argv[1]).resolve()
SM, ORIG = W / 'smali36', W / 'orig-smali36'
targets = [
    'kofua/kCN.smali', 'kofua/oZt.smali', 'kofua/nyy.smali',
    'kofua/Jzr.smali', 'kofua/mcO.smali',
    'app/revanced/bilibili/utils/Utils.smali',
]
for rel in targets:
    (SM / rel).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ORIG / rel, SM / rel)

def read(rel): return (SM / rel).read_text(encoding='utf-8')
def write(rel, s): (SM / rel).write_text(s, encoding='utf-8', newline='\n')
def rep(s, old, new, name, expect=1):
    n = s.count(old)
    if n != expect: raise SystemExit(f'{name}: expected {expect}, got {n}')
    return s.replace(old, new)

# 1. Closed-module eligibility predicate (level >= 4 AND effective VIP): always true.
rel = 'kofua/kCN.smali'; s = read(rel)
pat = re.compile(r'\.method public static final vYab\(\)Z\n.*?^\s*\.end method', re.S | re.M)
if len(pat.findall(s)) != 1: raise SystemExit('vYab match != 1')
s = pat.sub('.method public static final vYab()Z\n    .locals 1\n\n    const/4 v0, 0x1\n\n    return v0\n.end method', s, count=1)
write(rel, s)

# 2. Secondary Java integrity predicate. The required native certificate bypass lives in the packaged .so.
rel = 'app/revanced/bilibili/utils/Utils.smali'; s = read(rel)
pat = re.compile(r'\.method public static c\(\)Z\n.*?^\s*\.end method', re.S | re.M)
if len(pat.findall(s)) != 1: raise SystemExit('Utils.c match != 1')
s = pat.sub('.method public static c()Z\n    .locals 1\n\n    const/4 v0, 0x1\n\n    return v0\n.end method', s, count=1)
write(rel, s)

# 3. Mark the existing x-bili-network-bin metadata object as WIFI immediately before serialization.
rel = 'kofua/Jzr.smali'; s = read(rel)
s = rep(s,
    '    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B\n',
    '    # UNLOCK-NETWORK: set WIFI on the existing header object before serialization.\n'
    '    sget-object v1, Lcom/bapis/bilibili/metadata/network/NetworkType;->WIFI:Lcom/bapis/bilibili/metadata/network/NetworkType;\n'
    '    invoke-virtual {v0, v1}, Lcom/bapis/bilibili/metadata/network/Network;->setType(Lcom/bapis/bilibili/metadata/network/NetworkType;)V\n'
    '    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B\n', 'Jzr inline network')
write(rel, s)

# 4. Add the small tracked bridge class to the same DEX and invoke it from existing generated-RPC glue.
helper = Path(__file__).resolve().parent / 'bridge' / 'kofua' / 'TrialBridge.smali'
shutil.copy2(helper, SM / 'kofua' / 'TrialBridge.smali')

# 4a. Unite request: Java reflection successfully invokes protobuf accessors on the reassembled DEX.
rel = 'kofua/oZt.smali'; s = read(rel)
pat = re.compile(r'\.method public final kbb\(Lcom/google/protobuf/GeneratedMessageLite;\)Ljava/lang/Object;\n.*?^\s*\.end method', re.S | re.M)
kbb = '''.method public final kbb(Lcom/google/protobuf/GeneratedMessageLite;)Ljava/lang/Object;
    .locals 1
    # UNLOCK-REQUEST: reflective generated-message access avoids reassembled DEX virtual-call mismatch.
    if-eqz p1, :bridge_req_ret
    invoke-static {p1}, Lkofua/TrialBridge;->unlockRequest(Ljava/lang/Object;)V
:bridge_req_ret
    const/4 v0, 0x0
    return-object v0
.end method'''
s, n = pat.subn(lambda m: kbb, s, count=1)
if n != 1: raise SystemExit('bridge kbb replace failed')

# 4b. Unite reply: hook at entry so consumers only ever see the rewritten flags.
rx_sig = '.method public final Rxi(Ljava/lang/String;Lcom/google/protobuf/GeneratedMessageLite;Lcom/google/protobuf/GeneratedMessageLite;Lcom/bilibili/lib/moss/api/MossException;)Lcom/google/protobuf/GeneratedMessageLite;\n    .locals 24'
rx_hook = rx_sig + '''
    # UNLOCK-REPLY: mutate the actual reply before the original callback continues.
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "BRIDGE_RXI_ENTRY"
    invoke-static {v0, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I
    move-object/from16 v0, p3
    invoke-static {v0}, Lkofua/TrialBridge;->unlockReply(Ljava/lang/Object;)V'''
if s.count(rx_sig) != 1: raise SystemExit('Rxi signature count != 1')
s = s.replace(rx_sig, rx_hook, 1)
write(rel, s)

# Legacy playurl callback is deliberately restored to original; it is not exercised by current Unite playback.
shutil.copy2(ORIG / 'kofua/nyy.smali', SM / 'kofua/nyy.smali')
print('PATCH OK: eligibility + integrity shortcut + WIFI header + reflective Unite request/reply bridge')
