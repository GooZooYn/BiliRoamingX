.class public final Lkofua/TrialQuality;
.super Ljava/lang/Object;
.source "TrialQuality.java"

.method public static isEnabled()Z
    .locals 2
    sget-object v0, Lkofua/jnjb;->VDkb:Lkofua/dnab;
    invoke-virtual {v0}, Lkofua/nNob;->BN()Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Ljava/lang/Boolean;
    invoke-virtual {v0}, Ljava/lang/Boolean;->booleanValue()Z
    move-result v0
    return v0
.end method

.method public static markNeedTrialUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;)V
    .locals 1
    if-nez p0, :cond_0
    return-void
    :cond_0
    invoke-static {}, Lkofua/TrialQuality;->isEnabled()Z
    move-result v0
    if-nez v0, :cond_1
    return-void
    :cond_1
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReq;->getVod()Lcom/bapis/bilibili/playershared/VideoVod;
    move-result-object p0
    if-eqz p0, :cond_2
    invoke-virtual {p0}, Lcom/bapis/bilibili/playershared/VideoVod;->getDownload()I
    move-result v0
    if-nez v0, :cond_2
    const/4 v0, 0x1
    invoke-virtual {p0, v0}, Lcom/bapis/bilibili/playershared/VideoVod;->setIsNeedTrial(Z)V
    :cond_2
    return-void
.end method

.method public static makeVipFreeUnite(Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;)V
    .locals 4
    if-nez p0, :cond_u0
    return-void
    :cond_u0
    invoke-static {}, Lkofua/TrialQuality;->isEnabled()Z
    move-result v0
    if-nez v0, :cond_u1
    return-void
    :cond_u1
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->hasQnTrialInfo()Z
    move-result v0
    if-eqz v0, :cond_u2
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->clearQnTrialInfo()V
    :cond_u2
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playerunite/v1/PlayViewUniteReply;->getVodInfo()Lcom/bapis/bilibili/playershared/VodInfo;
    move-result-object v0
    if-nez v0, :cond_u3
    return-void
    :cond_u3
    invoke-virtual {v0}, Lcom/bapis/bilibili/playershared/VodInfo;->getStreamListList()Ljava/util/List;
    move-result-object v0
    if-nez v0, :cond_u4
    return-void
    :cond_u4
    invoke-interface {v0}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v0
    :goto_u_loop
    invoke-interface {v0}, Ljava/util/Iterator;->hasNext()Z
    move-result v1
    if-eqz v1, :cond_u9
    invoke-interface {v0}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Lcom/bapis/bilibili/playershared/Stream;
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/Stream;->hasDashVideo()Z
    move-result v2
    if-eqz v2, :cond_u8
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/Stream;->getStreamInfo()Lcom/bapis/bilibili/playershared/StreamInfo;
    move-result-object v1
    if-eqz v1, :cond_u8
    invoke-virtual {v1}, Lcom/bapis/bilibili/playershared/StreamInfo;->getNeedVip()Z
    move-result v2
    if-eqz v2, :cond_u8
    const/4 v2, 0x0
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/playershared/StreamInfo;->setNeedVip(Z)V
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/playershared/StreamInfo;->setVipFree(Z)V
    :cond_u8
    goto :goto_u_loop
    :cond_u9
    return-void
.end method

.method public static makeVipFreeOld(Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;)V
    .locals 4
    if-nez p0, :cond_o0
    return-void
    :cond_o0
    invoke-static {}, Lkofua/TrialQuality;->isEnabled()Z
    move-result v0
    if-nez v0, :cond_o1
    return-void
    :cond_o1
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;->clearAb()V
    invoke-virtual {p0}, Lcom/bapis/bilibili/app/playurl/v1/PlayViewReply;->getVideoInfo()Lcom/bapis/bilibili/app/playurl/v1/VideoInfo;
    move-result-object v0
    if-nez v0, :cond_o2
    return-void
    :cond_o2
    invoke-virtual {v0}, Lcom/bapis/bilibili/app/playurl/v1/VideoInfo;->getStreamListList()Ljava/util/List;
    move-result-object v0
    if-nez v0, :cond_o3
    return-void
    :cond_o3
    invoke-interface {v0}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v0
    :goto_o_loop
    invoke-interface {v0}, Ljava/util/Iterator;->hasNext()Z
    move-result v1
    if-eqz v1, :cond_o9
    invoke-interface {v0}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Lcom/bapis/bilibili/app/playurl/v1/Stream;
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/Stream;->hasDashVideo()Z
    move-result v2
    if-eqz v2, :cond_o8
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/Stream;->getStreamInfo()Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;
    move-result-object v1
    if-eqz v1, :cond_o8
    invoke-virtual {v1}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->getNeedVip()Z
    move-result v2
    if-eqz v2, :cond_o8
    const/4 v2, 0x0
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->setNeedVip(Z)V
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Lcom/bapis/bilibili/app/playurl/v1/StreamInfo;->setVipFree(Z)V
    :cond_o8
    goto :goto_o_loop
    :cond_o9
    return-void
.end method

.method public static forceWifiIfTrial(Lcom/bapis/bilibili/metadata/network/Network;)V
    .locals 2
    if-eqz p0, :cond_wret
    invoke-static {}, Lkofua/TrialQuality;->isEnabled()Z
    move-result v0
    if-eqz v0, :cond_wret
    sget-object v1, Lcom/bapis/bilibili/metadata/network/NetworkType;->WIFI:Lcom/bapis/bilibili/metadata/network/NetworkType;
    invoke-virtual {p0, v1}, Lcom/bapis/bilibili/metadata/network/Network;->setType(Lcom/bapis/bilibili/metadata/network/NetworkType;)V
    :cond_wret
    return-void
.end method
