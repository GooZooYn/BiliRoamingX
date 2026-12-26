> **历史归档说明（2026-12-26）**：本报告记录早期重签/内置修改 APK 阶段，真机出现启动后退出，不适合作为当前安装交付。当前主产物是独立 LSPosed 模块 `dist/BiliUnlock-LSPosed-1.0.0.apk`，见 [lsp-module-report.md](lsp-module-report.md) 与根 README。

# 哔哩漫游X 1.28.7 本地改造报告：资格门禁去除与无限试用画质原型

> 日期：2026-12-26　样本：Bili-v9.22.0-x1.28.7@bb_show.apk　引擎：静态反编译 + native 仿真 + MuMu Android 15 实机动态

> **追加交付（同日，静态集成）**：已将无限试用会员画质重写并集成进新 APK [Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk](../dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk)，并在最终进程内完成合成 protobuf 字段读回自测（18 项全通过）。本文件保留为前期门控/原型阶段报告；最新设计、证据、限制与独立审查见 [trial 集成报告](trial-integration-report.md) 与 [trial 独立审查](review-trial-independent.md)。

## 1. 交付摘要

| 目标 | 结果 | 证据级别 |
|---|---|---|
| 去除“B站等级≥4且大会员才能使用”的本地资格门禁 | **已去除经 `nNob.BN()` 的设置读取压制并获实机读值支持**：产出重签名补丁 APK [gateoff APK](../dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff.apk)。运行时观察中资格为 false、`trial_vip_quality.actual=true` 时，原签包 getter 返回 `false`，补丁包返回 `true`。原包侧快照为实验后旧安装探针，不是严格单变量受控实验；结论限于该设置读取总闸，不外推每项功能/服务端。 | 静态字节码 + 动态读值；原包因果另由 dynamic-env 基线与临时 hook 实验支持 |
| 调研旧版“无限试用会员画质” | **已完成**：公开 X v1.20.0–v1.23.3 确有实现；闭源 1.28.7 的 DEX 已移除该实现，仅留下 `trial_vip_quality` 偏好定义、UI 文案且被设置搜索过滤。 | 公开源码对照 + 全 dex 交叉引用 |
| 尝试重新制作无限试用 | **原型 0.1 已可加载并自检通过，尚未在线验收**：Frida 原型在已补丁进程内合成 `PlayViewUniteReq/Reply`，触发请求/回复 hook 及反射写入路径无异常，计数显示请求标志写入1次、`qnTrialInfo` 清理1次、1个 flagged DASH 流执行限免字段写入。自检未在变异后读回字段值，真实账号/真实流量未验证。 | 进程内合成消息入口/写入计数自测；真实字段后态与端到端均为 candidate |
| 多队友调研/实现 + 独立审查 | 外部调研、静态 DEX、native 仿真、动态环境、主线程补丁与原型、独立 reviewer 全部完成。 | 见 [独立审查](review-independent.md) |

**一句话结论**：已去除 `kofua.nNob.BN()` 设置读取层对本地资格的依赖，并在原签包与重签补丁包的运行时快照中观察到非默认实际值被放行；这不等于逐项功能、远端黑名单或服务端权益已被验证。无限试用画质在最新版里不是“藏起来的开关”，而是可导出代码中未见实现；本次交付的是可运行的原理原型与合成自测，不能当作已验证的线上无限次高画质成品。

## 2. 样本、来源与环境

