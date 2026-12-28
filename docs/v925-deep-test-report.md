# 哔哩漫游X v9.25.0 / x1.28.8：虚拟机复测与联网深度核证

> 追加轮报告 · 2026-12-28（Asia/Shanghai） · 主报告见 [v925-report.md](v925-report.md)

## 摘要

本轮按“直接在虚拟机测试，并对解锁画质的疑点深度查证”追加了两类工作：在 MuMu Android 15 上继续实测已发布的 47EB… 研究构建，以及交叉核验公开协议、社区案例和本地 Kotlin 播放模型。**本地去资格门控的请求改写再次在真实播放中被观察到；回复侧合成改写只验证了本地 Java 对象字段，未证明对应 wire/服务端已切换会员流；真实付费画质、无限试看与消除计时的目标仍未达到，状态保持未完成。**

最重要的新事实有三条：

1. 研究 APK 在虚拟机正常触发真实 Unite 请求/回复，请求读回 trial=true、fnval=85972、fourk=true；匿名回复本轮仍无任何可触发的受限媒体，回复改写 changed=0。
2. 联网线索指向 9.x 的 Kotlin `KStreamInfo` 模型。静态核验确认该类及质量策略消费者真实存在于原始 9.25 样本，绝非无根据的传言；但本轮在匿名真实播放的同一进程中，旧 `PlayViewUniteReply` 有活实例，K 系列模型均未观察到实例、构造或 getter 调用。因此没有把“改 K 模型”当成已证实的修复，也没有交付未经验证的新 APK。
3. 要跨过当前证据断层，最小必需资源是一个可登录 B 站测试账号（普通等级、非大会员或已过期），在 MuMu 内登录后复测；不需要把密码写进文件或聊天。匿名请求无法替代真实会员流授权对照。

## 1. 实机范围与可复现性

| 项 | 本轮实测值 |
|---|---|
| 目标 | 原始 v9.25.0 / x1.28.8 的本地重签研究 APK（不是官方签名原包、不是旧 LSPosed 模块） |
| 安装路径 | `/data/app/~~W79F91gzaX3p1MxPgD6JYQ==/tv.danmaku.bili-U9JKQV2-iS0f1U4X_hQsRg==/base.apk` |
| 设备实算 SHA-256 | `47ebdefc4c7b1d0222c72b2d13d3ad6f7e6cd2a3c1e56b14f243cf3b6e81341a` |
| 环境 | MuMu，adb `127.0.0.1:16384`，Android 15，x86_64（Houdini 转译），720×1280 |
| 进程与账号 | `tv.danmaku.bili` PID 53026，匿名游客；应用位于 WM display 41 |
| 附件 | `evidence/v925/deep-test/` 下运行期摘录、归档的 35 行过滤 logcat（另有忽略目录中的 1411 行原始快照）、两份 JSON 计数、设备/截图指标、外部资料核证记录 |

重装或重启会使 WM 虚拟屏编号变化，本轮曾因向空 display 42 点击而没有交互，随后从 `dumpsys window displays` 确认 Activity/PID 位于 display 41；报告只采用 display 41 有效点击后的日志。Houdini 与本地测试签名意味着结论不等同 ARM64 真机、官方签名覆盖安装或热更新场景。

## 2. 虚拟机实测：旧路径真实触发，受限媒体仍未出现

### E-DT-001 实时桥接日志

