> **历史归档说明（2026-12-26）**：本报告记录早期重签/内置修改 APK 阶段，真机出现启动后退出，不适合作为当前安装交付。当前主产物是独立 LSPosed 模块 `dist/BiliUnlock-LSPosed-1.0.0.apk`，见 [lsp-module-report.md](lsp-module-report.md) 与根 README。

# 哔哩漫游X 1.28.7 无限试用会员画质静态集成报告

> 日期：2026-12-26　样本：Bili 9.22.0 / BiliRoamingX 1.28.7 闭源版　环境：静态 smali 分析 + MuMu Android 15 x86_64 实机进程自测

## 1. 交付摘要

已将“无限试用会员画质”从上一轮的 Frida 原型推进为**写入 APK 的静态实现**，并保留了上一轮去除“等级≥4且大会员”本地设置读取门控的补丁。新产物为 [Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk](../dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk)。

| 项目 | 结果 | 证据级别 |
|---|---|---|
| 无限试用画质静态集成 | 新增 `classes41.dex` 的 helper 类 `kofua.TrialQuality`；在 Unite 请求/响应、旧 playurl 响应、网络头构造点写入调用；保留 gateoff 逻辑 | 已构建、已签名；helper 在真实 APK 进程中加载并执行通过（E-T02、E-T03、E-T04） |
| 设置开关恢复可见 | 设置 XML 原本保留 `trial_vip_quality`；补丁让 `category_unstable` 保持可见，并解除设置搜索过滤 | 静态补丁；未做交互式 UI 截图验收（candidate） |
| 合成 protobuf 实机自测 | 最终运行 18 项断言全部为 true、0 error；覆盖开关关/开、请求标志、下载门控、Unite/旧响应字段读回、WIFI 类型与 gateoff 读值 | 进程内真实 APK + Frida 自测（E-T03） |
| 真实账号在线高画质 | 未验证；未登录真实账号、未发起真实视频播放与抓包，服务端是否下发试用流/次数仍取决于官方接口 | 范围外/未验证 |
| 独立审查 | 见 [review-trial-independent.md](review-trial-independent.md) | 独立队友复验 |

**一句话结论**：新 APK 已在客户端侧具备旧版“请求试用 + 清除试用提示/解除 DASH 流会员限制 + 伪造网络类型为 WIFI”的完整代码路径，并在真实进程的合成消息上读回正确；它不改变也不保证服务端权益，线上能否获得高画质试用仍取决于官方接口与账号状态。

## 2. 旧实现与本次还原范围

外部调研结论见 [research-external.md](research-external.md)：旧版公开实现仅改客户端 protobuf 语义，核心是：

1. Unite 请求：`PlayViewUniteReq.vod.isNeedTrial = true`；
2. `x-bili-network-bin` 的 `Network.type` 改为 `WIFI`；
3. Unite 响应：清除 `QnTrialInfo`，遍历 `VodInfo.streamList`，对 `hasDashVideo` 且 `StreamInfo.needVip=true` 的流令 `needVip=false`、`vipFree=true`；
4. 旧 `app.playurl.v1.PlayViewReply` 响应：清除 `Ab`，对 `VideoInfo.streamList` 做同样的 DASH 流字段处理。

闭源 1.28.7 的 DEX 中已没有这些实现，只剩 `kofua.jnjb.VDkb` 的 `trial_vip_quality` 偏好定义、资源文案和被隐藏的开关。本次是**重新实现**，不是恢复闭源包内被混淆的旧函数。

## 3. 静态集成设计

### 3.1 新 helper 类（独立 `classes41.dex`）

`classes35.dex` 原 method_ids 为 65,492（上限 65,536），直接放入引用大量 protobuf 方法的新 helper 会逼近或超过上限；因此 helper 单独汇编为 `classes41.dex`，由 Android 多 dex 类加载器加载，`classes35.dex` 只增加 4 个 helper 方法引用。helper 源码快照见 [TrialQuality.smali.txt](../evidence/TrialQuality.smali.txt)，归档源码见 [patches/trial/helper-smali/kofua/TrialQuality.smali](../patches/trial/helper-smali/kofua/TrialQuality.smali)。

