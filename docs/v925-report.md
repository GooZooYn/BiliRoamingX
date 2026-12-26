# 哔哩漫游X x1.28.8 / 哔哩哔哩 9.25.0 直改实验报告

## 1. 交付结论

最终归档产物是 [dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk](../dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk)，260,929,069 bytes，SHA-256 `F1F674C0673EB5717D3E9A99CC6CB9266612CF6CAB57DABAA7DF65CD876CAA81`。它基于用户提供的闭源 1.28.8 APK，**没有替换成旧版或 LSPosed 模块**；重签证书为本机测试证书 CN=BiliRoamingX-LocalPatch。

**定位：可运行的实验构建，不是所有解锁功能均已验收的成品。** 已验证重签后的 native 签名自校验旁路让应用穿过原版 clean-exit(0) 退出点；最终版在全新安装和重启后的 MuMu Android 15 上正常显示匿名首页、打开并播放真实推荐视频、无 Java VerifyError 或应用自杀。资格谓词和 native 校验旁路已进包。协议侧的试用/画质改写助手虽已接入并被调用，但运行时日志显示真实调用进入助手时请求参数为空，且实际 PlayViewUnite 路径没有路由到被修改的 oZt 钩子，因此**不能宣称无限试用会员画质或全等级画质限制解除已生效**。最终包保留了 BiliRoamingX-Unlock 诊断日志，便于复核这一未完成项。

## 2. 样本与基线

- 用户提供样本：哔哩哔哩 9.25.0 versionCode 9250300，闭源 BiliRoamingX x1.28.8，tv.danmaku.bili；归档于 samples/（不进 Git）。
- 原包：259,134,763 bytes，单机拷贝 SHA-256 E7D97E846194166B6F93D30695A7ABA895AA6B44FCC4C3BB2F9CA9D0F6FD7F40；原签证书 SHA-256 4ac19c0edb79427fa4f31b71dc32f362336e6f5e56b1fdfcde639b30176a7f08。
- 模拟器：MuMu 127.0.0.1:16384，Android 15 x86_64，root；应用未登录任何账号，界面显示“登录”。

## 3. 根因：重签后 native 自校验导致 clean exit(0)

证据详见 [V925 native findings](v925-native-findings.md)。

1. 纯重编译无语义 DEX、仅换测试签名的原样DEX对照包，以及带业务补丁候选，均在通过隐私同意后数秒被 Zygote 记为 exited cleanly(0)；原签原包同机同流程持续存活。
2. 新版原生 libbiliroamingx.so 本身不导入 exit/_exit/exit_group；其 fcn.0xe96c 直接解析 APK Signing Block v2，把签名者证书 MD5 与硬编码 d6cd98a96eee91706e8689ddffb9bf68 比较。重签后不等，置 w20=0，根本不调用 Java Utils.c()，因此只把 Utils.c 改成恒 true无效。
3. 修复：原生文件偏移 0x14550 的 mov w20,wzr（F4 03 1F 2A）改为 mov w20,#1（34 00 80 52）。补丁后 so SHA-256 FEB289DF9CD9C59DE052DF4744BC97C544E20DD57A5A73B8C75599F75B89D75B。该补丁只让宿主校验视重签为通过；首轮 Fix 后匿名首页稳定且能实际打开视频，证明清退问题消除。

## 4. 已集成改动

| 文件/位置 | 改动 | 动态验收状态 |
|---|---|---|
| classes36 的 kofua.kCN.vYab()Z | 恒返回 true，使资格谓词消费者按已解锁处理 | 静态确定；未登录账号无4级会员却可正常进入首页播放；未证明所有会员功能均由此生效 |
| native libbiliroamingx.so 0x14550 | 证书MD5比较后的失败分支改为成功状态 | 已实机对照；修复 clean exit |
| classes36 的 app.revanced.bilibili.utils.Utils.c()Z | 恒返回 true，保留作为 Java验签捷径 | 进包；native旁路成功后该捷径不一定是实际路径 |
| classes36 kofua.oZt.kbb / nyy.kbb | 注入非下载请求质量掩码 fnval=0x14fd4、fourk=true；Unite另设isNeedTrial=true | 仅静态编译；真实PlayViewUnite的kbb命中为空参数路径，不能计为生效 |
| classes36 kofua.oZt.Rxi / nyy.Rxi | 注入带请求非下载守卫的回复改写，清QnTrialInfo/clearAb，对受限DASH置needVip=false、vipFree=true | 仅静态编译；最终真实调用日志为空参数路径，未观察到成功改写 |
| classes36 kofua.Jzr | x-bili-network-bin序列化前强制NetworkType.WIFI | 仅见空Network调用；未证明命中真实播放头，不能计入已生效 |
| classes42 kofua.TrialQuality | 新增always-on助手、包装器、诊断日志；无独立UI开关 | ART加载并进入入口；目标改写未走到应用分支 |

源码级补丁与诊断：work/v925/helper/kofua/TrialQuality.smali、work/v925/apply_patch.py、work/v925/variants/pack_variant.py（work被.gitignore忽略，归档关键报告和最终清单在Git中）。

## 5. 实机验收与反证

### 已确认

