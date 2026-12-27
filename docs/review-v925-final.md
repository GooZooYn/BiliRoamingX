# v9.25.0 / x1.28.8 最终候选独立复核

> 轮次说明：第 1–5 节为第一轮（对象 38F7…、旧 `work/v925/build/final-clean-signed.apk`）原文保留；第 6 节是对新候选 47EB… 的追加复验与最终 verdict。两者对象不同，最终结论以第 6 节为准。

审查对象：`dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`（与 `work/v925/build/final-clean-signed.apk` 同一文件）、最终报告、README、补丁与 evidence/v925。
审查方式：只读静态核验与既有证据复核。未安装/重启应用、未运行 Frida、未修改 patches 或发行物；仅写本报告与 `work/v925/reviewer-final/` 草稿。

## 0. 结论

- **构建一致性：通过。** 发布 APK 与最终 signed 构建哈希一致；相对原始包只改 `classes36.dex` 与 `lib/arm64-v8a/libbiliroamingx.so` 两个载荷；签名 v2/v3 有效，zipalign 通过。
- **清洁度：通过（有新类与日志残留）。** 最终 DEX 只新增 `Lkofua/TrialBridge;`，无 `TrialQuality`/旧诊断桥标记；但新桥保留大量 `Log.e` 诊断输出，见 R-10。
- **作为“研究构建/机制验证包”：有条件可交付。** 先修正 R-01（校验清单过期）和 R-02/R-03（报告措辞超出证据）后，可作为带限制说明的研究成果发布。
- **作为“真实会员画质解锁成品”：不通过。** 没有任何真实受限视频负载/付费账号画质成功证据；匿名普通响应 `changed=0`，真实会员效果仍是 `candidate`（F-003）。现有报告总体上已正确承认这一点，不能对外改写成“已解锁会员画质”。

## 1. 独立核验的通过项

### E-R01 发布包与最终构建一致

`Get-FileHash -Algorithm SHA256` 实算：

- `dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`：`38F7F231122851DDCDD60624DFD78CE64248C5244EECDA344139B8FC67B04CD8`，260,924,914 B。
- `work/v925/build/final-clean-signed.apk`：同一哈希。
- 与报告声明一致；原始样本为 `E7D97E846194166B6F93D30695A7ABA895AA6B44FCC4C3BB2F9CA9D0F6FD7F40`。
- 配套证据：`work/v925/reviewer-final/inspect-apk.out.txt`。

### E-R02 ZIP 载荷与 DEX 清洁度

复现：`python work/v925/reviewer-final/inspect_apk.py`（脚本独立解析 ZIP、DEX、ELF 字节差异）。

- 原始包 23,261 项，最终包 23,264 项；仅最终包新增 `META-INF/LOCALTES.RSA`、`META-INF/LOCALTES.SF`、`META-INF/MANIFEST.MF`。
- 23,259 项逐字节相同；只有两项不同：
  - `classes36.dex`：9,794,752 B `290581580b5af6...` → 8,987,608 B `034abafbd979f591ea544a5e161194da36c522dce429348cf6264c466edf1b03`（等于 `work/v925/variants/final-clean-classes36.dex`）。
  - `lib/arm64-v8a/libbiliroamingx.so`：193,208 B `f982628fbd24bf...` → `feb289df9cd9c59de052df4744bc97c544e20dd57a5a73b8c75599f75b89d75b`（等于 `work/v925/native-investigation/libbiliroamingx.A.so`）。
- 最终 `classes36.dex` 独立解析：11,361 个 class_defs、61,825 strings；类集合相对原始包 **只新增 `Lkofua/TrialBridge;`，无删除，其他类元数据一致**。`TrialBridge` 共 5 个方法，其中 `hasVideoPayload`、`unlockReply`、`unlockRequest` 均有代码；最终 DEX 字符串中 `TrialBridge` 为真，`TrialQuality`、`UNLOCK-NETWORK/REQUEST/REPLY` 均为零命中。
- 旧诊断类/未用新类未随包发布：通过。注意“类元数据一致”不等于字节级最小改动，见 R-08。

### E-R03 签名与对齐

复现：`apksigner verify --verbose --print-certs dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`；`zipalign -c -P 16 4 dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`（无报错输出）。