| 方法 | 语义 |
|---|---|
| `isEnabled()Z` | 读取 `jnjb.VDkb.BN()`（经 gateoff 后的 `nNob.BN()`）转 boolean |
| `markNeedTrialUnite(PlayViewUniteReq)` | 开关开、req/vod 非空且 `vod.getDownload()==0` 时设 `vod.setIsNeedTrial(true)` |
| `makeVipFreeUnite(PlayViewUniteReply)` | 开关开时，若 `hasQnTrialInfo()` 则 `clearQnTrialInfo()`；遍历 `vodInfo.streamListList`，仅当 `Stream.hasDashVideo()` 且 `StreamInfo.getNeedVip()` 为真，写 `setNeedVip(false)`、`setVipFree(true)`；不改 `quality` 及非 DASH/非受限流 |
| `makeVipFreeOld(PlayViewReply)` | 开关开时 `clearAb()`；遍历 `videoInfo.streamListList`，同样的 DASH/needVip 条件下写 `setNeedVip(false)`、`setVipFree(true)` |
| `forceWifiIfTrial(Network)` | 开关开且 network 非空时 `setType(NetworkType.WIFI)`；开关关闭时不改对象 |

### 3.2 六个 smali 文件的接入点

完整 unified diff 见 [trial-integration-smali.diff](../evidence/trial-integration-smali.diff)。

| 文件（`classes35.dex`） | 修改 | 目的 |
|---|---|---|
| `kofua/nNob.smali` | `BN()` 中 `if-nez v0, :cond_1` → `goto :cond_1` | 保留 gateoff：父开关通过后不再受 `xEab.Xxo()` 的本地等级/大会员门控影响 |
| `kofua/UuI.smali` | `kycb` 末尾、返回前插入 `invoke-static {p1}, TrialQuality->markNeedTrialUnite(PlayViewUniteReq)V` | 发送前设置 `isNeedTrial`（含 Unite/PGC Unite 共用请求） |
| `kofua/UuI.smali` | `vuD` 末尾现有的 `if-eqz v17` 且 `if-nez v0, :cond_72`（reply 非空、download==0）之后、`getPlayArc` 之前插入 `invoke-static/range {v17..v17}, TrialQuality->makeVipFreeUnite(PlayViewUniteReply)V` | 仅处理非下载的正常 Unite 响应，且使用 `v17` 最终返回对象 |
| `kofua/Aob.smali` | `vuD` 开头 reply 已非空，`getDownload()` 的 `move-result p0` 后插入 `if-nez p0, :tq_old_skip`、`invoke-static {p3}, TrialQuality->makeVipFreeOld(PlayViewReply)V`、`:tq_old_skip` | `if-nez` 在 p0!=0 时跳过，故仅 download==0 应用旧 UGC/playurl 响应处理 |
| `kofua/HG.smali` | `Network.toByteArray()` 前插入 `invoke-static {v0}, TrialQuality->forceWifiIfTrial(Network)V` | 为 `x-bili-network-bin` 构造路径按开关伪造 WIFI 类型 |
| `kofua/OIi.smali` | 设置搜索过滤中比较 key 与 trial key 的 `move-result v6` → `const/4 v6, 0x0` | 使 `trial_vip_quality` 不再被搜索过滤条件排除 |
| `app/revanced/bilibili/settings/fragments/CustomizePlayerFragment.smali` | `category_unstable` 的 `setVisible(Z)` 调用前插入 `const/4 p2, 0x1` | 不再隐藏“实验性”分类，露出无限试用开关 |

### 3.3 设置开关

- `res/nIU.xml` 中本来就有 `SwitchPreferenceCompat key="trial_vip_quality"`，所属 `category_unstable`，标题资源 `biliroaming_trial_vip_quality_title` 的中文值为「无限试用会员画质」，摘要为「只解决试用次数问题，能否试用取决于官方接口，如不生效，尝试将播放器版本切换为旧版。」。
- 原包 `CustomizePlayerFragment.onCreatePreferences` 无条件隐藏 `category_unstable`，且 `OIi` 过滤该 key；本次两处均解除隐藏。
- **默认值保持上游语义 `false`**：全新安装后需在哔哩漫游X设置 →「自定义播放器」→「实验性」打开「无限试用会员画质」。模拟器上此前曾读到上一轮遗留的 true；本轮失败尝试与最终自测多次切换后，设备当前保留 false。
- UI 实际显示/点击未做截屏验收，列为 candidate。