通过 adb 点击推荐卡进入普通视频《解剖坚果墙后，我们才知道它为什么流泪...》，另测三体 IF 线互动视频及后续 UGC 页面。对 PID 53026 的 logcat 摘录显示 11:46、11:47、11:51 三次实际往返，每次均为：`BRIDGE_REQ vod=true` → `BRIDGE_REQ_OK trial=true fnval=85972 fourk=true` → `BRIDGE_REQ_COMPAT extraSet=true download=0` → `BRIDGE_RXI_ENTRY` → `BRIDGE_REPLY_OK changed=0`。前两次回复 `hasQn=false total=5 media=2`，11:51 为 `total=6 media=3`。原 11:46–11:51 三组摘录在事后对同一 PID 再次读取环形缓冲时得到复核：归档的完整过滤输出为 35 行，窗口内无 Fatal signal / VerifyError 文本（还包含 11:30 的四组同格式记录）；未过滤原始快照为 1411 行，留在忽略目录并记录哈希；没有历史 stdout 文件。补采时 PID 53026 存活。完整证据与命令见 [运行期观测](<../evidence/v925/deep-test/runtime-observations-20261228.md>)及[归档 logcat](../evidence/v925/deep-test/logcat-deep-filtered-20261228.txt)。

解释：请求的 trial/fnval/fourk 写入是可重复观察的；回复桥确实在宿主处理前被调用，并检查了 QnTrial 与全部流（窗口内 5 或 6 条，其中带视频负载 2 或 3 条），但没有匹配到可改写的受限媒体，所以 changed=0。这既不是“桥没触发”，也不是“已拿到真实会员视频”；现有合成自测 [synth-selftest.json](../evidence/v925/synth-selftest.json) 才是清除 QnTrial 与三类受限流改写的功能验证。

### E-DT-002 实际画质与截图边界

本轮使用可访问性树确认了首页、视频详情、标题、播放/互动切换和当前 Activity；在普通视频轻点唤出控制层后，UI 树没有可用的清晰度按钮/清晰度弹窗文本，后续盲点还进入了 StoryTransparentActivity。`screencap -d 4619827206730490921` 所得物理屏仍为 720×1280、单色全黑（PIL `getbbox()=None`，像素最大值≤30 的数量为0），无法从截图证明画面清晰度或试看弹窗消失。10 份原始 UI XML/两份 PNG 的逐文件指标已归档于 [截图与 UI 指标](../evidence/v925/deep-test/screenshot-ui-metrics-20261228.txt)，补采的 Activity/ABI/设备时间见 [设备快照](../evidence/v925/deep-test/device-check-20261228.txt)。于是本轮**没有取得“选中 HDR/4K/高码率并持续播放”的证据**；不从广告、标题、在线人数或请求参数推断真实流已升级。

### E-DT-003 新发现：Kotlin 模型真实存在，但在同进程匿名真实路径未观察到使用

全量原始样本扫描把早期只关注四个 DEX 的盲区补上：`classes22.dex` 真正定义了 `com.bapis.bilibili.playershared.KStreamInfo`（另有 playurl 同名不同包版本、KQnGroup、KVideoVod 等）。反编译证明它用 `kotlinx.serialization.protobuf`，`getNeedVip/getVipFree/getNeedLogin/getQuality` 是具体 getter；质量策略、下载、Story 等类对其有真实引用。静态摘录与原始哈希见 [KStreamInfo 静态证据](../evidence/v925/deep-test/kstreaminfo-static-20261228.md)，完整交叉引用表在忽略目录 `work/v925/deep-test/xref-KStreamInfo.txt`；这是核对社区“9.x 使用 Kotlin 模型”线索的关键收获。

运行期没有把“存在”误当成“当前已使用”：

| 观察 | 结果 | 证据 |
|---|---|---|
| 被动挂接 KStreamInfo 四个 getter、观察构造入口 | 四个 getter 各一个有 overload 的目标挂接成功；19 轮实例扫描计数均为 0（每种事件样本上限 10，JSON 只存前 10 轮记录），未记录 getter 或构造器回调命中 | [getter 探针](<../evidence/v925/deep-test/kstreaminfo-getter-probe-20261228.json>) |
| 同一 PID 内比较旧 protobuf 与新 Kotlin 模型的活实例 | 旧 `PlayViewUniteReply` = 2；KStreamInfo = KVodInfo = KVideoVod = KQnGroup = QnGroup = 0；挂接 KStreamInfo 与 KVideoVod 构造器后未记录任何构造回调命中 | [实例对照](<../evidence/v925/deep-test/model-instance-scan-20261228.json>) |
| 在普通视频轻点、尝试清晰度位置及后续播放期间 | 旧桥请求仍触发，K getter/构造仍无记录 | 上述 JSON 与 logcat 摘录 |

