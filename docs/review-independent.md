# 独立审查报告（reviewer）

> 审查日期：2026-12-26　角色：独立 reviewer（只读复核，仅写本文件）　审查对象：`docs/research-external.md`、`docs/static-dex.md`、`docs/static-native.md`、`docs/dynamic-env.md`、`docs/final-report.md`、补丁产物、动态 JSON 与 Frida 原型。

## 0. 结论与交付判定

- **阻断性问题：未发现。** 补丁 APK 的字节差异、DEX 校验、重签/对齐、当前设备上的补丁包身份与偏好状态、原型 bundle 可加载性均可复核。
- **允许有条件交付。** 但当前 `docs/final-report.md` **不宜原样作为最终稿**：至少需修正 §3.2 的对照来源叙述、§3/§9 的范围外推、§2 的样本大小笔误，以及 §5.3/§7 对原型和 native 阴性结论的措辞（见 §4 的 H1–H3、M1–M3）。修订后允许交付。
- 建议最终结论严格限定为：**已去除的是模块 `kofua.nNob.BN()` 设置读取层的本地资格压制**（静态字节码 + 实机读值支持）；**无限试用仅完成旧源码调研、闭源 DEX 未见实现的定位、可加载 Frida 原型与进程内合成自测，未做真实账号/真实流量的在线验证**。

## 1. 审查范围与方法

- 只读审阅四份队友报告和 lead 的最终稿，未修改样本、DEX、APK、脚本、原型或模拟器安装；未执行 commit/push。仅用 `adb dumpsys/getprop` 类只读查询确认当前已安装补丁包状态。
- 独立重跑：`Get-FileHash -Algorithm SHA256`；`apksigner verify --verbose --print-certs`；`zipalign -c -v 4`；Python `zipfile` 全量逐条目解压比对；`dexdump -d`（build-tools 35.0.0）反汇编原始与补丁 classes35.dex；解析 `work/dynamic/*.json` 并全量比对 272 个设置实例；通读 `frida/trial_vip_quality.js` 与其编译 bundle、自检 JSON。
- 未独立重跑的部分（明确声明）：外部网页/GitHub 在线来源未重新联网抓取；native 的 Unicorn 批量仿真与 r2 反汇编未重跑，仅审阅报告内部一致性及其自身标注的 candidate 边界；未重新播放真实 B 站视频或登录账号。

### 1.1 本次审查新增证据

