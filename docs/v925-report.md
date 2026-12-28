# v9.25.0 / x1.28.8 本地解锁与画质试验报告

> 修订：R-04 兼容性修复后的研究构建；复验日期 2026-12-28（Asia/Shanghai）。  
> 交付 APK：dist/Bili-v9.25.0-x1.28.8-unlock-research.apk（不进入 Git）。  
> **结论：本地安装、启动与普通播放可用；真实 Unite 请求对象在桥接返回前被改写并读回；生产回复桥接对内存合成的受限消息通过测试。没有取得真实会员画质媒体，真实 HDR/4K、无限次试看或消除弹窗仍为 candidate，不是已恢复的成品承诺。**

## 1. 任务、样本与最终产物

目标是在本人提供的闭源宿主上移除“等级 4 且大会员”的本地使用条件，并研究恢复旧版试看画质改写。开源上游仅用于对照机制；最终研究对象是 Android 宿主 APK。

| 对象 | 身份 | SHA-256 |
|---|---|---|
| 原始宿主 | samples/Bili-v9.25.0-x1.28.8@bb_show.apk；259,134,763 B | e7d97e846194166b6f93d30695a7aba895aa6b44fcc4c3bb2f9ca9d0f6fd7f40 |
| 研究 APK | dist/Bili-v9.25.0-x1.28.8-unlock-research.apk；260,924,914 B | **47ebdefc4c7b1d0222c72b2d13d3ad6f7e6cd2a3c1e56b14f243cf3b6e81341a** |
| 重汇编 classes36 | 8,987,924 B，11,361 类 | 2b46d88311f89b32bad3c136b2a9e265139ff84f49c1322ea012e5df93f0bd52 |
| 原 libbiliroamingx.so | arm64-v8a；193,208 B | f982628fbd24bf8ad2077a41751b32bf4ec1f7cfd1863e6912281d9cb4bdabde |
| 修改后同库 | arm64-v8a；193,208 B | feb289df9cd9c59de052df4744bc97c544e20dd57a5a73b8c75599f75b89d75b |
| 本地测试签证书 | CN=BiliRoamingX-LocalPatch, O=LocalTest, C=CN | c18e2629056613af358a52df20ff279860e089f8a1cce3aebfbeb1e52ee61f5d |

最终包相对原 ZIP 只替换 classes36.dex 与 arm64-v8a/libbiliroamingx.so，并新增本地签名条目。classes36 是**整 dex 重新汇编**，只新增 kofua.TrialBridge 类，不包含旧 TrialQuality 或早期诊断类；这不等于字节级最小改动。研究 APK 与历史 v9.22/LSPosed 模块是分开的产物。旧 38f7…APK、旧 classes36 034a…及旧截图均已被本次修订取代。

## 2. 最终实现及具体语义

1. **资格谓词**：将 kofua.kCN.vYab() 静态固定为 true；另一个本地校验谓词 app.revanced.bilibili.utils.Utils.c() 固定为 true。运行中已反射读回。只证明这两个客户端谓词返回 true，不证明 kCN.vYab 是唯一门控或服务器放宽了账号等级、会员权益。
2. **原生证书旁路**：对原始库文件偏移 0x14550 的四字节 F4 03 1F 2A（mov w20, wzr）改为 34 00 80 52（mov w20, #1）。结果由该样本、原始库哈希和目标字节强校验；脚本为 patches/v925/make_native_lib.py，实际 Capstone 解码及最终库哈希已核对。它解除这一层原生证书绑定，不表示其他保护消失。测试签名与原厂不同。
3. **实时 Unite 请求**：kofua.oZt.kbb 委托给 TrialBridge.unlockRequest。仅若 getVod() 是非空 VideoVod，则反射写入 setIsNeedTrial(true)、setFnval(0x14fd4 = 85972)、setFourk(true)，保留 download 原值并读回。与独立审查指出的 R-04 相关，修订版补回原 kbb 的 getMutableExtraContentMap().put("is_need_view_info","true") 和 getVod().getDownload() 调用点。两项在独立于主改写的兼容 try/catch 中顺序执行、共用一个隔离块，异常仅记日志；getDownload 是只读方法，这里恢复的是调用点而非状态写入。它仍是整体委托，未完整复制原方法所有条件分支（包括原 lwo.PSV.igr→NPv/muo 路径及 HPP 条件）、额外配置和埋点，属于中风险余项。
4. **实时 Unite 回复**：kofua.oZt.Rxi 一进入就调用 TrialBridge.unlockReply(p3)，在宿主处理前改写。若回复持有 QnTrialInfo 则清除；对 hasDashVideo、hasMultiDashVideo 或 hasSegmentVideo 为真且 needVip==true 的流写 needVip=false、vipFree=true；不写 URL、不生成密钥、不动普通免费档、不改无内容的 CONTENT_NOT_SET 占位流。VERIFY 是：回复只在这一客户端标志层被改写，未覆盖计时器、下载器、试看原因、其他鉴权、CDN 或 DRM。
5. **网络元数据**：kofua.Jzr 在 Network.toByteArray 前强制 Network.type=WIFI，作用于全局 RPC 元数据而非只播放。此功能随最终包发布，但没有抓包或服务器反馈证明其必要性与跨接口安全性。
6. **旧 playurl 路径**：nyy 的 PlayViewReq/Reply 保持原版；启动器实际走 Unite，不把结论外推到未触发的旧接口或特殊请求。

