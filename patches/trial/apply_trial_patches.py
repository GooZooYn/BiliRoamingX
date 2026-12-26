from pathlib import Path
import shutil, sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
SM=ROOT/"smali35"; ORIG=ROOT/"orig-smali"
rel_targets=["kofua/nNob.smali","kofua/UuI.smali","kofua/Aob.smali","kofua/jnjb.smali","kofua/HG.smali","kofua/OIi.smali","app/revanced/bilibili/settings/fragments/CustomizePlayerFragment.smali"]
for rel in rel_targets:
    src=SM/rel; bak=ORIG/rel
    if not src.exists(): raise SystemExit("missing "+str(src))
    if not bak.exists():
        bak.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,bak)
    else:
        shutil.copy2(bak,src)   # always restart from pristine decoded smali
def read(rel): return (SM/rel).read_text(encoding="utf-8")
def write(rel,s): (SM/rel).write_text(s,encoding="utf-8")
def rep(s,old,new,name,expect=1):
    n=s.count(old)
    if n!=expect: raise SystemExit(f"{name}: expected {expect} matches, got {n}")
    return s.replace(old,new)
# A. preserve gateoff: nNob.BN skips Xxo qualification, parent disable still wins
s=read("kofua/nNob.smali")
old="    :cond_0\n    invoke-static {}, Lkofua/xEab;->Xxo()Z\n\n    move-result v0\n\n    if-nez v0, :cond_1\n"
new="    :cond_0\n    invoke-static {}, Lkofua/xEab;->Xxo()Z\n\n    move-result v0\n\n    goto :cond_1\n"
s=rep(s,old,new,"nNob.BN gateoff"); write("kofua/nNob.smali",s)
# B. UuI.kycb request: isNeedTrial=true only when switch enabled, not download
s=read("kofua/UuI.smali")
old="    invoke-virtual {p0}, Lcom/bapis/bilibili/playershared/VideoVod;->getDownload()I\n\n    const/4 p0, 0x0\n"
new="    invoke-virtual {p0}, Lcom/bapis/bilibili/playershared/VideoVod;->getDownload()I\n\n    invoke-static {p1}, Lkofua/TrialQuality;->markNeedTrialUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;)V\n\n    const/4 p0, 0x0\n"
s=rep(s,old,new,"UuI.kycb trial request"); write("kofua/UuI.smali",s)
# C. UuI.vuD response: mutate only on non-download abundant reply path
s=read("kofua/UuI.smali")
old="    if-nez v0, :cond_72\n\n    invoke-virtual/range {v17 .. v17}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->getPlayArc()Lcom/bapis/bilibili/playershared/PlayArc;\n"
new="    if-nez v0, :cond_72\n\n    invoke-static/range {v17 .. v17}, Lkofua/TrialQuality;->makeVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V\n\n    invoke-virtual/range {v17 .. v17}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->getPlayArc()Lcom/bapis/bilibili/playershared/PlayArc;\n"
s=rep(s,old,new,"UuI.vuD trial response"); write("kofua/UuI.smali",s)
# D. Aob.vuD old playurl response: apply when reply non-null and request download==0
s=read("kofua/Aob.smali")
old="    invoke-virtual {p2}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->getDownload()I\n\n    move-result p0\n\n    if-nez p0, :cond_0\n"
new="    invoke-virtual {p2}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->getDownload()I\n\n    move-result p0\n\n    if-nez p0, :tq_old_skip\n\n    invoke-static {p3}, Lkofua/TrialQuality;->makeVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V\n\n    :tq_old_skip\n    if-nez p0, :cond_0\n"
s=rep(s,old,new,"Aob.vuD trial response"); write("kofua/Aob.smali",s)
# E. HG header builder: x-bili-network-bin network.type -> WIFI when trial switch enabled
s=read("kofua/HG.smali")
old="    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B\n"
new="    invoke-static {v0}, Lkofua/TrialQuality;->forceWifiIfTrial(Lcom/bapis/bilibili/metadata/network/Network;)V\n\n    invoke-virtual {v0}, Lcom/bapis/bilibili/metadata/network/Network;->toByteArray()[B\n"
s=rep(s,old,new,"HG forceWifi header"); write("kofua/HG.smali",s)
# F. CustomizePlayerFragment: show category_unstable instead of hiding it
s=read("app/revanced/bilibili/settings/fragments/CustomizePlayerFragment.smali")
old="    invoke-virtual {p1, p2}, Landroidx/preference/Preference;->setVisible(Z)V\n"
new="    const/4 p2, 0x1\n\n    invoke-virtual {p1, p2}, Landroidx/preference/Preference;->setVisible(Z)V\n"
s=rep(s,old,new,"CustomizePlayer show unstable"); write("app/revanced/bilibili/settings/fragments/CustomizePlayerFragment.smali",s)
# G. OIi settings search: treat key as not equal to trial key so entry is not filtered
s=read("kofua/OIi.smali")
old="    invoke-static {v6, v7}, Lkofua/dfA;->kycb(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n    move-result v6\n\n    if-nez v6, :cond_33\n"
new="    invoke-static {v6, v7}, Lkofua/dfA;->kycb(Ljava/lang/Object;Ljava/lang/Object;)Z\n\n    const/4 v6, 0x0\n\n    if-nez v6, :cond_33\n"
s=rep(s,old,new,"OIi search unhide trial"); write("kofua/OIi.smali",s)
print("PATCH OK: 7 files patched from pristine backups")