- **E-R01 文件指纹/签名**：原包 SHA-256 `23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78`、261,810,348 bytes；补丁 dist APK SHA-256 `A8E474CA3265447633A709E0DB0DD36B3B1D352CB3835A05F03CBF5DCEE512EB`、261,859,500 bytes；补丁 classes35.dex（dist 内、work/patched、evidence 三处一致）SHA-256 `CC2A15D5329FB6E7DF45F708FC452BDB6C808D6D1F280BCE31F0682D22C6B420`。`apksigner verify --verbose` → `Verifies`，v2=true、v3=true、v1=false，signer `CN=BiliRoamingX-LocalPatch`，证书 SHA-256 `c18e2629…61f5d`；`zipalign -c -v 4 dist/...apk` exit 0、`Verification succesful`。原包证书 `CN=BiliRoamingX`、MD5 `d6cd98a96eee91706e8689ddffb9bf68`，与最终稿一致。
- **E-R02 ZIP/内容差分**：原包与 dist 均 24,803 条目，名称与顺序完全一致；逐条目解压后**仅有 `classes35.dex` 字节不同**，其余所有条目解压内容逐一相等、未压缩大小均相等；CRC 差异仅 `classes35.dex`。注意：zip 重写导致 6,551 个条目的压缩流大小变化、仅 16,966/24,803 个原始压缩流逐字节相同（解压内容仍相等）——属于重新压缩差异，不是内容改动。dist 未新增 META-INF 条目，v2/v3 签名位于 APK Signing Block。
- **E-R03 DEX 与补丁语义**：原/补 classes35.dex 均为 `dex\n037`，signature/checksum 按规范自洽（原 Adler32 `0x8666d2ab`、SHA-1 `8b1dfe25…a2f13e`；补后 Adler32 `0xf135d2a6`、SHA-1 `ad0655de…017c838`）。两文件共 26 个字节位点不同：仅文件头 0x08–0x1f 的校验字段，以及 `0x78b242–0x78b244` 三个字节；`dexdump -d` 两文件均正常解析。原始 `kofua.nNob.BN`（code_item 0x78b208、insns 0x78b218）在 `0x78b242` 为 `39 00 05 00 = if-nez v0, 001a // +5`：`xEab.Xxo()` 为 false 时落入 `0x17: iget jAJ; return`；补丁 `28 05 00 00 = goto 001a; nop`：无论 `Xxo()` 结果，父依赖通过后直接到 `0x1a: iget NNp; return`。父依赖 `vuD` 分支（`0x0002–0x000e`）未被修改；`xEab.Xxo()` 字节码（0x7a4438 起）未被修改，`xEab.BN()` 原逻辑与报告一致。故补丁语义是“**nNob.BN 设置 getter 层忽视资格结果**”，**不是**让 `Xxo()/FWH` 变为 true，也不触及直接读取 `Xxo()` 的其他消费者。
- **E-R04 动态 JSON 全量比对**：`work/dynamic/gate-original-withpref2.json` 与 `gate-patched-withpref.json` 均 `bridge_available=true`、`androidVersion=15`、272 个实例、272 个唯一 key，双方 key 集相同；`identity` 完全一致（`BN()=false`、`Xxo()=false`、`FWH()=null`、静态 `FWH=false`、`NNP_field_reflect=null`、`uckb()=0`）；`native_call_getCpuCount=4`、native 注册表一致。逐行比较 272 条：**唯一变化**是 `trial_vip_quality`：原包 `{actual:true, def:false, getter:false, parentKey:null}` → 补丁包 `{actual:true, def:false, getter:true, parentKey:null}`。两份均 `with_nondefault_actual=1`，其余 271 条三项相等；6 个有父依赖的父开关 `actual=getter=false`，子项仍为默认。`evidence/gate-original.json`、`evidence/gate-patched.json`、`evidence/trial-selftest.json` 分别与上述 work 文件 SHA-256 完全一致。
- **E-R05 只读设备佐证**：`adb -s 127.0.0.1:16384` 在线；`dumpsys package tv.danmaku.bili`：versionName 9.22.0 / versionCode 9220300，firstInstallTime=lastUpdateTime=2026-12-26 05:24:32，codePath `/data/app/~~rYauu…/tv.danmaku.bili-Wx0w8…`；`pm path` 得 base.apk，设备内 `sha256sum` = `a8e474ca3265447633a709e0db0dd36b3b1d352cb3835a05f03cbf5dcee512eb`，**与 dist 补丁 APK 字节哈希一致**；`pidof tv.danmaku.bili=47376`；`/data/user/0/tv.danmaku.bili/shared_prefs/biliroaming.xml` 含 `<boolean name="trial_vip_quality" value="true" />`。这独立佐证“当前设备装的是补丁包且持久偏好为 true”，与最终稿 PID 47376、动静态时间线吻合。
- **E-R06 原型与自检**：`frida/trial_vip_quality.js` 与 `work/dynamic/frida_trial_active_entry.js` SHA-256 相同（`72B3FC97…10364`）；`dist/frida-trial-vip-quality.bundle.js` 与 `work/dynamic/frida_trial_active_bundle.js` SHA-256 相同（`13C43D4B…6A1`）；`evidence/trial-selftest.json` 与 work 文件一致（`8E512421…`），内容 `ok:true, errors:[], reply_ok:true, request_ok:true`，计数 `requestGetVod=1, requestFlagSet=1, uniteParsed=1, uniteTrialInfoCleared=1, uniteDashStreams=1, uniteFlagged=1, uniteChanged=1`，old* 计数全 0。`trial-active-report.json`：`installed=true, eligibilityHook=true`，全部计数器 0、samples 空、errors 空——只是加载后短时静默采样，不是线上命中证据。

## 2. 逐项检查结果