源码与构建：patches/v925/bridge-src/kofua/TrialBridge.java、bridge/kofua/TrialBridge.smali、apply_inline_patch.py、make_native_lib.py、pack_inline.py、patches/v925/README.md。

## 3. 证据与结论

### E-001 产物、原生字节与本地安装

最终 ZIP 经 zipalign -f -p 4、apksigner v2/v3 签名，单 signer 为上述本地证书；apksigner verify 显示 v1=false、v2=true、v3=true、v3.1=false、v4=false。包里 classes36 与构建输出 work/v925/variants/final-clean3-classes36.dex 同摘要，最终打包文件为 work/v925/build/final-clean3-signed.apk；无编号前缀的旧 work/v925/build/final-clean-signed.apk 属于已淘汰的 38f7…候选，不用于交付。native 库与独立解码的字节补丁同摘要。用 adb 卸载旧包再全新安装研究 APK，设备 base.apk 实算为 47ebdefc…341a。清空旧进程后冷启动 tv.danmaku.bili/.MainActivityV2，首次处理使用说明、隐私与通知弹层后进入匿名首页；本次 MuMu 重装后的活动应用虚拟屏为 wm display 41，PID **53026**。独立审查另确认未改变的 23,259 个归档条目保持一致、只有两载荷不同、新增唯一类为 TrialBridge。

复现：Get-FileHash dist/Bili-v9.25.0-x1.28.8-unlock-research.apk -Algorithm SHA256；apksigner verify --verbose --print-certs 该 APK；python patches/v925/make_native_lib.py .；adb install 该 APK。display 编号会随重装变化，不能机械复用 41。

### E-002 最终安装的纯 logcat 真实播放

证据 evidence/v925/final-clean-runtime.txt。没有 Frida 附加时清空 logcat，在匿名首页点普通推荐视频，约 12 秒后活动页为 UnitedBizDetailsActivity，PID 53026 仍在运行，随后截图。日志保留下列应用自报事件：

    BRIDGE_REQ vod=true
    BRIDGE_REQ_OK trial=true fnval=85972 fourk=true
    BRIDGE_REQ_COMPAT extraSet=true download=0
    BRIDGE_RXI_ENTRY
    BRIDGE_REPLY_OK hasQn=false cleared=false total=5 media=2 changed=0

该摘录捕获窗口内应用桥接日志无 ERR/FATAL/VerifyError（error-bridge 分支没有触发）。这证明最终包 kbb、Rxi 确实进入真实业务路径，真实请求对象被改字段并在桥接内读回，兼容副作用成功设置 extra 并读取原 download=0；最终真实回复仅检查到 5 条流、2 条带视频负载，changed=0，未观察到崩溃。**注意这是应用自报的脱敏日志，不是独立抓包；它不证明序列化后发送到服务端的字节、服务端是否接受新字段或视频实际画质。** 截图见 evidence/v925/final-clean-home.png、final-clean-playing.png。

复现（重装后替换实际 display）：adb logcat -c；adb shell input -d 41 tap 180 330；adb logcat -d -v time | Select-String 'BiliRoamingX-Unlock.*BRIDGE_|FATAL EXCEPTION|VerifyError'。

### E-003 最终安装运行时谓词

纯 logcat 之后，以只读 Frida 对同 PID 读取，evidence/v925/check-methods-final.json：kCN.vYab=true、Utils.c=true。第三行 oZt ERR TypeError: not a function 是该检查脚本对 oZt 的附加访问出错，未产生任何 oZt 方法结果，本报告不采用该行证明桥接；桥接调用由 E-002 证明。此探针不影响 E-002 采集时的无附加状态，也不把谓词 true 当作画质成功。