## 4. 构建产物与完整性校验

### 4.1 构建流程

1. 用 apktool.jar 内 dexlib2（`SmaliTool`）把原始 `classes35.dex` 完整反编译为 12,347 个 smali；保存原始副本后应用 6 个文件补丁。
2. 独立汇编 helper 类为 `classes41.dex`；重汇编 `classes35.dex`。`Opcodes(api=24)` 产出与原包一致的 **DEX 037**（`Opcodes(35)` 会产出 header 不兼容 build-tools dexdump 的 DEX 041，未采用）。
3. `scripts/build_apk_trial.py` 重写 zip：替换 `classes35.dex`，在 `classes40.dex` 后插入 `classes41.dex`；其余原始条目按原 ZipInfo+原数据写回。
4. `zipalign -f -p 4` 后由本地测试证书 `CN=BiliRoamingX-LocalPatch` 以 apksigner 重签（v2/v3）。

### 4.2 产物校验（[trial-integration-apk-info.json](../evidence/trial-integration-apk-info.json)）

| 项 | 值 |
|---|---|
| 最终 APK | [Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk](../dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk) |
| 大小 | 263,756,206 bytes |
| SHA-256 | `cf2c8b92aa7ff6912d08c91a2f6e6e9e3fda7fa4348ba4a9dd9b24a3bcdcdccc` |
| zip 条目 | 24,807（原 24,803；新增 `classes41.dex` 与 3 个本地签名元数据文件；无删除） |
| 原始非 dex 条目 | 相对旧 gateoff 基线，除 `classes35.dex` 外所有共享条目的 CRC、压缩后大小、解压后字节均一致；相对原始包，CRC/file_size 一致（旧 gateoff 的 Python 重写已使 6,552 个条目的压缩后大小与 20,853 个 external_attr 发生变化），本轮 trial 构建未新增这类变化 |
| 替换的原条目 | 仅 `classes35.dex`（原 9,669,820 bytes → 新 8,983,916 bytes） |
| 插入位置 | `classes41.dex` 紧邻 `classes40.dex` 之后（zip 索引 3915，`classes40.dex` 为 3914） |
| 签名/对齐 | `zipalign -c -p 4` exit 0；apksigner 验证 v2=true、v3=true；证书 `CN=BiliRoamingX-LocalPatch, O=LocalTest, C=CN`，证书 SHA-256 `c18e2629056613af358a52df20ff279860e089f8a1cce3aebfbeb1e52ee61f5d` |

| DEX | 大小 | SHA-256 | magic | string/type/method/class 计数 | 校验 |
|---|---:|---|---|---|---|
| 原始 `classes35.dex` | 9,669,820 | `fe36854c7f7e8aab9e8979c3257e385b7651510d07480b7158a44e79fa3ac8b1` | 037 | 54808 / 23464 / 65492 / 12347 | 原包 |
| 新 `classes35.dex` | 8,983,916 | `99233777bd069005b00fc4f92374a210801e51f56843d2a5863bbd35db370be7` | 037 | 54813 / 23465 / 65496 / 12347 | adler32 与 SHA-1 自洽 |
| 新 `classes41.dex` | 2,752 | `d6486b43e1e6b677a824bfffb6aeb4aab14a3a6500775065ce1507fbee7bfc2e` | 037 | 54 / 23 / 31 / 1 | adler32 与 SHA-1 自洽 |

新 `classes35.dex` 因 writer 重排/重编码比原 dex 小约 7%，不是逐字节等价重打包；但 DEX 结构合法、类数量相同、method_ids 65,496 未越 65,536 上限。Android 实机成功加载并执行了其中类与跨 dex helper。

## 5. 实机动态验证

### 5.1 方法与环境