| 检查项 | 结果 | 说明 |
|---|---|---|
| APK 哈希、v2/v3 签名、zipalign | **通过** | 见 E-R01；补丁为本地测试自签，与原包作者签不同，不能覆盖安装，报告已说明。 |
| 仅改 classes35.dex、DEX 校验与补丁语义 | **通过** | 见 E-R02/E-R03。语义限定在设置 getter；父依赖保留，`Xxo()` 未改。 |
| 静态 DEX 门禁公式 | **通过（抽查）** | 独立 dexdump `xEab.BN/Xxo`、`nNob.BN` 与 JADX 源码一致：等级≥4 且 type/status 条件，FWH 缓存，nNob 返回 `(依赖通过 && Xxo()) ? NNp : jAJ`；未逐条重跑其他 DEX/资源搜索，但核心断言一致。 |
| 外部调研报告 | **通过（审阅）** | 结论/证据状态分级清楚，服务端行为标 candidate，未把旧公开源码反推闭源新包；未重新联网核验。 |
| native 报告内部一致性 | **通过；结论边界须保留** | 文本自洽且把“该 so 内无直接会员/trial 证据”标 candidate、337 明文为下界；不能把它抬成 validated 阴性证明。 |
| 动态环境报告 | **通过；关键对照来源有保留** | 基线、临时 hook 因果、恢复值、多屏与“withpref JSON 非本队友生成”的披露都清楚；但证据链交接上的 `gate-original.json` 来源需按 H3 改写。 |
| 原包 vs 补丁包设置读值 | **通过（对观察数据本身）；来源叙述有保留** | JSON 本身确证观察到的唯一差异是 trial getter false→true；静态补丁逻辑给出机制解释；不等同“严格单变量、同 pref 由 root 写入后冷启动”的受控实验叙述（H3）。 |
| 原型可加载/合成自测 | **通过（仅限进程内合成）** | bundle 与入口一致、自检无异常；证明边界见 §3。 |
| 用户核心需求覆盖 | **已覆盖且如实降级** | 去限制：本地设置读取门禁有静态+实机读值；无限试用：调研+原型+合成自测，未在线验收；样本/产物归整；本地 git 无 commit、fork 已建未 push 与陈述一致（未联网核验 fork）。 |
| 空话/凭据扫描 | **通过（已审范围）** | 审阅的 docs/原型/JSON 未发现“仅供学习/请合法使用”等空话；未发现真实账号 Cookie/SESSDATA、密码、私钥或 token；测试 keystore 口令属测试用。文档里的 appkey/secret 表是 B站客户端签名常量、`bsb.*` 是模块默认服务器，不是用户凭据。未逐行扫描 work 下全部 260MB 级日志。 |

## 3. 试用画质原型：能证明与不能证明

### 3.1 只能证明

- 在已安装补丁包的运行进程（报告记 PID 47376）里，Frida 脚本可加载并安装 hook（trial-active-report `installed=true, eligibilityHook=true, errors=[]`）。
- 自检通过 builder 在**进程内合成** `StreamInfo(needVip=true,vipFree=false)`、DASH `Stream`、`VodInfo`、`QnTrialInfo(trialAble=true)`、`PlayViewUniteReply`、裸 `PlayViewUniteReq`，通过反射调用 `getVod()` 等路径触发已替换方法；计数器显示 `requestGetVod=1, requestFlagSet=1, uniteParsed=1, uniteTrialInfoCleared=1, uniteDashStreams=1, uniteFlagged=1, uniteChanged=1` 且 `errors=[]`。
- 结合源码，这支持：反射找到 `VideoVod.isNeedTrial_`、`StreamInfo.needVip_/vipFree_` 字段并成功执行写入；`clearQnTrialInfo()` 在合成 reply 上未抛异常；请求/回复类的 hook 入口在该版本真实运行时类上可执行。**注意自检未直接读回断言**：`selftest()` 第 57 行明示 `synthetic pre-check skipped; checking observed getter/setter counters`，`rawStream` 读出后未比较；`ok` 只由 `reply_ok && request_ok`（计数器）决定，不含 old 路径、parseFrom 路径或 Xxo hook 校验。更准确措辞是“hook 被触发、反射 setter 调用无异常且计数递增”，而非“已验证线上消息字段值”。

### 3.2 不能证明

