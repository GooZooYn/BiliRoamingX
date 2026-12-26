# v9.25.0 / x1.28.8：真实播放 RPC 动态路径补充证据（2026-12-27）

## 结论修正

此前“最终诊断日志没有 mcO 路由类名，所以真实播放不经过 mcO.XEv / oZt.Rxi”的推断证据不足，现撤回该推断。对干净的稳定归档包附加只读 Frida 入口 Hook 后，真实点击首页普通推荐卡片观察到 mcO.XEv 和 oZt.Rxi 均被调用，且 Rxi 收到非空请求与回复。失败发生在后续实际改写/参数传递，不是入口未被选中。

## 动态证据

- 环境：MuMu Android 15 x86_64，稳定归档包 SHA256 F1F674C0673EB5717D3E9A99CC6CB9266612CF6CAB57DABAA7DF65CD876CAA81，pid 36996。
- Frida 17.17 只读入口包装（不替换业务实现、不修改消息），记录日志见 frida-rxi-trace-20261227.json。
- 真实点击后 mcO.XEv 记录：path=/bilibili.app.viewunite.v1.View/View bytes=2177；随后 path=/bilibili.app.playerunite.v1.Player/PlayViewUnite bytes=437，observer=com.bilibili.rpc.ignet.RpcStreamObserver。
- 同一次请求：kbb 收到 com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq；Rxi 收到 path=/bilibili.app.playerunite.v1.Player/PlayViewUnite、req=PlayViewUniteReq、reply=PlayViewUniteReply、exception=null。
- Rxi 调用栈：kofua.oZt.Rxi ← kofua.Jzr.igr(Unknown Source:149) ← kofua.Rss.igr(Unknown Source:84) ← kofua.Ygl.run(Unknown Source:316) ← ThreadPoolExecutor。
- 入口非空并不等于解锁生效：本次现象只限入口观察；Frida 包装转发后原方法内派生的日志仍为空参，不能把 Frida 入口实参当成真实字节已改写或服务端授予特权的证据。

## 归档实验包自检反证

- 稳定归档包无 Frida 时，首页点击普通推荐卡片进入 UnitedBizDetailsActivity，logcat 仅有 ENTER_MARK → MARK_REQ_NULL → ENTER_UNITE_REPLY → REPLY_REQ_NULL，无任何 LIVE_*。
- 将助手改为先校验 reply 实参再记录日志、且回复改写不依赖 req 的对照构建：logcat 只有 MARK_REQ_NULL 与 REPLY_NULL；说明归档包注入 helper 的真实实参为空，单纯调整日志顺序或去除回复侧 req 门控未修复。
- 最近候选 work/v925/build/trace-rxi6-signed.apk（SHA256 A72FF7C8C5F244C7681D09403AC2EB48866736E6E66CEC216F0EDA3AA576B656）清洁安装可启动，但真实播放日志出现 ResolveAndPlayPlayable: Resolve failed / BusinessException: Attempt to invoke virtual method java.lang.Class java.lang.Object.getClass() on a null object reference，栈经 iOv.igr → Jzr.igr → Rss.igr → Ygl.run。此候选只作诊断，不升级为交付；归档包仍为稳定旧实验 APK。
- 多个新编译classes42在覆盖安装后出现 libbiliroamingx.so pc 0x1b640 Houdini SIGSEGV，卸载重装可避免部分实例；稳定性原因未闭环。不得将覆盖安装后的存活或 Frida 注入效果作为成品验收。

## 仍未完成

- 真实请求的 isNeedTrial/fnval/fourk 字段实际修改并进入发送字节，未证成。
- 真实回复的 QnTrialInfo/needVip/vipFree 改写并影响播放，未证成。
- 因此不能宣称实际无限试用或会员画质解锁。稳定归档包保持“实验构建”定位。