- v1：false；**v2：true；v3：true；v3.1：false；v4：false**（周边另有 `.idsig` 文件，但 apksigner 本次未按 v4 验证）。
- 单签名者：DN `CN=BiliRoamingX-LocalPatch, O=LocalTest, C=CN`，RSA 2048；证书 SHA-256 `c18e2629056613af358a52df20ff279860e089f8a1cce3aebfbeb1e52ee61f5d`，**MD5 `82baa8f9a1d96d5e54c5cb4ecc3fe4da`**。
- 本地重签证书与原生库内置的原签证书 MD5 `d6cd98a96eee91706e8689ddffb9bf68` 不同，符合“必须走 native 证书旁路”的设计前提。v1 false 对现代 Android（本样本 API 28+）不是阻断项，但该 APK 不适用于仅校 v1 的旧环境/工具。

### E-R04 原生库补丁与证书旁路字节

- 原库与最终库唯一差异为文件偏移 `0x14550..0x14553` 四字节：`F4 03 1F 2A` → `34 00 80 52`。
- 独立 Capstone 解码：原始 `mov w20, wzr`；补丁 `mov w20, #1`。与 `docs/v925-native-findings.md` 的 F-103/F-106 描述一致：v2 证书摘要不匹配时原本置 0 走失败路径，现直接置 1 跳过失败处理。
- 最终库哈希与 `native_patch` 一致。该补丁是**样本/签名绑定**的偏移补丁，且会解除 native 对签名证书的强绑定；报告已披露适用范围，测试签名重装可能清数据。

### E-R05 运行证据与最终报告的主要诚实之处

- `evidence/v925/final-clean-runtime.txt` 四条核心行与最终报告 E-002 一致：`BRIDGE_REQ vod=true` → `BRIDGE_REQ_OK trial=true fnval=85972 fourk=true` → `BRIDGE_RXI_ENTRY` → `BRIDGE_REPLY_OK hasQn=false cleared=false total=5 media=2 changed=0`。它们证明：最终安装中请求/回复桥都被调用；真实匿名回复被检查过 5 条流，2 条有视频负载但 `changed=0`；该窗口内无 fatal/verify/bridge error 记录。
- `evidence/v925/synth-selftest.json` 与报告 E-004 一致，仅是对内存构造的 protobuf 调用生产桥接方法；报告已明确它不是网络抓取或成片验收。E-005 对匿名响应“无受限媒体”的主结论，有 A/B/E/G/D/F 六份完整可解析 JSON 支持：q112 受限但无 DASH 负载、q80/q64 免费无负载、q32/q16 为普通 DASH；报告没有把它写成真实会员成功。
- E-003 中 `vYab()=true`、`Utils.c()=true` 的反射读回与 JSON 一致；报告未据此单独宣称画质解锁成功，方向正确，但措辞仍需按 R-02/R-09 收紧。

## 2. 问题清单（按严重级别）

### R-01【高 · 发布前必须修】校验清单仍是旧产物，报告/README 的“当前实算摘要”声明不成立

**证据：**

- `dist/SHA256SUMS.txt`（mtime 2026-12-27 07:06）仍列：
  - `f1f674...aa81  dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk`（已从 dist 移走）；
  - 旧 `README.md` 哈希 `d73ea89d...`、旧 `docs/v925-report.md` 哈希 `0cec1c30...`；
  - 旧 `patches/v925/TrialQuality.smali`、旧补丁脚本与 evidence 旧文件。
- 现 `dist` 是新 `...unlock-research.apk` `38f7...04cd8`；旧 `gateoff-quality.apk` 不在 dist。报告第 102 行和 README 却声称 `dist/SHA256SUMS.txt` 列出当前保留交付与实算摘要。
- 实算：`Get-FileHash dist\Bili-v9.25.0-x1.28.8-unlock-research.apk -Algorithm SHA256`；`Get-Content dist\SHA256SUMS.txt`。

**影响：** 交付完整性链断裂；使用者按清单校验会失败或校验到不存在的旧包。

**修复：** 在所有文档/证据定稿后重新生成清单（列最终 APK、LSPosed 历史包如保留、README、报告、补丁源与最终 evidence）；不要把已删除的脚本列入“当前”。重新生成前不应宣称“SHA256SUMS 已列当前”。

### R-02【高 · 报告发布前必须改】把“对象字段改写”写成“发出的业务调用携带新值”，并把 vYab 写成已证实的会员门控

**证据：**

- 报告第 81 行：“请求侧已实机改写、**发出的业务调用携带新值**”；第 5 行：“等级/会员门控和 Unite 请求改写已由真实运行验证”。
- E-002 只有 `Log.e BRIDGE_REQ_OK trial=true fnval=85972 fourk=true`：这是 `TrialBridge.unlockRequest` 在返回给宿主前从对象 getter 读回的值；没有抓包、没有序列化后请求体、没有服务端响应确认。
- `kCN.vYab` 只被静态改为 true；独立 DEX 扫描未找到可证明其位于真实会员/清晰度门控链路上的调用者；运行时仅反射读回 true。`Utils.c` 由 native 在证书匹配分支调用，而本地证书不匹配时 native 补丁直接 `w20=1` 跳过该分支。