- 设备：MuMu 实例 0，`127.0.0.1:16384`，Android 15 x86_64，root；已安装最终 APK。Frida Python 17.17.0，使用打包进 bundle 的 frida-java-bridge。
- 启动当前模拟器上的 Bili（原包或旧 gateoff 基线同样如此）冷启动约 8–9 秒后进程会 `exited cleanly (0)` 回到桌面，未捕获 FATAL/AndroidRuntime 异常。因此自测在启动后约 0.2–0.4 秒附加，在进程存活窗口内完成；这是当前模拟器/应用行为，不应误读为新包崩溃。新包完整启动期间 Android 加载了全部 dex 且未出现 TrialQuality 相关错误。
- 最终成功运行记录：`attempt=1, pid=27157, ok=true, errors=[]`，18 项 checks 全为 true。完整 JSON：[trial-integration-selftest.json](../evidence/trial-integration-selftest.json)。测试入口源码见 [patches/trial/frida_integration_entry.js](../patches/trial/frida_integration_entry.js)，bundle 见 [dist/frida-trial-integration-selftest.bundle.js](../dist/frida-trial-integration-selftest.bundle.js)。
- 自测只直接调用新 APK 进程内的 `kofua.TrialQuality` helper 与偏好 getter/setter，不安装旧原型的 hook；构造的是真实 protobuf 生成类消息，并用反射读回字段。

### 5.2 断言结果（E-T03）

| 类别 | 观察 | 结果 |
|---|---|---|
| 跨 dex 类加载 | `Java.use("kofua.TrialQuality")` 成功，`loaded_class=kofua.TrialQuality` | 证明 `classes41.dex` 被类加载器发现、helper 可执行 |
| 开关 OFF | `pref.BN()=false`、`TQ.isEnabled()=false`；Unite 请求 `isNeedTrial_` 保持 false；Unite reply 保持 `hasQnTrialInfo=true, needVip=true, vipFree=false` | 关闭时无副作用 |
| 开关 ON（请求） | `setEnabled(true)` 后 `isEnabled=true`；download=0 请求 `isNeedTrial_=true`；download=1 请求保持 false | 请求标志与下载门控正确 |
| 开关 ON（Unite 回复） | 变异前 `hasQnTrialInfo=true, needVip=true, vipFree=false, quality=80, nonDash=(false,false), streamCount=2`；变异后 `hasQnTrialInfo=false, needVip=false, vipFree=true, quality=80`，非 DASH 流保持 `(false,false)` | 仅改受限 DASH 流，质量不变，清试用提示 |
| 开关 ON（旧 playurl 回复） | 变异前 `needVip=true, vipFree=false, quality=64`；ON 后 `needVip=false, vipFree=true, quality=64`；OFF 时保持 true/false | 旧 UGC 路径同样生效且受开关控制 |
| 网络类型 helper | 新建 `Network` 的 type 为 `NT_UNKNOWN`；ON 调用后变为 `WIFI`；OFF 调用后保持 `NT_UNKNOWN` | `NetworkType.WIFI` 字段解析正确，条件设置有效 |
| gateoff 保留与恢复 | 实机 `xEab.Xxo()=false`（未登录/无有效大会员）时，将 pref 置 true 后 `pref.BN()` 读回 `true`；门控已放开。测试结束恢复运行前原值 `false` | 与上一轮 nNob.BN 补丁一致；父依赖检查保留 |

## 6. 未验证项、风险与边界

1. **服务端效果未验证**：没有可用的大会员目标账号与真实在线播放验证；客户端把请求标记与响应字段改成“可试用/免会员限制”不等于官方一定下发高画质流或无限次数。原实现文案亦写“只解决试用次数问题，能否试用取决于官方接口”。
2. **真实请求链端到端未验证**：`UuI`/`Aob`/`HG` 的调用接入是通过 patched smali、装配后 DEX 与进程加载佐证的静态事实；动态测试直接调用 helper，而非播放真实视频触发 `UuI.vuD`/`Aob.vuD`/`HG`。因此“实际播放请求确实经过这些分支且改动在线上生效”仍为 candidate。
3. **旧路径 `clearAb()` 字段级清理未动态读回**：动态测试构造了旧 `PlayViewReply` 并验证 DASH 流 `needVip/vipFree`，未构造非空 `Ab` 去验证清空后的字段状态；该调用在 helper 中无条件执行且未抛异常。
4. **网络头实际抓包未做**：已验证 helper 能把 `Network` 改成 `WIFI`，且 `HG` 在 `x-bili-network-bin` 序列化前调用它；未抓取真实 Moss/gRPC 出站头证明线上请求为 WIFI。
5. **UI 交互未验收**：通过 XML 资源与两处 smali 补丁确认“实验性”分类与搜索不再隐藏 `trial_vip_quality`；未在模拟器里完成进入设置页并点击开关的截图验证。
6. **整 dex 重汇编回归面**：`classes35.dex` 被重新编码，大小与原包不同；APK 能启动、类能加载、helper 能执行，但当前模拟器应用启动约 9 秒即主动退出，未做长时间播放/全功能回归。建议保留旧包以便回滚。
7. **签名**：使用本地测试证书 `CN=BiliRoamingX-LocalPatch`，与官方签名不同，不能覆盖安装官方原签包；需先备份数据。