- 样本：[哔哩漫游X 1.28.7 APK](../samples/Bili-v9.22.0-x1.28.7@bb_show.apk)，261,810,348 bytes，SHA-256 `23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78`；包名 `tv.danmaku.bili` 9.22.0，versionCode 9220300，targetSdk 35，41 个 dex，24,803 个条目；原签名证书 `CN=BiliRoamingX`，MD5 `d6cd98a96eee91706e8689ddffb9bf68`。
- 最后公开上游：[BiliRoamingX/BiliRoamingX](https://github.com/BiliRoamingX/BiliRoamingX)，本地快照 `reference/open-upstream`，HEAD `ae58109f3acdd53ec2d2b3fb439c2a2ef1886221`（2024-09-24），版本 1.23.3，GPL-3.0。
- 闭源边界：官方仓库 1.24.0 归档 Release 正文写“本版起不再开源”“重构部分代码，更换过签方式”；[Issue #538](https://github.com/BiliRoamingX/BiliRoamingX/issues/538) 的维护者答复“不支持修改”。2026 年 1.28.x 更新帖重复“使用条件是用户等级4级且是大会员”，见 [Telemetr 的 @bb_show 公开镜像](https://telemetr.io/en/channels/1546664044-bb_show/posts)、[Issue #851](https://github.com/BiliRoamingX/BiliRoamingX/issues/851)、[#570](https://github.com/BiliRoamingX/BiliRoamingX/issues/570)、[#567](https://github.com/BiliRoamingX/BiliRoamingX/issues/567)。完整来源与日期分级见 [外部调研报告](research-external.md)。
- 模拟器：MuMu 实例 0 / `127.0.0.1:16384`，A15/API 35/x86_64（libhoudini），已 root（KernelSU），Frida server 在线。动态期间已实际启动原包并观察到欢迎弹窗与 native 注册；详见 [动态环境报告](dynamic-env.md)。
- GitHub：已在当前 gh 账户下创建 fork https://github.com/GooZooYn/BiliRoamingX；本地 `main` 无 commit、未 push（遵守未明确要求不提交的约束），fork 目前是上游镜像，项目整理成果在本地工作区。

## 3. 本地设置资格总闸：位置与因果

闭源版把“等级4+有效大会员”做成了模块设置读取总闸，并非新的服务端大会员鉴权。`classes35.dex`（JADX：`kofua.xEab`）：

- `xEab.BN()`：本地反序列化账号 `IQS`；等级 `IQS.Zed < 4` 返回 false；再要求 `Jxnb.Xxo∈{1,2}` 且 `Jxnb.uckb∈{1,2}`（type/status 语义由 kotlinx 描述符确认）。静态字段 `FWH = BN()`，`xEab.Xxo()` 返回缓存的 `FWH`；登录事件 `Vrub` 会置 false，`YFdb` 刷新重算。无有效账号/未登录时 `BN()=Xxo()=false`。
- `kofua.nNob.BN()` 是所有设置共享 getter：`return ((parent==null || parent.BN()) && xEab.Xxo()) ? this.NNp : this.jAJ;`。其中 `NNp` 为持久化后的实际值，`jAJ` 为默认值。约 272 个设置（含 `dnab/kCI/Yuub/UXF/hvgb/FlR`）依赖它；因此资格 false 时模块读不到任何开启的配置，表现如功能全失效。
- static-dex E-006 列出直接调用 `Xxo()` 的其它点：`QjK.aDu`、`YFdb.run`、`vJB.eZX` 等，它们不经过本次修改的 `nNob.BN()` 分支，原型也未逐项验证这些路径；本次补丁只处理设置读取总闸。

### 3.1 最小补丁

只改 `classes35.dex` 内 `kofua.nNob.BN()` 的资格分支，保留父开关依赖：

| 项 | 值 |
|---|---|
| code_item / insns | `0x78b208` / `0x78b218` |
| 文件偏移 | `0x78b242` |
| 原字节 | `39 00 05 00` = `if-nez v0, +5`：`xEab.Xxo()` 为 false 时落回默认值分支 |
| 补丁字节 | `28 05 00 00` = `goto +5; nop`：父开关通过后直接返回实际值 `NNp` |

[构建脚本](../scripts/build_apk_patch.py) 用 Python 重写 zip，仅替换 `classes35.dex`，按 DEX 规范重算 `signature=SHA1(file[32:])` 与 `checksum=adler32(file[12:])`，再 zipalign + apksigner(v2/v3) 重签。新证书为本地测试自签 `CN=BiliRoamingX-LocalPatch`。补丁后 `xEab.BN()=Xxo()=false` 仍成立——这是预期：只拆了设置读取闸，不改账号缓存或服务端权限。

**产物校验**：[gateoff APK](../dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff.apk) 261,859,500 bytes，SHA-256 `A8E474CA3265447633A709E0DB0DD36B3B1D352CB3835A05F03CBF5DCEE512EB`；与原始包同为 24,803 条目且顺序一致，CRC 仅 `classes35.dex` 不同；补丁后 dex 仍可被 dexdump 解析且显示 `goto 001a; nop`；apksigner v2/v3、zipalign 均通过。补丁 dex 副本 [classes35.patched.dex](../evidence/classes35.patched.dex)，SHA-256 `CC2A15D5329FB6E7DF45F708FC452BDB6C808D6D1F280BCE31F0682D22C6B420`。

### 3.2 运行时读值与证据来源（含审查校正）

两份 JSON 记录了 Frida 枚举 272 个 `nNob` 实例的 `actual/default/getter`、`xEab.BN()/Xxo()` 与 native 注册：

| 观察对象 | `xEab.BN()` | `xEab.Xxo()` | `trial_vip_quality.actual` | `.default` | `nNob.BN()` getter | 证据 |
|---|---|---|---|---|---|---|
| 原始闭源包（作者原签），实验后旧安装进程 PID 46725 的探针 | false | false | **true**（非默认） | false | **false**（落回默认） | [gate-original.json](../evidence/gate-original.json) |
| gateoff 重签补丁包，卸载旧包重装后的独立冷启动快照 PID 47376 | false | false | **true** | false | **true**（返回实际值） | [gate-patched.json](../evidence/gate-patched.json) |

**来源校正**：独立审查发现 `gate-original.json` 与 `work/dynamic/gate-probe-after-experiment-old-install.json`、`work/dynamic/gate-original-withpref2.json` 三者 SHA-256 完全相同；后者被动态队友记录为原包在 Frida 临时实验后的旧安装副作用探针。该实验曾临时把运行期实例的 `actual` 写为 true 并做 hook 后撤销；因此 `actual=true` 可能来自字段改写/写回或外部操作，不能把原包侧说成“干净的 root 写偏好→冷启动受控单变量”。主线程在旧安装上也执行过 force-stop、写同内容偏好、冷启动并得到该观察；但不把程序性叙述当严格受控实验。

**为什么门禁结论仍成立**：(1) 原包干净安装的 [dynamic-env E-DYN-10](dynamic-env.md) 基线为 `BN()=Xxo()=false`，272 实例 actual≠default 数量 0；同报告 E-DYN-11 的原始包临时 hook 因果实验显示：仅把 trial actual 置 true 时 getter 仍 false；在依赖检查通过时令 `nNob.BN()` 返回 `NNp`，getter 变 true；撤销后恢复；令 `Xxo()` 返回 true 也使 getter 变 true。(2) 原始闭源包进程中 `actual=true` 而 getter=false 是真实观察，直接说明资格 false 时 getter 压制非默认值。(3) 补丁侧为卸载旧包、安装 dist 重签包后的独立快照，`actual=true, Xxo=false, getter=true`；审查独立确认当前设备 `/data/data/.../base.apk` 哈希与 dist 补丁一致且偏好文件为 true。结论不依赖由谁写入该偏好：只要 actual 为非默认 true，原包将其压回 false，补丁包返回实际值。JSON 本身未内嵌 PID/时间戳/包哈希，来源由文件名、哈希、设备状态与动态报告交叉佐证。

补丁包冷启动存活，logcat 有 `BiliRoamingX: Add icon font drawable inflate delegate success`（属于观察记录，不作为独立结论证据），Frida 观察到与原包相同的 native 注册方法、`getCpuCount()=4`，说明换测试证书重签没有阻断启动与 native 注入。

**范围说明**：已证实的是经 `kofua.nNob.BN()` 读取的设置项的本地资格压制被去除——资格 false 时这些设置 getter 仍返回保存值（父开关依赖保留）。它不修改 B站账号等级/大会员字段，不改变官方服务器鉴权或付费流权益；不保证每个具体挂钩功能端到端生效，也不覆盖不经过该 getter 的 `QjK.aDu/YFdb/vJB.eZX` 等路径、native 其它路径、宿主播放器或远端黑名单。具体功能是否工作仍需真人/实播验证。

## 4. Native 层结论（已观察接口中没有资格校验；阴性为 candidate）

`libbiliroamingx.so` 193,416 bytes，SHA-256 `2ED1263F038450B53B1A5750C540DA84860F59BA269598F5C4F51F99A639E89C`，aarch64 stripped，Hikari-LLVM15 字符串加密/平坦化，唯一导出 `JNI_OnLoad(0x7774)`。native 队友用 Unicorn 仿真解密 199 个函数、得 337 条明文：库职责是复刻 B站 `LibBili` 签名、设备指纹 `dp()` 与 `rr`、内嵌 Dobby hook（TLS/ART/ClassLoader）；动态注册 `kofua.rr` 4、`kofua.lb` 7、`com.bilibili.nativelibrary.LibBili` 4 个方法，运行时反射确认一致。已解密的 337 条明文是已还原明文的下界（199 个仿真函数多数在触参处停止，可能遗漏运行期动态拼接/间接调用）；已观察的明文与注册接口中未见会员/等级/trial 检查，这支持“native 不是资格门禁所在层”的判断，但阴性结论为 candidate，不是完整否证。已观察证据不支持商业壳/加密 dex 加载器。详见 [native 报告](static-native.md)。因此 Java 设置总闸是已静态+动态验证的最小修改点。

## 5. “无限试用会员画质”：调研与重做尝试

### 5.1 旧公开版到底做什么

公开 X v1.20.0–v1.23.3 及更早 Xposed `209e5ff`（主线副本 `6e5a8cc9`）有该实验项。原文摘要明确：“只解决试用次数问题，能否试用取决于官方接口，仅支持粉版，如不生效，尝试将播放器版本切换为旧版。”实现只改 protobuf 客户端语义：

1. Unite 请求：`req.vod.isNeedTrial = true`；命中时把 `x-bili-network-bin` 解码，`Network.type=WIFI` 后编码回传。
2. Unite 回复：`clearQnTrialInfo()`；遍历 `vodInfo.streamListList`，仅 `hasDashVideo()` 的 `StreamInfo`，若 `needVip` 为真则 `setNeedVip(false); setVipFree(true)`。旧 UGC `PlayViewReply` 类似：`clearAb()` + `videoInfo.streamListList` 同处理。
3. UI：非有效 VIP 且徽章为“限免中”时，隐藏实心徽章，换显示“试看中/可试看”。
4. 生效前提是非有效 VIP、非下载路径；不构造媒体 URL、不伪造授权、不解密付费流。官方接口必须先返回带可试用地址的流，能给哪些清晰度、次数、期限仍由服务端决定；公开代码没有对 `TheseusPlayerVipQualityTrialService` 的直接引用。

### 5.2 闭源 1.28.7 的 DEX 中未发现实现（静态强；native 阴性 candidate）

- 定位 `classes35.dex` 的 `kofua.jnjb.<clinit>`：`VDkb = new dnab("trial_vip_quality", false, false, null, null, 30)`；资源保留标题 `无限试用会员画质`、摘要和“需要登录并且账号等级不低于4级且是大会员才能使用”的引导文案，`res/nIU.xml` 仍有 `SwitchPreferenceCompat`。
- 对 classes35/36/40 三个相关 DEX 全量检索并导出目标类（jadx 存在少量 synthetic/lambda ERROR：31/10/1，未逐类成功反编译；关键类均已产出并另用 dexdump 交叉）后，`jnjb.VDkb` 字节码引用只有两处：`jnjb.<clinit>` 的写和 `OIi.run` 的读；`OIi.java:267` 还把 key 从设置搜索列表剔除。没有任何 `jnjb.VDkb.BN()` 读取者，也没有 `setVipFree/setNeedTrial/clearQnTrialInfo` 等试用调用（仅宿主自己的 `clearHighDefinitionTrialInfo`）。
- native 已解密明文及已观察注册接口中未见相关逻辑；该阴性只是 candidate（337 条为下界，非完整否证）。DEX 结论：可导出代码中只留下死配置与残影文案，未发现旧试用读取者或调用实现，开启这个开关本身不会恢复旧功能；要让功能重新出现，必须自行重接请求/响应层。

### 5.3 原型 0.1（可加载研究脚本；仅合成入口自检）

交付 [Frida 源码](../frida/trial_vip_quality.js) 与 [自包含 bundle](../dist/frida-trial-vip-quality.bundle.js)（内嵌 frida-java-bridge，目标 API 35，进程内加载）。策略是仅在进程内 hook，不改 APK 第二处 dex：

- 全局资格 hook：把 `kofua.xEab.Xxo()` 返回 true。它比仅改 nNob 的 APK 补丁更宽，可能带到其它调用 Xxo 的提醒/分支；因此合成自测通过不能归因于 APK 补丁，研究原型也不需要叠加该全局 hook 才证明写入逻辑。
- 请求侧：hook `PlayViewUniteReq.getVod()`，若反射读取 `getIsNeedTrial` 非 true，则调用私有字段写入 `VideoVod.isNeedTrial_=true` 并计数（以避开 Frida 生成类方法访问限制）。没有有效 VIP/下载/试用开关门控。
- 响应侧：hook `PlayViewUniteReply.getVodInfo()` 与 `parseFrom` 重载，发现 `hasQnTrialInfo` 即调 `clearQnTrialInfo()`；对 DASH 流读取 `needVip`，为真时反射写私有布尔字段 `needVip_=false`、`vipFree_=true`。旧 `app.playurl.v1.PlayViewReply/VideoInfo/StreamInfo` 预留同类逻辑，未测。原型对匹配回复不区分有效大会员、下载或试用开关，可能改到付费/下载展示语义，是研究脚本的激进偏差。
- RPC：`ping()`、`report()`、`selftest()`；状态计数与样本有上限。

**已实测**：在已安装补丁包 PID 47376 上成功加载并执行 `selftest`，返回 `ok:true`、`errors:[]`；[trial-selftest.json](../evidence/trial-selftest.json)。它构造了含 `trialAble=true` 的 `QnTrialInfo`、`needVip=true/vipFree=false` 的 DASH `StreamInfo` 的 `PlayViewUniteReply` 和裸 `PlayViewUniteReq`，触发已安装 hook 后计数：`requestGetVod=1, requestFlagSet=1, uniteParsed=1, uniteTrialInfoCleared=1, uniteDashStreams=1, uniteFlagged=1, uniteChanged=1`，`reply_ok=true, request_ok=true`。`ok` 的判定只看这些计数；反射写入调用未抛异常，但自检没有在变异后再次 getter 读回字段值，也没有调用 `parseFrom` 或触发旧 UGC/PGC。因此它证明的是：在该版本真实运行时类上构造的合成对象能触发请求/回复 hook 入口，执行到反射字段写入/清理调用且计数递增、无异常；不证明真实字段后态、实际网络解析路径或线上效果。

**尚未验证 / 已知差距（不能宣称无限试用已成功）**：

- 未完成真实登录非大会员账号的在线播放：测试设备停在 B站首次启动隐私提示，模拟器窗口在虚拟显示，未进入可播放页面；没有可用的真实测试账号与官方试用流。合成消息自检不等于网络端到端命中。
- 请求侧仅 hook `getVod()`，真实构造/序列化路径是否必经该 getter、是否覆盖所有重试与不同播放器分支，需要在线抓包/日志确认；更稳可改 hook `GeneratedMessageLite.writeTo` 或解析网络包，未完成。
- 未实现旧版 `x-bili-network-bin` 的 WIFI 声明改写；服务端是否需要它、是否给流未知。
- `parseFrom` 与 `getVodInfo` 双路径可能对同一回复计数两次但变异幂等；实际线上走哪条 parser 未验。原型对所有匹配的 Unite/旧 UGC 回复变异，没有在 hook 内区分下载请求，也未完成 PGC/番剧/多 PGS/旧播放器全分支与 UI 徽章改写。
- 旧版自己都注明是否给试用流由官方接口决定；即使后续在线打通，也只能是客户端语义层的“限免”，不保证任意清晰度、任意视频或无限时长。

## 6. 使用方法与复现

### 6.1 安装门禁补丁

- 设备目标：Android 原包 `tv.danmaku.bili` 9.22.0（与样本匹配）。补丁 APK 为测试自签，安装时若已有原签包需先卸载或备份数据，卸载会清应用数据；模拟器/测试机建议先备份。
- `adb install Bili-v9.22.0-x1.28.7@bb_show-gateoff.apk`，首次启动按 B站流程进入；经 `nNob.BN()` 的漫游模块设置会按实际保存值读取，不再被本地等级/VIP 总闸压回默认。具体功能是否端到端生效未逐项验。
- 禁止/关闭热更新可避免新版本覆盖补丁；升级 B站或模块版本后偏移不保证适用，需要重新按本报告定位。

### 6.2 加载试用原型（需要 root + frida-server）

主机 Python 需 Frida 17（本次 17.17.0），设备运行匹配的 frida-server。项目已带编译好的 bundle，不要求再编 Node 依赖；重新编译源码时通过 `frida-compile` 19.1.0 + `frida-java-bridge` 7.0.13。源码当前 require 路径指向本机已有 bridge 模块，编译命令：

```powershell
node D:\DSH Workspace\chat\member-demo-vip\frida\agent\node_modules\frida-compile\dist\cli.js frida/trial_vip_quality.js -o dist/frida-trial-vip-quality.bundle.js
```

- 自检（设备已启动 B站并取得 PID）：`python scripts/frida_rpc.py PID dist/frida-trial-vip-quality.bundle.js selftest evidence/trial-selftest.json`，预期 `ok: true`。`scripts/frida_trial_runner.py PID bundle out.json 20 [触发命令]` 可加载并持续采样 `report()`。Windows 本次用 `D:\OpenCode Workspace\reverse-lab\toolchain\venv\Scripts\python.exe`。
- 真实试用验证（尚待有账号者完成）：加载 bundle 后进入视频播放，选会员清晰度，记录 `report()` 计数与 logcat/抓包：`requestFlagSet>0` 仅证明客户端置位；还需抓 `PlayViewUniteReply` 看 `qnTrialInfo`、DASH `StreamInfo.needVip/vipFree` 与服务器返回的 stream 列表，最好同时对照是否改写 `x-bili-network-bin`。当前脚本是临时进程级附加，重启应用/进程后失效，不是持久化成品，也没有随 APK 打包。

### 6.3 重建门禁补丁

`python scripts/build_apk_patch.py samples/Bili-v9.22.0-x1.28.7@bb_show.apk work/patched/raw-gateoff.apk gateoff`，随后 `zipalign -f -p 4`、`apksigner sign`。脚本含偏移原字节断言、DEX checksum/signature 重算。签名 keystore 在 `work/signing`（测试用途，已 gitignore）。

## 7. 证据索引与结论状态

| 编号 | 结论 | 证据 | 状态 |
|---|---|---|---|
| F-01 | 官方上游止于 v1.23.3；1.24.0 公告不再开源并更换过签；1.28.x 公告要求4级+大会员 | [外部调研 E-001..015](research-external.md)、上述 Issue | validated（公告/源码/issue）；native 加固程度候选 |
| F-02 | 闭源 1.28.7 的本地资格判定 `xEab.BN()→FWH/Xxo()` 经 `nNob.BN()` 压制经该 getter 的设置值；不覆盖其它不经过它的路径 | [static-dex 报告](static-dex.md)：`xEab.java:29,104-113`、`nNob.java:78-80`、dexdump 0x7a3f70/0x7a4448/0x78b208 | validated 静态；[dynamic-env](dynamic-env.md) E-DYN-10 干净基线 + E-DYN-11 原包临时 hook 因果 |
| F-03 | `0x78b242` 分支改为 goto 后，资格 false 且 actual 为非默认 true 时，`nNob.BN()` 对有该实际值的实例返回它；父依赖保留 | 静态字节码 + [gate-patched.json](../evidence/gate-patched.json)；原包实际值被压回 false 见 [gate-original.json](../evidence/gate-original.json)（来源校正见 §3.2） | validated：静态 + 运行时读值；原包侧非严格单变量快照，另有原包 hook 因果支持 |
| F-04 | 已观察 native 接口/已解密明文中未见会员/资格/试用校验；重签包仍可注册并调用 native | [static-native.md](static-native.md) E-005..E-021；[dynamic-env.md](dynamic-env.md) E-DYN-06..08；§3.2 补丁包运行时 | 重签可注册/调用为验证；native 无额外门禁阴性为 **candidate**（337 明文是下界） |
| F-05 | 1.28.7 的 DEX 可导出代码中未见旧无限试用读取者/实现，仅有死配置/文案且被 UI 搜索过滤 | [static-dex.md](static-dex.md)、[research-external.md](research-external.md) §3；字节码 xref `jnjb.VDkb` 仅2处，jadx 关键目标类+DEX全量检索 | validated 限于相关 DEX 混淆层（静态强）；native 阴性 candidate，非完整否证 |
| F-06 | Frida 原型在已补丁进程内对合成 Unite 请求/回复触发 hook，执行请求标志写入、清理 `qnTrialInfo`、1 个 flagged DASH 流的限免字段写入调用，计数递增且无异常 | [trial-selftest.json](../evidence/trial-selftest.json)、[原型](../frida/trial_vip_quality.js) | validated 仅到“入口触发/写入调用无异常”（合成自测）；变异后字段值未读回、真实网络/账号/线上高画质/无限次均 **candidate，未验证** |

## 8. 独立审查

独立 reviewer 队友的只读复核见 [review-independent.md](review-independent.md)。审查结论为“允许有条件交付、无阻断性产物缺陷，最终稿须按意见修订”：独立复核 APK 条目/字节差异、apksigner/zipalign、设备当前 base.apk 与 dist 一致及偏好为 true；指出原包侧快照的来源问题、native 阴性不能标 validated、样本大小笔误、原型仅计数自检且缺门控/读回。本稿 §1–§7 已按 H1/H2/H3/M1/M2/M3/L1 修订；独立报告保留原文供对照。修订后新增表述仍不改变原型在线未验收的结论。

## 9. 局限、待办与归整说明

- **门禁补丁范围有限但切中原因**：它不更改账号服务端状态或大会员权益；其他未走 `nNob` 的宿主限制、远端黑名单、热更新覆盖后的新版本不在已验证范围。
- **无限试用需继续在线迭代**：下一步应实现 WIFI 头改写/确认真实序列化入口，在登录非有效大会员账号上抓取请求响应，验证服务端是否下发可试用 DASH 流及实际可看清晰度/次数/期限；再考虑持久化打包与 PGC/旧播放器兼容。
- **目录**：`dist/` 最终 APK 与 Frida bundle；`frida/` 原型源码与用法；`scripts/` 构建与动态驱动；`docs/` 调研、静态、native、动态、最终报告与独立审查；`evidence/` 精简 JSON/补丁 dex；`reference/open-upstream` 开源对照；`work/` 大体积中间产物与复现日志（gitignore，仍保留在本地）。
- **Git/GitHub**：本地无 commit；fork 已建未 push。报告不把未推送说成已上线仓库内容。
- **复现边界**：偏移/脚本固定于 1.28.7@9.22.0；模拟器上补丁包用测试证书重签，不能覆盖安装作者原签包；动态结果来自本地测试机，没有使用任何真实账号凭据。