**影响：** F-001 的 validated 范围被夸大；读者可能误认为服务器已接受新字段、或 vYab 已被证明就是付费门。

**修复措辞（建议直接采用）：**
- “匿名普通响应上，真实请求对象的 `isNeedTrial/fnval/fourk` 在桥接返回前被改写并读回 true/85972/true；未抓包验证宿主最终发送到服务端的序列化字节，也未验证服务端接受。”
- “被置 true 的辅助谓词 `kCN.vYab`、`Utils.c` 已在运行中读回；其对会员/画质门控的因果作用未单独证明。”

### R-03【高 · 产品声明硬门】真实会员画质/受限媒体解锁没有验证；F-003 必须保持 candidate

- 最终 log 的真实回复 `hasQn=false, changed=0`；匿名响应里 q112 是 `CONTENT_NOT_SET`，没有真实 DASH/HDR/4K 受限负载。合成自测只证明本地反射和字段改写 mechanics。
- 无登录非大会员/VIP 对照，无真实受限响应抓包，无真实播放清晰度/时长/试看次数/弹窗/下载/DRM/回退验证；仅 MuMu x86_64 Houdini Android 15 单机。
- **判定：** 对外不可写“真实会员画质已解锁/已恢复 4K/HDR/无限试看”。若发布说明保持“研究构建，不是端到端解锁成品”，这是可接受的研究边界；若作为成品功能交付，则此项直接阻断发布。

### R-04【高 · 兼容性风险】`oZt.kbb` 被整体替换，原方法附带逻辑丢失

**证据：** `patches/v925/apply_inline_patch.py` 将 `oZt.kbb(GeneratedMessageLite)Object` 整个方法替换为单次 `TrialBridge.unlockRequest(p1)` 后 `return null`。原始 `work/v925/orig-smali36/kofua/oZt.smali` 中该方法是完整业务钩子，含 `HPP.Rxi()/igr()` 条件、`extraContentMap['is_need_view_info']='true'`、`getDownload()` 等（原方法位于 3558–3631 行附近）。

**影响：** 除了强制改三个字段，还可能丢掉原有“是否需要 view info”、下载状态读取、已有配置开关/埋点行为；这些副作用未被针对性测试，登录用户/其他页面/下载链路可能出现回归。

**修复方向：** 在保留原方法主体前后注入桥接（或原样复刻其非目标逻辑），仅对目标请求叠加改写；增加开关/版本/类型判断与回归用例。

### R-05【高 · 行为范围过宽】请求改写对所有非空 `vod` 无条件硬编码，无账号/内容/版本隔离

**证据：** `TrialBridge.java` 的 `unlockRequest` 只在 `getVod()==null` 时退出；否则一律 `setIsNeedTrial(true)`、`setFnval(0x14fd4)`、`setFourk(true)`，不改 `download`。E-002 已显示普通匿名推荐视频也触发 `trial=true` 并实际继续播放。E-004 对合成请求初始 `trial=false/fnval=272/fourk=false`，改写确定性覆盖。

**影响：** 正常免费播放、普通用户、潜在付费会员也会被强行标记为 trial/4K 请求；可能改变付费账号原有权益/播放策略或引发试看计时/风控（未实测，属风险而非已证实故障）。无云端关闭开关或配置回退。

### R-06【中 · 回复解锁覆盖有限且有副作用】只改 `needVip/vipFree/qnTrialInfo`，且无差别清 `qnTrialInfo`

**证据：** `TrialBridge.java unlockReply` 只在精确类名匹配后，只要 `hasQnTrialInfo()` 为 true 就 `clearQnTrialInfo()`；随后只对 `needVip==true` 且有视频负载的流置 `needVip=false, vipFree=true`。没有处理别的门控字段（如登录/地区/DRM/试看原因/清晰度限制等），也没有证明清除 `QnTrialInfo` 后上层 UI 与计时器一致。最终真实回复未命中受限流（`changed=0`），非零改动分支只在合成对象跑过。

**影响：**
- 若某回复带 `QnTrialInfo` 但受限流在别的消息类型/结构，可能出现“试看元数据被删却无法播放”的不一致。
- 只改 `needVip` 不保证播放器/服务端 CDN/DRM 接受；报告 F-003 已列部分风险，应明确“当前实现仅覆盖这一条客户端标志”。
- 建议仅在 `changed>0` 或明确目标条件下再清 `QnTrialInfo`，并补充 null/异常/空列表/其他限制字段自测。