复现：先启动本地 frida-server-17，再 D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe work/v925/run_check_methods.py 53026。

### E-004 生产回复桥接的合成消息自测

evidence/v925/synth-selftest.json、evidence/v925/check-methods-final.json，以及实机恢复的 BRIDGE_REQ_COMPAT 日志。用只读 Frida 直接调用最终安装里的生产 TrialBridge.unlockRequest/unlockReply，参数是 Java/Kotlin 构造器在内存中合成的 protobuf，不是官方网络响应。ok=true。

| 合成对象 | 调用前 | 调用生产函数后 |
|---|---|---|
| 请求 | trial=false, fnval=272, fourk=false, download=0 | trial=true, fnval=85972, fourk=true, download=0；再次调用保持同值 |
| DASH q125 | hasDashVideo=true, needVip=true, vipFree=false | needVip=false, vipFree=true |
| 免费 DASH q80 | hasDashVideo=true, needVip=false | 不变 |
| MULTI_DASH q116 | hasMultiDashVideo=true, needVip=true | needVip=false, vipFree=true |
| SEGMENT q112 | hasSegmentVideo=true, needVip=true | needVip=false, vipFree=true |
| 占位 q112 | CONTENT_NOT_SET 无视频负载、needVip=true | 保持原样 |

带 QnTrialInfo 的合成回复处理后 hasQnTrialInfo=false，changed=3，第二次调用 changed=0；无视频负载的占位保持；请求再次调用幂等。部分合成路径也有 BRIDGE_REPLY_OK 日志留证。此实验覆盖本地分支、三类视频载体、幂等性和保守性，q125/q116/q112 是测试档位，不是已经拿到或解码的会员媒体。

复现：先编译并在设备运行匹配的 synth_selftest_bundle.js（其构建源码在被忽略的 work/v925，当前交付只保存结果快照），再 D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe work/v925/run_synth.py 53026。

### E-005 真实匿名响应的反证与证据边界

最终纯日志只自报真实回复 total=5/media=2/changed=0；结合此前对不同插桩构建的只读 Frida 探针，实际观察到的匿名 UniteReply 的 topQuality=32、qnTrial=false。有限表达的 q80/q64 为无负载，只有普通 q32/q16 是 DASH；q112 带 needVip=true 但 hasDash/hasMultiDashVideo/hasSegmentVideo 全 false、ContentCase=CONTENT_NOT_SET、播放标识为空，不是可取流的会员视频。download=1 的观察没有产生更好的流。原始矩阵 evidence/v925/matrix-A.json、B、D、E、F、G 可完整解析；C 因探针每行截断只可作前缀参考。这些是**旧插桩构建上的历史观察，不归为最终 APK 的行为**；最终结论由 E-002/E-004 约束。

因此，**本地谓词去门控、真实请求对象改写和生产桥接的合成受限流处理已验证；匿名真实响应没有受限 DASH 媒体，真实会员画质端到端为 candidate。** 未登录账号，未做会员/非会员 A/B，也没有真实 HDR/4K、试看次数、计时、弹窗、切集、下载或 DRM 成功证据。

### F 编号结论

- **F-001 / validated，仅本地构件**：最终 APK 构建/签名身份一致、可全新安装冷启动；kCN.vYab 与 Utils.c 返回 true；真实 Unite 请求对象经生产桥接写为 trial/fnval/fourk 并读回，且触发回复入口。E-001、E-002、E-003。服务端接受及最终 wire 字节未验证。
- **F-002 / validated，仅合成消息**：生产回复桥接清 QnTrialInfo，对三类带负载且受限视频流写非 VIP 标志，免费档与空占位不变，重复调用幂等。E-001 静态源码、E-004 动态自测。
- **F-003 / candidate**：若官方接口向测试账号下发真实受限媒体且播放器、CDN、鉴权、计时器等接受局部标志改写，可能解除部分客户端限制；当前无真实成功证据。E-002、E-005。

## 4. 风险、未完成项与独立复核

