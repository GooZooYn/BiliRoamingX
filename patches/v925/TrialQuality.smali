.class public final Lkofua/TrialQuality;
.super Ljava/lang/Object;
.source "TrialQuality.java"

# Always-on local integration helpers for built-in BiliRoamingX 1.28.8 on Bili 9.25.0.
# Only non-download playback is changed; request-side gates protect both request and reply.

.method public static markNeedTrialUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;)V
    .locals 2
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "ENTER_MARK"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-nez p0, :mark_reqnull
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;->getVod()Lcom/bapis/bilibili/playershared/VideoVod;
    move-result-object p0
    if-nez p0, :mark_vodnull
    invoke-virtual {p0}, Lcom/bapis/bilibili/playershared/VideoVod;->getDownload()I
    move-result v0
    if-nez v0, :mark_zero
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "MARK_DOWNLOAD_NONZERO"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:mark_zero
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "MARK_DOWNLOAD_ZERO"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    const/4 v0, 0x1
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/playershared/VideoVod;->setIsNeedTrial(Z)V
    const v1, 0x14fd4
    invoke-virtual {p0, v1}, Lcom/bapis/bilibili/playershared/VideoVod;->setFnval(I)V
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/playershared/VideoVod;->setFourk(Z)V
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "LIVE_UNITE_REQUEST_PATCHED"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:mark_reqnull
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "MARK_REQ_NULL"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:mark_vodnull
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "MARK_VOD_NULL"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
.end method

# Legacy playurl requests use the same explicit quality capability mask as the closed module's advanced branch.
.method public static forceHighQualityOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;)V
    .locals 2
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "ENTER_QUALITY_OLD"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-nez p0, :ret
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->getDownload()I
    move-result v0
    if-eqz v0, :ret
    const v0, 0x14fd4
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->setFnval(I)V
    const/4 v0, 0x1
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->setFourk(Z)V
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "LIVE_OLD_REQUEST_PATCHED"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:ret
    return-void
.end method

# Guard on the typed Unite request; keep the reply rewriter separate so ART verifier sees clean register types.
.method public static makeVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V
    .locals 2
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "ENTER_UNITE_REPLY"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-nez p0, :reply_reqnull
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;->getVod()Lcom/bapis/bilibili/playershared/VideoVod;
    move-result-object v0
    if-nez v0, :reply_vodnull
    invoke-virtual {v0}, Lcom/bapis/bilibili/playershared/VideoVod;->getDownload()I
    move-result v0
    if-nez v0, :reply_zero
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "REPLY_DOWNLOAD_NONZERO"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:reply_zero
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "LIVE_UNITE_REPLY_GUARD_PASS"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    invoke-static {p1}, Lkofua/TrialQuality;->applyVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V
    return-void
:reply_reqnull
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "REPLY_REQ_NULL"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:reply_vodnull
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "REPLY_VOD_NULL"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
.end method

# Unite reply: clear trial counter and mark only restricted DASH streams as VIP-free.
# Never alters quality ids, codec ids, URLs, non-DASH streams, or already free streams.
.method public static applyVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V
    .locals 4
    if-nez p0, :ret_u
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->hasQnTrialInfo()Z
    move-result v0
    if-eqz v0, :cond_u2
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->clearQnTrialInfo()V
:cond_u2
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->getVodInfo()Lcom/bapis/bilibili/playershared/VodInfo;
    move-result-object v0
    if-nez v0, :ret_u
    invoke-virtual {v0}, Lcom/bapis/bilibili/playershared/VodInfo;->getStreamListList()Ljava/util/List;
    move-result-object v0
    if-nez v0, :ret_u
    invoke-interface {v0}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v0
:goto_u_loop
    invoke-interface {v0}, Ljava/util/Iterator;->hasNext()Z
    move-result v1
    if-eqz v1, :cond_u8
    invoke-interface {v0}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Lcom/bapis/bilibili/playershared/Stream;
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/Stream;->hasDashVideo()Z
    move-result v2
    if-eqz v2, :cond_u6
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/Stream;->getStreamInfo()Lcom/bapis/bilibili/playershared/StreamInfo;
    move-result-object v1
    if-nez v1, :cond_u_check
    goto :goto_u_loop