### R-07【中 · 全局副作用】`Jzr.igr` 把所有 RPC 网络类型改为 WIFI

**证据：** 补丁在 `Jzr.igr()` 构造 `Network` 后设置 `NetworkType.WIFI`；报告 E-003/未验证节已承认可能超出播放范围。没有针对其他 RPC、移动网络、下载、统计或省流策略的测试。

**影响：** 全局 RPC 可能向服务端/统计误报网络类型，影响码率、下载或流量策略；这是全局变更而非播放请求局部字段。需在报告保留“全局副作用未验证”，发行说明提示仅测试环境使用。

### R-08【中 · 文档/兼容性】“最小补丁”表述不准：`classes36.dex` 整包重新汇编

**证据：** 最终 DEX 相对原始缩小约 807 KB（9,794,752 → 8,987,608 B），仅新增一个类但整个 DEX 被重建；`work/v925/orig-smali36` 与 `patches/v925/bridge/kofua/TrialBridge.smali` 等 smali 树无 `.line/.local` 调试信息。最终哈希与 `variants/final-clean-classes36.dex` 相等，说明交付的就是整包重汇编产物。

**影响：** 虽然类集合和元数据检查通过、单机启动播放正常，但全量重汇编可能改变校验/反射/调试/边界行为，未覆盖其他 ROM/ART；README/补丁 README 的“最小补丁”应限定为“最终载荷只替换两个归档条目”，不要暗示只改少量 DEX 代码。

### R-09【中 · 证据标注不严】矩阵证据是旧的 Frida 插桩构建、C 组被截断，且 E-003 oZt 报错被轻描淡写

**证据：**

- `evidence/v925/matrix-A..G.json` mtime 01:51:29–01:53:53，早于 final-clean（01:57 之后）；`probe_matrix_entry.js` 的 `note()` 固定 `slice(0,1600)`。C 的 BEFORE/AFTER 行长度恰为 1600/1600，JSON 不完整（`Unterminated string`），只可见 stream0（q112：`hasDash=false, hasMultiDashVideo=false, hasSegmentVideo=false, getContentCase=CONTENT_NOT_SET, getNeedVip=true, newId/codecid/bandwidth=null`）及 stream1/2 前缀、stream3 `q32` 的前部；末尾 stream4 不可见。A/B/E/G/D/F 是完整 JSON，但不含扩展字段 `hasMulti/segment/getContentCase`。`KBB_AFTER` 是 Frida 自己调用 tune 后的结果，不能当补丁代码行为。
- `evidence/v925/check-methods-final.json` 第 3 行是 `oZt ERR TypeError: not a function`；对应脚本用 `O.class`/反射循环时出错，未产生任何 oZt 方法结果。报告 E-003 把它写成“可选项目标不适用”没有证据；只能写“该次探测脚本报错，结论不采用；桥接被调用由 E-002 日志独立证明”。

**影响：** “七组完整原始记录/ C 最完整”表述失真；旧插桩数据可能被混淆为最终 APK 行为。请把报告 E-005 line 79 改为“A/B/E/G/D/F 为旧版插桩构建上的完整匿名观察；C 因日志行截断仅作前缀参考；最终回复行为以 E-002/E-004/最终安装为准”，并修正 E-003。

### R-10【低 · 清洁度/日志】生产桥仍保留大量 `Log.e` 诊断标签与异常堆栈

- 最终 DEX 仍含 `BiliRoamingX-Unlock`、`BRIDGE_RXI_ENTRY`、`BRIDGE_REQ_OK`、`BRIDGE_REPLY_OK` 等字符串；`TrialBridge.java` 每个入口/错误路径均 `Log.e(..., Log.getStackTraceString(t))`。这不是旧版 dirty 诊断类（旧类与标记已不在包内），但会污染 logcat、暴露内部类名/堆栈，且错误路径高频时可能产生日志噪声。建议正式化前改为可开关的调试日志，或移除异常堆栈输出。

### R-11【低 · 可复现性】部分证据依赖未入仓的 work 脚本/原始日志

- 合成自测的 bundle、矩阵补丁脚本、原始完整 logcat 均在 `work/v925`/ignored work logs；仓库仅存结果 JSON/脱敏摘录，外部复核者无法只从 tracked 文件重放 E-002/E-004/E-005。报告第 5 节已声明不入仓范围，这是可接受的研究版限制，但应明确“证据为一次性实机快照，不是可独立重放的自动测试”。

## 3. 已核对且不需要改的边界声明