- 不能证明真实网络请求命中：未登录非大会员账号、未进入播放、未抓包/抓真实 PlayViewUnite 请求响应；`trial-active-report` 线上计数全 0。
- 不能证明请求真正序列化时设置了 `isNeedTrial=true`：`getVod()` 被 hook 的返回对象不等于实际 `writeTo`/gRPC/序列化层一定读取同一对象；若真实路径直接读 `vod_` 字段、在别处复制对象、或走 native/其他 builder，可能不生效。仅 hook `PlayViewUniteReq.getVod()`，未覆盖 `build/setVod/writeTo/parseFrom` 请求侧，也未覆盖所有重试与播放器分支。
- 不能证明回复侧真实命中：`parseFrom` 重载 hook 虽安装无异常，但自测没有调用它；真实解析可能走 `Parser`/`parsePartialFrom`/builder merge/其他类加载器/native，`cls.parseFrom.overloads` 未必覆盖实际网络 parser。`getVodInfo()` 路径即使命中，也只改该对象；若上层已有副本、缓存序列化或换用旧接口则未必生效。双路径对同一 reply 可能重复计数（变异幂等），`uniteParsed` 不能当消息数。
- 不能证明官方接口会返回可试用高画质流、trial 次数/时长/清晰度上限、无限次播放、DASH 密钥/Copyright/水印/DRM 授权、CDN 取流权限；未实现旧版 `x-bili-network-bin`/gRPC 的 `Network.type=WIFI` 改写，服务端是否要求 WIFI 未知。
- 不能证明旧 UGC `PlayViewReply`、PGC/番剧、多 PGS、旧播放器、下载路径、UI 徽章替换可用：old* 计数全 0 且自测未构造 Old 对象；`mutateOld` 的 `oldAbCleared++` 在 `clearAb()` 后无条件递增（未先判断 `hadAb`），将来会虚高。`state.installed=true` 即使个别 hook 安装失败也会设置，仅靠 `state.errors` 记录。
- 不能把“合成自测通过”写成“无限试用画质已恢复/无限次成功”。官方旧文案自己限定“只解决试用次数问题，能否试用取决于官方接口”。

### 3.3 源码风险/与公开参考实现的偏差（最终稿必须披露）

1. **无资格/无试用条件判断**：`install()` 无条件把 `kofua.xEab.Xxo()` 替换为 `return true`（第 30 行）；这比 APK 补丁更宽（APK 只动 nNob 设置 getter），会影响 QjK/YFdb/vJB 等所有 Xxo 消费者。原包直接加载本原型会自行放行资格且让全部设置读实际值；因此“在已补丁进程内自测”并不证明 APK 补丁额外起了作用。
2. **修改所有匹配回复**：`mutateUnite` 对所有带 `qnTrialInfo` 的 Unite 回复清信息，`mutateVod` 对所有 `hasDashVideo() && getNeedVip()` 的流写 `needVip_=false, vipFree_=true`；没有公开版的条件（`!Accounts.isEffectiveVip()`、非下载 `download<1`、开关开启、客户端为粉版等）。真实大会上员的付费流、下载、非试用场景也可能被改标，存在授权语义/播放异常风险，不能作为日常可用成品。
3. **反射写私有字段绕过 protobuf API**：依赖具体字段名 `isNeedTrial_`、`needVip_`、`vipFree_` 与其存在性（本次 build 由 selftest 间接支持）；绕过 builder/memoized state，若字段被 R8 改名、版本更新、或被序列化缓存/复制则失效或行为不一致；建议走生成器 API 或至少读回断言并记录版本适用性。`callM` 按名字+参数个数取第一个反射方法，重载/混淆变化也可能选错。
4. **原地变异的对象同一性未验证**：`getVodInfo` hook 中对 `this` 原地变异，虽然多数情况下返回的是同一对象引用，但未验证所有调用方在使用返回对象前是否已有序列化/缓存副本；`clearQnTrialInfo()` 可能只改 trial 提示，不保证播放器放行清晰度。
5. **可重建性**：bundle 自包含且哈希与 work 产物相同；但源码第 4 行 `require('../../../chat/member-demo-vip/.../frida-java-bridge')` 依赖项目外相邻目录，换机/移动目录后重建需补齐该依赖；最终稿已说明需已有 bridge，建议明确这是外部构建依赖。

## 4. 问题清单（按严重性）