- 全新卸载重装最终 F1F6…APK，仍为本地测试证书；设备重装后读取 base.apk SHA-256 与发行文件一致（f1f674…aa81）。冷启动到闭源首次说明，手动“了解”→宿主隐私提示→同意→拒绝通知权限→偏好页“暂不选择”→匿名首页正常加载推荐内容。截图见 [首页](../evidence/v925/home.png)、[说明后的宿主隐私提示](../evidence/v925/privacy-after-welcome.png)。
- 匿名首页打开真实视频，详情正常显示评论/作者/互动栏与视频画面（[实际播放](../evidence/v925/playing.png)）；应用进程持续存活数分钟，没有旧候选的 VerifyError FATAL 或 Zygote exited cleanly(0)。
- 修复期间曾出现一次 VerifyError：nyy.Rxi后段复用了保存请求的寄存器 p2，导致类型变成 Object。已将请求对象另存到新增局部寄存器 v3（oZt.Rxi同理用v24保留），重建后真实播放未再出现 VerifyError。
- Frida插桩曾引起 frida-agent 自身递归栈溢出（backtrace 512帧均在 /memfd:frida-agent-64.so）及之后BiliBootProtector安全模式；这是测试工具问题，不计成最终APK崩溃。最终验收进程未附加Frida。

### 未完成／反证

- 最终诊断版在真实点击推荐视频后，logcat标签 BiliRoamingX-Unlock 仅出现 ENTER_MARK → MARK_REQ_NULL、ENTER_UNITE_REPLY → REPLY_REQ_NULL；没有出现 LIVE_UNITE_REQUEST_PATCHED、LIVE_UNITE_DASH_FLIPPED、LIVE_UNITE_REPLY_DONE。重装、重启、多个视频复测一致。
- 网络助手只打印 ENTER_NETWORK → WIFI_NULL_GUARD；未见 LIVE_NETWORK_WIFI_SET。jzr注入点疑似非真实播放头路径。
- mcO.XEv加入路由诊断后，播放期间未观察到所选Hook类名，表明当前版本实际RPC/播放管线没有按预期调用所修改的oZt/nyy入口。日志证据存于 [diagnostics-observed.md](../evidence/v925/diagnostics-observed.md)、[final-runtime.txt](../evidence/v925/final-runtime.txt)。
- 未登录真实大会员测试账号，无服务端抓包，无4K/HDR/1080P+或无限试看次数测量。删除门禁可能放行了依赖资格判断的其它功能，但无法保证全部安全。
- 原生补丁仅针对此样本字节偏移和MuMu/Houdini环境；测试签名只可侧载本机，不能覆盖官方原签。

## 6. 队友分工与审查

- web-recon：开源最后版、闭源1.28.x限制和旧TrialVipQuality语义调研。
- static-dex：9.22版门禁与旧试用定位；本轮亲自/静态脚本定位1.28.8类结构并构造诊断。
- native-re：独立完成新版so新旧对比、字符串仿真、证书MD5计算、验证fcn.e96c和两种最小补丁字节；报告v925-native-findings.md。其“退出由上层消费失败结果”判断经设备对照验证的是clean exit触发；最终具体Java退出调用未完整证明，但native A补丁消除退出是实测。
- reviewer-925：独立只读审查首版Java方案，发现isEnabled死代码、回复缺少非下载门禁、fnval强制属于扩大范围、重编译缺DEBUG_INFO。回复门禁及死代码已修；fnval作为用户“去画质限制”需求保留并披露；重编译风险由无语义重编译对照与最终真机验证覆盖。
- 历史verified LSPosed模块仍保留在dist/BiliUnlock-LSPosed-1.0.0.apk，是旧9.22环境的另一路线，不是本次1.28.8结果。

## 7. 复现与文件组织

- 最终发行APK在 dist/；旧9.22内置试验包归入 dist/archive/，勿混用。
- 校验清单 dist/SHA256SUMS.txt。
- 新报告与native证据入库；samples/work/reference等大文件与本地测试keystore不入库。
- 本实验未达到“无限试用/全画质实际生效”的验收门，后续应沿RpcEngine/IGNET真实入口做字节级请求响应拦截，或回到已验证的LSPosed路线开发适配1.28.8的模块。
## 8. 2026-12-27 补充动态复核（结论更新）

本轮对稳定实验包做只读 Frida 入口追踪，修正了此前“实际播放不经过 mcO.XEv / oZt.Rxi”的判断：落地页点击普通推荐卡片后，mcO.XEv 确实收到 `PlayViewUnite`（437 字节），随后 oZt.kbb 收到非空 PlayViewUniteReq，oZt.Rxi 收到非空 PlayViewUniteReply、请求对象及空异常；调用栈为 oZt.Rxi ← Jzr.igr ← Rss.igr ← Ygl.run。因此后续工作应聚焦于修复真实非空消息上的改写与参数传递，而不是继续寻找另一个 RPC 入口。

对照结果仍未通过验收：稳定归档包无 Frida 时只输出请求/回复空参日志；改为先校验再记日志、或让回复改写只依赖 reply 的助手后，仍只有 MARK_REQ_NULL/REPLY_NULL。重编 classes36 的诊断候选 trace-rxi6 清洁安装可启动，但真实播放出现 ResolveAndPlayPlayable 的 BusinessException（对 null 调 getClass），仅作失败实验，不作交付。新助手覆盖安装还观察到 libbiliroamingx.so +0x1b640 原生 SIGSEGV，卸载重装可消除部分实例，根因未明。

- 只读动态摘录与结论边界：[dynamic-rxi-trace-20261227.md](../evidence/v925/dynamic-rxi-trace-20261227.md)
- 原始 Frida 跟踪：[frida-rxi-trace-20261227.json](../evidence/v925/frida-rxi-trace-20261227.json)
- 发行实验APK字节未变（SHA256 F1F674C0673EB5717D3E9A99CC6CB9266612CF6CAB57DABAA7DF65CD876CAA81）；设备已恢复安装该归档包。
- 当前仍只能判为实验：没有 LIVE_* 业务改写日志或字段读回/抓包能证明请求实际发送时带有试用/画质掩码、回复实际给会员流去锁。无限试用、画质解锁与完整验收门仍未达成。