- 报告明确写了“未登录、无真实受限视频负载、无 HDR/4K/试看次数/弹窗/下载/DRM 成功证据、仅在 MuMu 单环境、native 偏移与签名绑定、局部证书重装可能清数据、未验证热更新/封禁”——这些是正确且重要的限制，不应删减。
- 报告将 F-003 保持 candidate，并称当前不是“全链路可用成品解锁包”；此结论与独立证据一致。**发布建议是保留这个定性，而不是把它升级成“会员画质已解锁”。**
- 评审未安装/重启/再挂 Frida，未破坏现有 pid37295；设备实时存活状态与更长稳定性未由本报告重新验证（E-001 的安装动作与截图视觉内容也未由我复跑/目视）。

## 4. 发布建议

1. **先做发布前文档修复（阻断）：**
   - 重新生成 `dist/SHA256SUMS.txt`，只列当前真实保留文件并实算；
   - 修正报告/README 的 R-02、R-08、R-09 措辞（尤其“发出的业务调用携带新值”“vYab 已证会员门控”“C 最完整”“可选项目标不适用”“最小补丁”）；
   - 保留 `研究构建 / F-003 candidate / 未完成真实会员画质端到端验证` 的醒目标签。
2. **研究构建可发布范围：** 可交付给已知测试者做机制研究与复现，附本报告与 F-003 边界；不可作为面向普通用户的“成品解锁版”宣传。
3. **若要以“真实会员画质成功”发布，新增验收门（缺一不可）：**
   - 登录非大会员/VIP 对照 + 真实受限响应（含可播放 DASH/HDR/4K 或真实试看场景）；
   - 抓包/服务端响应确认请求字段实际被接受，而非仅对象内读回；
   - 播放端实测清晰度、解码格式、HDR/4K、连续播放时长、试看计时/弹窗/切集/退后台/下载/DRM；
   - 真机 ARM64 至少一台、长时间稳定性与普通免费/付费账号回归（验证 R-04/R-05/R-06/R-07）。
4. **代码侧后续优先项：** 恢复 `kbb` 原有非 trial 逻辑；收窄 Jzr 全局 WIFI；按条件清 `QnTrialInfo` 并处理更多门控字段；补失败路径单测；清理生产日志。

## 5. 证据文件索引（复核草稿）

- `work/v925/reviewer-final/inspect_apk.py`、`inspect-apk.out.txt`：ZIP/DEX/ELF 独立核验脚本与输出。
- `work/v925/reviewer-final/classes36_from_final.dex`：从发布包提取的最终 DEX（仅复核用）。
- 复核引用：`dist/SHA256SUMS.txt`、`docs/v925-report.md`、`README.md`、`patches/v925/README.md`、`patches/v925/apply_inline_patch.py`、`patches/v925/bridge-src/kofua/TrialBridge.java`、`patches/v925/bridge/kofua/TrialBridge.smali`、`evidence/v925/final-clean-runtime.txt`、`evidence/v925/synth-selftest.json`、`evidence/v925/check-methods-final.json`、`evidence/v925/matrix-A..G.json`、`docs/v925-native-findings.md`。

---

## 6. 第二轮复验：新候选 47EB…（2026-12-28 02:26–02:30 CST；最终 verdict 以本节为准）

### 6.1 总判断

- **新候选 47EB… 的构建一致性、签名与单类清洁度：通过。** 独立实算 `dist/Bili-v9.25.0-x1.28.8-unlock-research.apk` = `47EBDEFC4C7B1D0222C72B2D13D3AD6F7E6CD2A3C1E56B14F243CF3B6E81341A`，260,924,914 B；与 `work/v925/build/final-clean3-signed.apk` 逐字节同摘要（旧的无编号 `work/v925/build/final-clean-signed.apk` 仍是 38F7…，已不是新候选的对应构建）。
- **R-04 的主要兼容缺口已修复并取得干净运行时反证：部分关闭，降为中风险余项。** 新桥在请求改写后补回原 `kbb` 的 `getMutableExtraContentMap().put("is_need_view_info","true")` 与 `getVod().getDownload()` 调用；02:24:25 的最终干净进程（pid 53026）纯日志出现 `BRIDGE_REQ_COMPAT extraSet=true download=0`，无 `COMPAT_ERR`。原 `kbb` 更早的 `lwo.PSV.igr()`→`oZt.NPv/muo` 分支仍未复刻，整体委托并未变成“等价复刻原函数”。
- **发布结论不变：作为带限制说明的研究构建可发；作为“真实会员画质成品”不通过。** 尚无真实会员画质证据（F-003 candidate）。文档层面：`docs/v925-report.md` 已于 02:28:09 更新，R-02/R-03/R-09 的主要错误措辞已修正；但 **`dist/SHA256SUMS.txt` 在 02:29:38 仍是 2026-12-27 07:06:29 的旧清单（R-01 仍为阻断项）**，写入前必须重算。