### H1（高，必须改措辞）最终稿把“设置 getter 层”泛化为“模块资格门禁全部/功能已生效”
- 位置：`docs/final-report.md` §1 表格/一句话、§3.2 末“依赖这些设置的漫游功能会按已保存配置生效”、§7 F-02/F-04、§9。
- 事实：补丁仅把 `nNob.BN()` 的 `Xxo()` 条件短路为 goto `return NNp`（父依赖仍生效）；`xEab.Xxo()` 仍 false；直接调用 Xxo 的 QjK.aDu、YFdb、vJB.eZX 等不经过该补丁；也不触及 native 其他路径、宿主播放器、远端黑名单或服务器权益。动态只读了 `trial_vip_quality` 一项及 272 项实例字段，未播放/未登录/未验具体漫游功能是否真正工作。
- 必须写成：“已去除经 `kofua.nNob.BN()` 读取的设置项的本地资格压制；这些设置 getter 在资格 false 时返回保存值。对具体挂钩功能是否端到端生效、其他不经过该 getter 的路径、远端黑名单与服务端权限，未验证/未修改。”不要写“所有限制已去除”“变量只有安装包”。

### H2（高，必须改措辞）证据来源叙述：`gate-original.json` 实为实验后旧安装的副作用探针，不是干净的 root-withpref 受控快照
- 位置：`docs/final-report.md` §3.2 表与正文；`evidence/gate-original.json`。
- 独立发现：`work/dynamic/gate-probe-after-experiment-old-install.json`、`work/dynamic/gate-original-withpref2.json`、`evidence/gate-original.json` 三者 SHA-256 完全相同（`BA530C02CAB1516DA4526995151BC7EE…`）；`docs/dynamic-env.md` §6/§7 明确把前者记录为“原包在 Frida 实验后、pid 46725 的非干净基线/副作用记录，actual=true 可能由字段改写/写回或外部操作导致”，并声明 withpref JSON 不是该队友生成；`gate-original-withpref.json`（05:23:59）实际为 actual=false 版本，05:24:19 的 withpref2 与 05:24:21 的旧安装探针内容逐字节一致。
- 影响：数据本身仍是“原签原包进程中 actual=true、Xxo=false、getter=false”的真实观察，且与 dynamic-env E-DYN-11 的临时 hook 实验、旧 pid 重读 actual=true 相互印证；**门禁结论不因此失效**。但最终稿把它写成“在干净安装上 root 写同一个偏好→force-stop→冷启动→固定对照”，并把“变量只有安装包”当严格因果对照，证据链无法支持该程序性叙述；两份快照也无内嵌时间戳/PID/包哈希/UID/偏好原文，只能靠文件名、哈希和当前设备侧佐证补丁包。
- 必须改为：“原包侧读值来自原签包安装上的多次观察（Frida 实验后旧安装探针与 withpref 快照内容一致；actual=true 可由写回/外部恢复产生），证明的是资格 false 时 nNob 将非默认 actual=true 压回 false；补丁侧为重新安装后的独立快照，当前设备 base.apk 哈希与 dist 一致、偏好文件该值为 true、PID 47376 可佐证。结论不依赖于由谁写入该偏好，但不应宣称严格单变量受控实验。”若时间允许，更佳是补一份清晰的测试时间线/命令日志；不补也不阻断，只要措辞如实。

### H3（高，必须改状态）native 阴性结论被抬成 validated
- 位置：最终稿 §1/§2/§4/§7 F-04/F-05、§5.2 “native 明文也没有该实现”、F-05 “validated 静态；native 明文交叉”。
- 事实：`static-native.md` 自己把 F-005 标 candidate，337 条明文是“已还原明文的下界”，199 个函数中多数在触参处异常停止，可能遗漏运行期动态拼接/间接调用；DEX 中未见 trial 实现是强静态证据，但“native 也无该实现/不承担任何资格校验”不能升级为 validated 全称阴性。
- 必须写：“DEX 三个相关分区全量检索/可导出代码未见旧试用读取者（静态强，限于该混淆层）；native 已解密 337 条明文与已观察接口中未见会员/等级/trial 字样（candidate，非完整否证）。”