这支持一个有限结论：**在已测的匿名 UGC/互动/Story 路径中，旧 generated protobuf 回复仍被保留并是桥接的直接对象，没有观察到 K 系列参与该路径。**不能外推到登录会员的清晰度菜单、其他播放器分支或不同宿主版本。Java.choose 只统计采样时可从运行时枚举到的精确类实例，且本轮没有成功操作清晰的独立画质弹窗；因此保留“其他路径可能使用 K 模型”的候选，不把社区帖子或静态引用当作已经证实必须追改 K getter 的理由。

## 3. 联网深度核证：线索有价值，不能代替本机证据

检索核验了旧协议定义、社区 Frida 原型、9.x Kotlin 模型讨论及一个 AI 生成摘要；来源链接、原文快照位置、权重与交叉核对见 [外部资料核证记录](<../evidence/v925/deep-test/external-research-20261228.md>)。要点：

- **公开协议定义**提供旧 PlayViewUniteReq/VideoVod/QnTrialInfo/StreamInfo 的字段解释，与本地旧 protobuf 研究相符；它是社区镜像而非当前官方契约，仓库快照显示已于 2026-01-30 归档，不能覆盖本地新 Kotlin 模型。本次再次逐行核对：镜像 `StreamInfo.need_vip=6`、`need_login=7`、`vip_free=14`、`support_drm=17` 与本地 `KStreamInfo @ProtoNumber(6)/(7)/(14)/(17)` 一致；独立复核报告 R-DT-05 所称“`vip_free` 对本地 17 冲突”来自把 `supportDrm` 的注解误读为 `vipFree`。仍不据旧镜像断言当前服务端行为。
- **52pojie 的旧接口线索**：帖中通过旧 PlayURLMoss.executePlayView 取流再回填 Unite，且帖主以带用户信息回应匿名疑问。这支持“账号上下文可能改变可用流”的假设，但该帖是旧版本、无端到端抓包验收，不能证明当前匿名/低等级账号得到同结果。
- **Linux.do 的版本讨论**：目前保存的是飞读镜像正文，未留原站可达性/响应头证据。发帖者称 7.64 起旧方案失效，并称在 9.19 改旧 StreamInfo 后 UI 状态变了但实际取流未变，指向 KStreamInfo；别人又回复 8.14 仍可 4K。版本、环境和结论互相有差异，只作为静态线索；本地已证实 K 类存在，但匿名路径未观测到实例，不能直接套用其 hook。
- **GitCode 页面自标 AIGC**，正文需登录，仅可见摘要；其关于普通 UGC 试看失效的讨论限定在 7.77.0–8.0.0，不作为 9.25 的技术事实依据。

## 4. 结论与所需资源

| 编号 | 状态 | 结论 | 证据 |
|---|---|---|---|
| F-DT-001 | validated（本轮动态+既有源码/自测；原始日志为事后补采） | 47EB 研究包在 MuMu 匿名正常播放中重复触发真实请求改写与回复检查；回复无受限流时 changed=0；归档窗口无 Fatal/VerifyError | E-DT-001；归档 logcat、设备快照；主报告 E-001…、synth-selftest |
| F-DT-002 | validated（静态+动态存在） | 9.x KStreamInfo 等是原始样本真实 Kotlin 代码并有消费者；只改旧 `PlayViewUniteReply` 不自动证明覆盖全部新模型 | E-DT-003；K getter 探针；原始 classes22、DEX xref |
| F-DT-003 | candidate（范围限定负观测） | 已测匿名路径未观察到 K 模型构造/getter/实例；登录态或特定清晰度菜单是否使用未确认 | E-DT-003；两份 K 探针 JSON、logcat |
| F-DT-004 | open / candidate | 非大会员真实会员 HDR/4K/高码率完整播放、无限试看与消除计时尚无端到端证据；社区旧法不可直接当成品 | 本轮实机、外部资料与主报告 R 系列局限 |