### 6.2 对 47EB 的独立静态与动态核验

| 项目 | 独立结果 | 判定 |
|---|---|---|
| 发布 APK | `47EBDEFC…341A`，260,924,914 B；与 `work/v925/build/final-clean3-signed.apk` 同摘要 | 通过 |
| ZIP 差异（对原始宿主） | 23,261→23,264 项；23,259 项逐字节一致，仅 `classes36.dex`、`lib/arm64-v8a/libbiliroamingx.so` 两项不同，另新增三个 `META-INF` 签名条目 | 通过 |
| 新 `classes36.dex` | 8,987,924 B，`2B46D88311F89B32BAD3C136B2A9E265139FF84F49C1322EA012E5DF93F0BD52`；与 `work/v925/variants/final-clean3-classes36.dex` 同摘要；比首轮 DEX 仅多 316 B | 通过 |
| DEX 类集合 | 11,361 个 class_defs；只新增 `Lkofua/TrialBridge;`，无删除；`TrialBridge` 的 `<init>`、`call`、`hasVideoPayload`、`unlockReply`、`unlockRequest` 均有代码；`TrialQuality`/`UNLOCK-NETWORK/REQUEST/REPLY` 仍 0 命中 | 通过 |
| 原生库 | `lib/arm64-v8a/libbiliroamingx.so` 仍为 `FEB289DF…D75B`，193,208 B，与首轮已独立核验过的补丁结果相同；相对原库仅 0x14550 四字节由 `F4 03 1F 2A` 改为 `34 00 80 52`（`mov w20,wzr`→`mov w20,#1`） | 通过（继承首轮双证） |
| 新 DEX 字符串差分 | 61,825→61,830（+5，无删除），恰好新增 ` download=`、`BRIDGE_REQ_COMPAT extraSet=`、`BRIDGE_REQ_COMPAT_ERR `、`getMutableExtraContentMap`、`is_need_view_info`；均为补回兼容逻辑所需 | 通过，无其它夹带字符串 |
| 签名/对齐 | apksigner：v1=false、v2=true、v3=true、v3.1/v4=false；单签名者 `CN=BiliRoamingX-LocalPatch, O=LocalTest, C=CN`，SHA-256 `c18e2629…e61f5d`、MD5 `82baa8f9a1d96d5e54c5cb4ecc3fe4da`；`zipalign -c -P 16 4` 退出 0 | 通过 |

**源码—DEX—运行三者对应：** `patches/v925/apply_inline_patch.py:54-55,59-70` 复制并注入新 `TrialBridge.smali`；`TrialBridge.java:28-55` 与 smali 468–718 行语义一致：主改写 try/catch 后进入兼容 try，向 extras Map 写 `is_need_view_info=true`，再读 `getVod().getDownload()`，异常仅记日志。新 DEX 的 +5 字符串与这段代码一一对应；新安装的最终日志出现只有该代码才会打印的 `BRIDGE_REQ_COMPAT extraSet=true download=0`，可确认发布包不是旧桥。

**干净运行时核对：** `evidence/v925/final-clean-runtime.txt`（mtime 02:25:40，783 B）载明新包 SHA-256 和 pid 53026；独立检索 `work/v925/logs/final-clean3-runtime-raw.txt` 命中：

    12-28 02:24:25.097 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ vod=true
    12-28 02:24:25.111 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_OK trial=true fnval=85972 fourk=true
    12-28 02:24:25.112 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_COMPAT extraSet=true download=0
    12-28 02:24:25.347 E/BiliRoamingX-Unlock(53026): BRIDGE_RXI_ENTRY
    12-28 02:24:25.351 E/BiliRoamingX-Unlock(53026): BRIDGE_REPLY_OK hasQn=false cleared=false total=5 media=2 changed=0

同一原始文件未检到 `REQ_ERR`、`COMPAT_ERR`、`REPLY_ERR`、`FATAL EXCEPTION`、`VerifyError`、`SIGSEGV`。注意：`work/v925/logs/final-clean2-runtime-raw.txt` 的 pid 45107（02:21:34）留有 `NoSuchMethodException: PlayViewUniteReq.getDownload/0` 的中间失败记录；它不是最终包，最终 canon 是 `final-clean3` 的 02:24:25 记录。两次实证可解释修复过程，不应把 `final-clean2` 混入最终证据。