## 7. 复现与证据索引

构建/补丁重放命令见 [patches/trial/README.md](../patches/trial/README.md)；产物哈希与结构数据见 [trial-integration-apk-info.json](../evidence/trial-integration-apk-info.json)。关键证据编号：

- **E-T01**：六个 smali 文件的 unified diff（[trial-integration-smali.diff](../evidence/trial-integration-smali.diff)）。
- **E-T02**：最终 APK 的 zip 差异、签名/对齐校验、DEX 头计数、哈希（[trial-integration-apk-info.json](../evidence/trial-integration-apk-info.json)）。
- **E-T03**：最终实机进程内 Frida 自测 JSON（18 项断言 true、0 error、进程 PID 27157，[trial-integration-selftest.json](../evidence/trial-integration-selftest.json)）。
- **E-T04**：新 helper 的 smali 归档（[TrialQuality.smali.txt](../evidence/TrialQuality.smali.txt)、[classes41.trial.dex](../evidence/classes41.trial.dex)）与可重放源码（[patches/trial](../patches/trial/README.md)）。
- **E-T05**：新 `classes35.dex` 归档（[classes35.trial.dex](../evidence/classes35.trial.dex)）与构建脚本（[build_apk_trial.py](../scripts/build_apk_trial.py)）。
- **E-T06**：独立审查报告（[review-trial-independent.md](review-trial-independent.md)）。

结论映射：

- **F-T01（validated）**：新 APK 可签名/对齐/安装，zip 只改/增目标 dex 与签名元数据；新 helper 类在真实进程类加载成功。依据 E-T02、E-T03、E-T05。
- **F-T02（validated，针对 helper 语义）**：开关关闭不改；开关开启时请求标志、Unite 响应清试用提示与 DASH 受限字段、旧响应 DASH 字段、Network 类型 WIFI、gateoff 读回均按预期，动态读回通过。依据 E-T01、E-T03、E-T04。
- **F-T03（candidate）**：设置界面实际显示该开关并可通过点击切换；依据静态 XML/E-T01，未 UI 截屏。
- **F-T04（candidate）**：播放真实请求时 `UuI/Aob/HG` 路径会走到新增调用并影响实际播放；依据静态 E-T01/E-T02 与 helper 动态 E-T03，未有真实播放抓包。
- **F-T05（unverified）**：线上可获得无限次大会员画质；依赖官方服务端，本轮未验证。

## 8. 项目整理与独立审查

- 新 APK 位于 `dist/`；旧 gateoff APK 保留作回滚基线。
- 补丁源码、helper smali、SmaliTool、Frida 自测入口与运行器整理到 [patches/trial](../patches/trial/README.md)；打包脚本为 [scripts/build_apk_trial.py](../scripts/build_apk_trial.py)。
- 证据归档在 `evidence/`，总索引 `dist/SHA256SUMS.txt` 更新；`work/trial-integration/` 保留原始 decode 备份、反编译树、构建中间物与失败尝试日志（gitignore 大体积中间物）。
- 独立审查由独立队友 `reviewer-trial` 完成，报告见 [review-trial-independent.md](review-trial-independent.md)。**Verdict：有条件可交付**；未发现 APK/DEX/签名/对齐/补丁寄存器类型或 helper 语义的代码 blocker。审查者独立重新解码原包并比对全部 12,347 个 smali（仅 6 个文件改动），另核对设备已安装 `base.apk` 哈希与交付包一致。其仅有的两项交付前文档收尾（更新 `dist/SHA256SUMS.txt`、替换本节占位）已在本轮完成；未验证边界按 §6 保留，不外推线上有效。
- GitHub fork 仍为 https://github.com/GooZooYn/BiliRoamingX ；本地未创建 commit/未 push，fork 保持上游镜像。