**为什么需要问题和账号**：设备 root、adb、Frida、重签、反编译和本地合成测试环境均已具备，不需要另购硬件或其他工具。真正阻塞是可供测试的登录态与可见可量化的付费流。请在已运行的 MuMu 实例中自行扫码/验证码登录一个普通非大会员测试账号（最好同时准备一个本来可试用会员画质但不能免费看的普通 UGC 样例）；或提供短期测试 `access_key` 供只读对照后撤销。不要把账号密码写进仓库/报告或聊天。

拿到登录态后的验收顺序：① 记录账号等级/会员类型（不落盘令牌）；② 同 BV 在原版与研究包各冷启播放，区分免费流、试看流、完整会员流；③ 记录真实请求 trial/fnval/fourk 与回复中 DASH 负载、StreamInfo needVip/vipFree、K 模型是否实例化；④ 实际选择 HDR/高帧率/4K并播放超过旧试看窗口，验证是否自动降画质、提示条是否消失、媒体 Range 是否持续成功；⑤ 若证实 K getter 被调用，再做独立 K 路径补丁、合成自测与独立复核。当前最终研究 APK 保持原哈希，未因本轮未证实的假设改动。

## 5. 独立复核整改记录

全新独立复核员 `review-v925-deep` 的原始报告保存在 [review-v925-deep.md](review-v925-deep.md)：新增研究文档内容 GO，真实会员画质维持 NO-GO/candidate；发布一致性曾因清单过期（R-DT-01）与原始日志缺失（R-DT-02）为 CONDITIONAL GO。执行侧整改如下，不改动原始复核报告，也不改动 APK 字节：

- R-DT-01：终稿落盘后重算 `dist/SHA256SUMS.txt` 并全量复验；纳入本轮新增报告、证据与原始过滤 logcat。
- R-DT-02：补档同 PID 53026 的环形缓冲快照（未过滤 1411 行存于忽略目录，过滤 35 行归档，哈希见运行期观测），并在报告中注明事后补采、无历史 stdout、稳定性只限该窗口。
- R-DT-03：统一编号为 E-DT-001 桥接日志、E-DT-002 截图/UI 边界、E-DT-003 K 模型；运行期证据同步。
- R-DT-04：不再以原站 Cloudflare 阻挡作未留档断言，只引用保存的飞读镜像正文并注明原站可达性无证据。
- R-DT-05：**复核员意见不成立，已纠正。** 重新核读本地 `KStreamInfo.java`：891–893 行 `@SerialName("supportDrm")` 对应 `@ProtoNumber(number = 17)`，901–903 行 `@SerialName("vipFree")` 对应 `@ProtoNumber(number = 14)`；生成描述符亦为 `vipFree` 序号 14、`supportDrm` 序号 17。镜像 `playershared.proto:825/831` 的 `vip_free=14`、`support_drm=17` 与本地一致，不存在该字段冲突。仍保留“公共仓库已归档、非官方、不可单独证明行为”的限定。
- R-DT-06：GitCode 旧版讨论明确限定为 7.77.0–8.0.0 且页面自标 AIGC。
- R-DT-07：摘要与 README 补充“仅本地 Java 对象、非 wire/服务端”；归档完整过滤日志，注明 `cleared` 是输入 `hasQn` 的回显。
- R-DT-08：显式说明每种事件仅存最多 10 条样本、19 是 counts.SCAN_TOTAL 的最后一轮总数；探针只给 KStreamInfo/KVideoVod 挂构造器，无回调命中。
- R-DT-09：补设备/ABI/Activity 快照与 10 份 UI XML/2 份 PNG 的指标归档，注明快照为补采而非历史全栈。

复核员给出的真实会员画质结论保持不变；最终包仍为 47EB…341a，清单只重算文档/证据，不重新打包 APK。