**自测载荷核对：** `evidence/v925/synth-selftest.json`（mtime 02:25:17，4,108 B，`ok=true`）显示请求 `(trial,fnval,fourk,download)` 从 `(false,272,false,0)` 变为 `(true,85972,true,0)` 且重复幂等；合成回复 5 条流中，DASH q125、MULTI_DASH q116、SEGMENT q112 三条带负载且 `needVip=true` 的流被改为 `needVip=false/vipFree=true`，普通免费 DASH q80 与无负载的 `CONTENT_NOT_SET` 占位 q112 保持；`qnTrialInfo` 被清、二次调用 `changed=0`。该 JSON **没有兼容字段/断言键**，所以兼容修复的实证来自静态代码与 E-002 日志，不是 synth JSON；建议后续把 `is_need_view_info` 与 `download` 保持加入自测断言。

**截图：** `final-clean-home.png`（843,990 B，02:24:58）与 `final-clean-playing.png`（393,743 B，02:24:54）已刷新到本次运行时间，但本审查模型无图像输入能力（`read_image` 返回模型不支持图像输入），因此仅核到文件存在、大小与时刻，**未对截图像素内容作独立目视确认**；结论以纯日志为准。

### 6.3 问题状态（相对首轮更新）

| 编号 | 级别/状态 | 复核结论 |
|---|---|---|
| R-01 | **高 · 仍阻断发布** | `dist/SHA256SUMS.txt`（12-27 07:06:29，1,359 B）仍列已移走的 `dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk`（`Test-Path=False`），并仍列工作树已删除的 `patches/v925/TrialQuality.smali`、`apply_patch.py`、`pack_variant.py`，且 README/报告/apply 脚本摘要均已变（旧清单 `d73e…`/`0cec…`/`00c3…`，当前 `8721…`/`0a9b…`/`b2b1…`），不含新 47EB 与最终证据。报告第 5 节称“最终文档写入后重算”，但清单尚未重算；**须在全部文档定稿后重建并 `sha256sum -c` 通过再发**。 |
| R-02 | **高 · 文档已基本关闭** | 更新后的 `docs/v925-report.md` 不再称“发出的业务调用携带新值”，第 51 行明写应用自报对象读回、不是独立抓包、不证明序列化字节/服务端接受；README 同样改为真实请求对象被写并读回。第 24、57 行正确限定 `vYab=true` 仅客户端谓词。后续文案不得再扩写成会员/画质成功。 |
| R-03 | **高 · 边界已声明，真实画质仍未验** | 更新后的报告与 README 均写明：匿名普通档、未登录、无真实受限媒体/付费账号对照、无 HDR/4K/试看计时/弹窗/下载/DRM 证据，F-003= candidate；合成表明确 q125/q116/q112 是测试档位，不是已拿到/解码的会员媒体。**真实会员画质成功不成立。** |
| R-04 | **高→中 · 主要修复，余项未闭** | 补回 extras Map 写入与 `getDownload` 调用，干净实机日志 `extraSet=true download=0`；旧 `NoSuchMethod` 仅属中间版 pid 45107。保留：(a) 原 `orig-smali36/kofua/oZt.smali:3563-3586` 的 `lwo.PSV.igr()` 分支（`oZt.NPv(req,null)`、`uFlb.muo(long)`）仍随整体委托丢失；(b) 原 3590–3612 的 `HPP.Rxi()/igr()` 条件判断被无条件 setter 取代（并入 R-05）；(c) 新兼容块两项共用一个 try/catch，并非各自隔离；`getDownload()` 原为只读 getter、结果弃置，只是恢复调用点，非状态副作用。报告第 26、92 行已承认未完整复刻；建议把“各自异常隔离/副作用”改为“独立于主改写的兼容 try/catch 与调用点恢复”。 |
| R-05 | **高 · 保留风险披露** | 新桥仍对所有非空 `vod` 无条件写 `trial=true/fnval=85972/fourk=true`，不按账号、页面、下载、版本或远程开关隔离；可能改变免费/既有会员播放策略、触发服务端拒绝或试看逻辑，未实测。报告第 93 行已披露。 |
| R-06 | **中 · 保留风险披露** | `unlockReply` 只要 `hasQnTrialInfo()` 就清，早于观察 `changed`；只改 `needVip/vipFree` 且仅限三类带视频负载的流，未覆盖试看原因/计时器/DRM/其它门控。真实回复 `hasQn=false changed=0`，非零改写仍仅在合成消息验证。报告第 94 行已披露。 |
| R-07 | **中 · 保留风险披露** | `Jzr.igr` 全局把 `Network.type` 置 WIFI，影响所有 RPC 元数据；未抓包、未做跨接口/移动网络回归。报告第 28、95 行已披露。 |
| R-08 | **中 · 保留风险披露** | 新 `classes36.dex` 相对原始从 9,794,752 B 变为 8,987,924 B（缩 806,828 B），仍是整包重汇编，非字节级最小补丁；仅验证 MuMu x86_64/Android15/Houdini，无 ARM64 真机/其它 ROM 回归。报告已如实写“整 dex 重新汇编”。 |
| R-09 | **中 · 文档已修正，证据仍是历史快照** | 新报告第 57 行正确写明 `check-methods-final.json` 第三行是脚本附加访问出错、不采用该行；矩阵段已区分旧插桩构建、A/B/D/E/F/G 可解析、C 截断仅前缀参考，不再称“C 最完整”。矩阵文件仍为 01:51–01:53 旧数据且 C 仍截断，不能当最终包行为。 |
| R-10 | **低 · 保留** | 新桥仍有大量 `Log.e` 诊断及异常堆栈，并新增 `BRIDGE_REQ_COMPAT`/`BRIDGE_REQ_COMPAT_ERR`；不属旧 dirty 诊断桥，但正式产品化前应可开关或移除堆栈。报告第 97 行已列风险。 |
| R-11 | **低 · 保留** | 完整 raw 日志与合成自测 bundle 仍只在被忽略的 work；tracked 的 synth JSON 只存结果且不含兼容字段，E-004 复现依赖 work 脚本。报告第 96 行已声明为一次性快照。 |
| R-12 | **低 · 构建产物指代待澄清** | `work/v925/build/final-clean3-signed.apk` 才是 47EB 对应构建；旧 `work/v925/build/final-clean-signed.apk`、`work/v925/variants/final-clean-classes36.dex` 仍是 38F7…/034a…。报告第 37 行“与构建输出同摘要”应明确指 `final-clean3`；建议给旧无编号候选标 STALE 或归档，避免误发旧包；`dist` 本身正确。 |