:cond_u_check
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/StreamInfo;->getNeedVip()Z
    move-result v2
    if-eqz v2, :cond_u6
    const/4 v2, 0x0
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/playershared/StreamInfo;->setNeedVip(Z)V
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/playershared/StreamInfo;->setVipFree(Z)V
    const-string v2, "BiliRoamingX-Unlock"
    const-string v3, "LIVE_UNITE_DASH_FLIPPED"
    invoke-static {v2, v3}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:cond_u6
    goto :goto_u_loop
:cond_u8
    const-string v2, "BiliRoamingX-Unlock"
    const-string v3, "LIVE_UNITE_REPLY_DONE"
    invoke-static {v2, v3}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:ret_u
    return-void
.end method

# Legacy playurl reply wrapper with the same non-download gate.
.method public static makeVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V
    .locals 2
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "ENTER_OLD_REPLY"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-nez p0, :ret
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReq;->getDownload()I
    move-result v0
    if-eqz v0, :ret
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "LIVE_OLD_REPLY_GUARD_PASS"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    invoke-static {p1}, Lkofua/TrialQuality;->applyVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V
:ret
    return-void
.end method

# Legacy reply: clear anti-abuse markers and mark only restricted DASH streams VIP-free.
.method public static applyVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V
    .locals 4
    if-nez p0, :ret_o
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;->clearAb()V
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;->getVideoInfo()Lcom/bapis/bilibili/app/playurl/v1/VideoInfo;
    move-result-object v0
    if-nez v0, :ret_o
    invoke-virtual {v0}, Lcom/bapis/bilibili/app/playurl/v1/VideoInfo;->getStreamListList()Ljava/util/List;
    move-result-object v0
    if-nez v0, :ret_o
    invoke-interface {v0}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v0
:goto_o_loop
    invoke-interface {v0}, Ljava/util/Iterator;->hasNext()Z
    move-result v1
    if-eqz v1, :cond_o8
    invoke-interface {v0}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Lcom/bapis/bilibili/app/playurl/v1/Stream;
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/Stream;->hasDashVideo()Z
    move-result v2
    if-eqz v2, :cond_o6
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/Stream;->getStreamInfo()Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;
    move-result-object v1
    if-nez v1, :cond_o_check
    goto :goto_o_loop
:cond_o_check
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->getNeedVip()Z
    move-result v2
    if-eqz v2, :cond_o6
    const/4 v2, 0x0
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->setNeedVip(Z)V
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->setVipFree(Z)V
    const-string v2, "BiliRoamingX-Unlock"
    const-string v3, "LIVE_OLD_DASH_FLIPPED"
    invoke-static {v2, v3}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:cond_o6
    goto :goto_o_loop
:cond_o8
    const-string v2, "BiliRoamingX-Unlock"
    const-string v3, "LIVE_OLD_REPLY_DONE"
    invoke-static {v2, v3}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:ret_o
    return-void
.end method

# The module serializes request metadata into x-bili-network-bin; advertise WIFI for compatibility.
.method public static forceWifiIfTrial(Lcom/bapis/bilibili/metadata/network/Network;)V
    .locals 2
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "ENTER_NETWORK"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-nez p0, :wifi_null
    sget-object v0, Lcom/bapis/bilibili/metadata/network/NetworkType;->WIFI:Lcom/bapis/bilibili/metadata/network/NetworkType;
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/metadata/network/Network;->setType(Lcom/bapis/bilibili/metadata/network/NetworkType;)V
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "LIVE_NETWORK_WIFI_SET"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    return-void
:wifi_null
    const-string v0, "BiliRoamingX-Unlock"
    const-string v1, "WIFI_NULL_GUARD"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:ret_w
    return-void
.end method
.method public static traceHook(Ljava/lang/String;Ljava/lang/Object;)V
    .locals 2
    if-nez p1, :ret_trace
    invoke-virtual {p1}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v1
    invoke-virtual {v1}, Ljava/lang/Class;->getName()Ljava/lang/String;
    move-result-object v1
    const-string v0, "BiliRoamingX-Unlock"
    invoke-static {v0, v1}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
:ret_trace
    return-void
.end method