- 本版本不恢复旧版的所有原样行为：R-04 的 extra view info 与 download 读取已补回并实机见 BRIDGE_REQ_COMPAT；其余 kbb 条件分支和埋点未等价回归，属于兼容性风险，不是完整原函数复刻。
- R-05：对所有非空 VideoVod 无条件设 trial/4K/fnval，包括普通用户与可能的已有会员；没有按账号、页面、下载、版本隔离，也没有远程开关，可能改变免费播放策略或被服务端拒绝，未实测。
- R-06：回复处理无差别清除 QnTrialInfo（即使没有修改任何流），且只修改一种客户端 VIP 标志；可能造成试看元数据与其他限制不同步，DRM/下载/计时器/其他门控未处理。
- R-07：全局 WIFI 元数据改写影响其他 RPC 的副作用未验证。R-08：classes36 整包重汇编可能影响 ART 校验或行为，仅 MuMu x86_64/Android15/Houdini 转译环境测过，未测 ARM64 真机/其他 ROM/官方签名升级/热更新。
- R-09/R-11：矩阵是旧构建快照，C 截断；部分重放脚本、完整 raw 日志和合成 bundle 在被忽略 work 中，tracked 证据为一次性快照而非独立可重新打包运行的自动测试。
- R-10：生产桥保留 Log.e 诊断字符串及异常堆栈，尚无开关；可能产生日志噪声，正式产品化前应改为可关闭诊断。
- 独立审查队友 review-v925-final 对旧 38f7… 的完整意见和本次修订复验见 docs/review-v925-final.md；独立审查与主执行自测分开记录。独立复验（02:30）确认新 APK、DEX、原生库、签名、对齐和源码—运行对应，R-04 主要修复成立，R-01 旧清单为当时唯一发布硬阻断；在研究构建且清单重建的条件性通过（Conditional GO）下可交研究材料，真实会员画质成品结论仍为不通过（NO-GO）。截图仅由执行侧截图/归档，独立审查模型未能目视像素。

## 5. 工程整理与交付边界

最终研究 APK、idsig 在 dist；旧 gateoff 内置包和旧诊断 bundle 归档在 work/archive，历史 LSPosed 模块保留但不混用结论。可追踪：README、报告、evidence/v925、patches/v925；被忽略：samples、reference、work、keystore、APK/DEX/SO。dist/SHA256SUMS.txt 在最终文档写入后重算，只列当前保留文件。GitHub fork https://github.com/GooZooYn/BiliRoamingX 的独立 research/v925-unlock-final 保存研究交付；不推大体积派生 APK、宿主源码、私有密钥、真实账号资料或凭据。构建/刷机对象为本地自有样本，重签与原厂签名不同，安装研究包可能要求清数据，测试用途。

**一句话：这次交付是带真实调用、局部兼容性修订、合成自测和明确反证的研究构建；本地去门控与对象改写有据，真实会员 HDR/4K/无限试看尚无端到端证据，保持 candidate。**

## 6. 追加轮：MuMu 复测与联网深度核证（2026-12-28）

已追加 [虚拟机复测与联网深度核证报告](v925-deep-test-report.md)。在同一个 47EB… 研究包、MuMu Android 15、PID 53026 的匿名真实播放中，三次 logcat 均再次记录请求改写 `trial=true/fnval=85972/fourk=true`、回复入口和 `changed=0`（`total=5/media=2`，第三次 `total=6/media=3`）。补采的 12:09:40 环形缓冲区事后快照保留 1411 行未过滤原文，归档过滤输出 35 行（含 11:30 的四组同格式记录）；该窗口无 Fatal/VerifyError 文本。`changed=0` 仅指本地 Java 回复对象没有满足条件的受限媒体可改，不证明 wire/服务端切换会员流。因匿名返回没有可触发的受限媒体，真实会员画质仍未被验证；UI 树未稳定给出清晰度菜单，物理屏截图全黑，本轮不把截图当画质证据。

联网核证确认社区关于 9.x Kotlin `KStreamInfo` 的线索有本地实体：原始 classes22 确有 `com.bapis.bilibili.playershared.KStreamInfo/KQnGroup/KVideoVod` 与 kotlinx protobuf getter，质量策略等类有真实交叉引用。但同一进程的只读探针 19 轮扫描计数均为 0（每种事件样本上限 10，JSON 仅存前 10 轮记录），旧 `PlayViewUniteReply` 有 2 个活实例，KStreamInfo/KVodInfo/KVideoVod/KQnGroup/QnGroup 均为 0，未记录 getter 或构造器回调命中。故只把 K 路径视为未被本轮匿名路径证实的候选，不交付未经验证的 K patch。外证限定与字段核对已写入深测报告：镜像 `vip_free=14`/`support_drm=17` 与本地 `KStreamInfo @ProtoNumber(14)/(17)` 实际一致，复核员对此的冲突意见已按本地注解读数纠正，镜像仍非官方且不能单独证明行为；所需外部条件是普通非大会员（或过期大会员）测试账号，验收步骤见深测报告第 4 节。