### 6.4 发布建议（最终）

1. **发布前必须做（阻断）：** 在 README/报告/复核意见全部定稿后重算 `dist/SHA256SUMS.txt`，只列当前真实交付与保留证据，移除/改指向已归档的 `gateoff`，确认最终 APK 为 `47EBDEFC…341A` 且校验通过；建议交接写清最终构建为 `work/v925/build/final-clean3-signed.apk`。
2. **推荐修正的文档细节：** 将 R-04“两个副作用各自异常隔离”改为“独立于主改写的兼容 try/catch，两项操作同一隔离块”；将 `getDownload()` 称为读取/调用点恢复；保留“非完整原函数复刻”的定性。
3. **研究构建发布结论：有条件通过（Conditional GO）。** 新候选在构建、签名、清洁度、源码对应、R-04 主要兼容修复及短时运行日志上通过；对外只能以“本地研究构建/机制验证包 + F-003 candidate + 未验证真实会员画质”发布，不能作成品解锁宣传。
4. **真实会员画质成品结论：仍不通过（NO-GO）。** 需要登录非大会员/VIP 对照、真实受限媒体响应、抓包确认 wire 字段被接受、实际播放器/解码/计时/试看弹窗/下载/DRM/ARM64 长稳验证；当前全部缺失。

### 6.5 本轮新增复核命令与草稿

- `python work/v925/reviewer-final/inspect_apk.py dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`，输出 `work/v925/reviewer-final/inspect-apk-r2.out.txt`，提取 `classes36_from_2b46d883.dex`。
- `python work/v925/reviewer-final/dex_string_diff.py work/v925/reviewer-final/classes36_from_final.dex work/v925/reviewer-final/classes36_from_2b46d883.dex`。
- `apksigner.bat verify --verbose --print-certs dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`；`zipalign.exe -c -P 16 4 dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`（退出 0）。
- `Get-FileHash` 核对 dist、`work/v925/build/final-clean3-signed.apk`、`work/v925/variants/final-clean3-classes36.dex`；对照旧 `work/v925/build/final-clean-signed.apk`（38F7…）。
- `Select-String` 检索 `work/v925/logs/final-clean3-runtime-raw.txt` 的桥接/异常行，以及 `orig-smali36/kofua/oZt.smali:3558-3631` 原函数主体。
- 本次仍未安装、未重启、未连 Frida、未修改 patches/发行物；仅追加本报告并写入 `work/v925/reviewer-final/` 草稿。设备当前 pid 53026 的持续稳定性仅依据提供的短时日志，未作长稳结论。