### M1（中，必改）最终稿样本大小笔误
- 位置：§2 写样本 `261,806,621 bytes`。实测原样本为 `261,810,348 bytes`；`261,806,621` 是 `work/patched/raw-gateoff.apk` 的大小。SHA 与实际样本正确，仅大小字段错误，必须更正。

### M2（中，必改）F-06/§5.3 把计数器自检写成字段值直接验证
- 见 §3.1：`selftest` 无 mutation 后 getter 读回、无 `parseFrom` 调用、无 old 路径、ok 只看 request/reply 计数；应改为“合成对象上 hook 入口触发、反射写入执行无异常、计数递增”，并将 F-06 标为“仅进程内合成自测通过；真实字段后态/online candidate”。

### M3（中，需补披露）原型行为比公开参考版更激进，副作用与限制要写进最终稿
- 无 `!effectiveVip`/非下载/试用开关门控；对所有 Unite/Old 回复变异；全局 hook Xxo 为 true；未实现 WIFI 头、未知真实 parser、旧路径未测；直接写私有字段、未读回。见 §3.3。最终稿已列部分差距，但未明说“可能改到有效大会员/付费/下载流”的风险和“全局 Xxo hook 比 APK 补丁更宽，自测通过不归因于 APK 补丁”。

### L1（低，建议改）措辞/证据细节
- “全量反编译 classes35/36/40”宜改为“三个 DEX 全量检索并导出目标类（jadx 有若干 synthetic/lambda ERROR，未逐类反编译成功）”；static-dex 自己记录 ERROR 数 31/10/1。
- §3 “其他直接读取 Xxo 的点仅提醒/随机 ID，不构成业务主路径；Lbs 直接读账号字段”在 static-dex 报告 E-006 中只列 QjK.aDu/YFdb/vJB.eZX，未展开 Lbs 证据；建议引用具体方法/行号或删去未复核的扩展断言。
- §2 “原包在干净状态无偏好时 272 实例 actual≠def=0”有 gate-baseline.json 支持；“补丁包冷启动存活、logcat 含 Add icon font…”当前动态 JSON 能直接支持 native 注册/getCpuCount=4；该条 logcat 行若未单独存档，建议不把它列为独立证据或补存日志。
- Frida 源码重建依赖项目外 `chat/member-demo-vip/...` bridge 绝对相对路径，bundle 自包含已验证；如作为可移植交付，建议在最终稿注明外部构建依赖或内嵌依赖。

## 5. 对最终报告的建议定稿结论（可直接采用）

> 本次完成了对哔哩漫游X 1.28.7 闭源模块的本地设置资格门禁去除：静态确认 `xEab.BN()/Xxo()` 读取宿主本地账号缓存（等级≥4 且有效大会员）并压制 `nNob.BN()` 设置读取；仅将 `classes35.dex` 中 `nNob.BN()` 的资格分支改为跳过 `Xxo()`（保留父依赖），重算 DEX 校验并重签（v2/v3、zipalign 通过，除目标 dex 外所有条目解压内容一致）。实机对照显示资格 false 且持久偏好 `trial_vip_quality=true` 时，原包 getter 返回 false、补丁包返回 true；这只证明本地设置读取层放行，不改变账号/服务端权益，也不保证所有绕过该 getter 的路径、远端黑名单或每项漫游功能端到端可用。
>
> 旧“无限试用会员画质”在公开 1.23.3 有源码实现（客户端改试用请求标志/网络头、翻转 DASH StreamInfo needVip/vipFree、清 trial 信息与 UI 徽章），官方文案限定是否可用取决于官方接口；1.28.7 的 DEX 中仅见孤立设置声明/UI 文案，未发现读取或调用实现（static 限定），native 已解密明文未见相关逻辑（candidate）。交付的 Frida 原型可在已补丁进程加载，并在进程内合成 protobuf 消息上触发请求/回复 hook、反射写入字段且无异常；但未在真实账号/真实流量上验证，不能声称已恢复无限次高画质，真实请求序列化命中、WIFI 头、服务端试用流、DASH/版权/清晰度、旧 UGC/PGC/下载/UI 路径均未验证；原型无 VIP/非下载门控并全局放行 Xxo，仅作研究原型。

---

**审查签署**：reviewer（独立只读审查，seal 2026-12-26）。本文件仅代表复核意见，不修改其他队友交付。
