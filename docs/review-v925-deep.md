# 独立复核：v9.25.0 / x1.28.8 深测与联网核证（review-v925-deep）

- 复核对象：`docs/v925-deep-test-report.md`、`evidence/v925/deep-test/`（4 个文件）、`docs/v925-report.md` 第 6 节、`README.md` 追加复测 bullet，及对应的忽略目录原始工作件（`work/v925/deep-test/`、`patches/v925/`、`work/v925/logs/`）。
- 复核角色：独立复核员（只读审计）。未改 APK、补丁源码、证据、README、主报告；未操作模拟器、Frida；未安装任何包。唯一写入为本文件。
- 复核日期：2026-12-28（Asia/Shanghai）。工作目录 `D:/DSH Workspace/bilibili x`，HEAD `76ac58e`。

## 0. 结论先行

| 对象 | 结论 |
|---|---|
| 新增研究文档的内容（诚实性、结论边界、对负观测的克制） | **GO**。未发现把 Java 对象改写说成 wire/服务端/真实会员流解锁，未发现把 `changed=0` 或 K 负观测外推，外部引文与快照逐条对得上。 |
| 本轮交付包（文档 + 证据 + 清单一致性） | **CONDITIONAL GO — 1 项 blocking（R-DT-01）+ 1 项 major（R-DT-02）修完即 GO**。当前 `dist/SHA256SUMS.txt` 与本轮改后的 README/主报告不一致，不能原样发布。 |
| 真实会员画质（HDR/4K/高码率、无限试看、消除计时） | **NO-GO / candidate（F-DT-004 open）**。本轮没有登录账号、没有受限媒体流、没有真实播放验收；文档存在不改变该状态。 |

一句话：**研究记录写得诚实、克制、基本可复现，可以收；但清单没重算，本轮 logcat 没存原始文件，这两件修完才算交付闭环。真实会员画质保持未验证。**

## 1. 复核方法与已执行检查

- 逐行对照：深测报告 74 行、运行期观测 58 行、外部核证 16 行、两份 JSON、主报告第 6 节（108–110 行）、README 第 5–10 行。
- 哈希：对 `dist/SHA256SUMS.txt` 全部 26 条重算（`Get-FileHash -Algorithm SHA256`），并算本轮 5 个新增文件（深测报告 + 4 个证据文件）的摘要；核对文件 mtime。
- APK：`aapt2 dump badging` / `apksigner verify --print-certs`；Python `zipfile` 逐条对比原包与研究包（23261 vs 23264 条目、逐条 SHA-256）；比对 `work/v925/build/final-clean3-signed.apk`。
- 源码：通读 `patches/v925/apply_inline_patch.py` 第 50–87 行、`TrialBridge.java`、`kprobe_entry.js`、`kscan_entry.js`、`run_kprobe.py`、`run_kscan.py`；读 jadx 模型头部/注解/getter。
- 图像与 UI：PIL 实测 `ctrl.png`/`current.png` 像素统计；对全部 10 份 `ui*.xml` 统计关键词（清晰度/画质/4K/HDR/高帧率/杜比/三体/解剖坚果墙/StoryTransparentActivity 等）。
- 外部资料：对 `work/v925/deep-test/web/` 的 `pojie.txt`、`feedbbs.txt`、`gitcode.html`、`gitcode.txt`、`proto.txt`、`playershared.proto` 做关键词计数与上下文摘读。
- 日志溯源：在 `work`、`evidence` 下的小文件（.txt/.log/.md/.json）检索 `11:46:41`、`11:51:53`、`11:47:43`；列出 `work/v925/logs`、`work/v925/deep-test/logs` 全部文件。

## 2. Findings（R-DT-xx）

### R-DT-01【blocking】SHA256SUMS 与本轮改后的 README、主报告不一致，且未收录新增深测证据

- **位置**：`dist/SHA256SUMS.txt:5-6`；对照 `docs/v925-report.md:102`（“`dist/SHA256SUMS.txt` 在最终文档写入后重算，只列当前保留文件”）。
- **核对结果**：清单 mtime 02:30:58，早于本轮 11:55:06 对 `README.md` 与 `docs/v925-report.md` 的追加。26 条复算：**24 对、2 错、0 缺失**。
  - `README.md`：清单 `872197eb450f…`，实际 `4f544f573130eee0d404217ae93c438e31674fd52009356e82c82bab0008f869`。
  - `docs/v925-report.md`：清单 `1d40b9633ff1…`，实际 `cd273eb182a316731384c6f2b0ebc4aac6d1c7359742380a0f6886ad3a20d8a1`。
  - 本轮 5 个新增文件均不在清单内：`evidence/v925/deep-test/` 的 4 个文件（`runtime-observations-20261228.md` 5650 B、`external-research-20261228.md` 3847 B、`kstreaminfo-getter-probe-20261228.json` 2000 B、`model-instance-scan-20261228.json` 1076 B）与 `docs/v925-deep-test-report.md`（10108 B）。
- **判断**：本轮“追加”动作使主报告 L102 的断言变为不成立；这不是研究结论问题，是交付自洽性问题，按发布门作 blocking。
- **修复**：在全部文档定稿后重新生成 `dist/SHA256SUMS.txt`（覆盖 README、主报告、深测报告与 4 个证据文件；本复核文档若纳入，需在其定稿后计算；或明确声明不计入并在 README 写明），再跑一遍全量校验并记录“26+N/26+N 全过”。

### R-DT-02【major】本轮 11:46–11:51 三组 logcat 仅存二级摘录，没有原始 logcat 文件；F-DT-001 动态侧不可独立复核，“无新增崩溃”无法从原始输出验证

- **位置**：`docs/v925-deep-test-report.md:32`（“完整摘录与命令见运行期观测”）、`docs/v925-report.md:108`、`evidence/v925/deep-test/runtime-observations-20261228.md:11-29`。
- **核对结果**：
  - 在 `work`、`evidence` 小文本文件中检索 `11:46:41`、`11:47:43`、`11:51:53`，**唯一命中是 `runtime-observations-20261228.md` 自身**。
  - `work/v925/deep-test/logs/` 仅有 `kscan-report.json`（11:49:38，720 B）与 `kprobe-report.json`（11:52:06，1595 B）；`work/v925/logs/` 最新文件为 02:24–02:25 的 final-clean 产物。本轮没有 `logcat-deep-*.txt` 之类的原始导出。
  - 三组数值本身自洽：11:46:41.220→.381、11:47:43.177→.338、11:51:53.621→.755，字段顺序与 `TrialBridge.java` 的日志语句一一对应；`total=5 media=2` 两次、`total=6 media=3` 一次、三次均 `hasQn=false cleared=false changed=0`。两份探针 JSON 的 `pid=53026` 且 mtime 在其后，可佐证进程在该时段存活。**没有发现伪造或抄错迹象**，但审计只能到摘录层。
  - 由此，“无新增 Fatal signal / VerifyError”只能读作“手抄摘录里没有这两类行”，不能读作“原始过滤输出的完整证明”；“完整摘录”措辞过强。
  - 探针附加时段也未写入证据：由 `run_kprobe.py`/`run_kscan.py` 的循环时长与 `logs/*.json` mtime 反推，kscan 约 11:49:2x–11:50:1x（快照 11:49:38），kprobe 约 11:51:26–11:52:06（19 次扫描，覆盖 11:51:53 那一轮）。这只在忽略目录 mtime 里可推，正式证据未记。
- **修复**：趁 PID 53026 的 logcat 缓冲还在，把 `adb -s 127.0.0.1:16384 logcat -d --pid=53026 -v time | Select-String 'BRIDGE_|Fatal signal|VerifyError'` 的完整输出落盘到 `evidence/v925/deep-test/`（含命令与执行时间）；补记两个探针的 attach/结束时间戳。若缓冲已滚掉无法补档，则把 F-DT-001 降为 candidate，或把措辞改为“依据运行期摘录，原始 logcat 未存档”。

### R-DT-03【minor】E-DT 编号在报告与证据文档之间错位

- **位置**：`evidence/v925/deep-test/runtime-observations-20261228.md:33` 标题为“E-DT-002 K 协议模型的静态存在与运行期缺失”；而 `docs/v925-deep-test-report.md:36-52` 把 E-DT-002 给“实际画质与截图边界”、K 模型为 E-DT-003。证据文档里没有截图边界的独立编号小节。
- **修复**：把 `runtime-observations` 第 33 行改为 E-DT-003，并给截图/UI 段补 E-DT-002 小节号（或统一只引用报告编号）。

### R-DT-04【minor】Linux.do 来源的“原帖 ID / 镜像 ID / Cloudflare 阻挡”未留档，快照内无任何 URL 或 ID

- **位置**：`evidence/v925/deep-test/external-research-20261228.md:10`；快照 `work/v925/deep-test/web/feedbbs.txt`。
- **核对结果**：`feedbbs.txt` 全文不含 `linux.do`、`3193849`、`211926`、`cloudflare`、`http`，只有正文；其余三行（52pojie、GitCode、GitHub proto）都能在快照中找到对应的页面标题/路径/提交号。正文转述本身准确（见第 3 节）。也就是说：**内容可核，来源链条不可核**。
- **修复**：保存抓取时的最终 URL、HTTP 状态/响应头（例如 curl -I 的输出）并写入证据注记；做不到就删去“原站被 Cloudflare 阻挡”这一未留档细节，只保留“飞读镜像正文快照（URL 见本表）”。

### R-DT-05【minor】社区 proto 镜像不仅“旧”，其 `vip_free` 编号已与本地模型冲突；文档未点明具体差异

- **位置**：`evidence/v925/deep-test/external-research-20261228.md:7`、`docs/v925-deep-test-report.md:58`；快照 `web/playershared.proto`。
- **核对结果**：镜像 `message StreamInfo` 为 `need_vip=6, need_login=7 … vip_free=14 … support_drm=17`；本地 `KStreamInfo.java` 为 `needVip @ProtoNumber(6)`、`needLogin @ProtoNumber(7)`、`vipFree @ProtoNumber(17)`（L852/L847/L892）。`need_vip/need_login` 一致，`vip_free` 已从 14 变 17。另 `proto.txt` 显示该仓库于 Jan 30, 2026 被 owner 归档（archived, read-only）。
- **判断**：文档已定性“社区镜像、非官方契约、早于本地 Kotlin 模型、不能覆盖新模型”，方向正确；但列出“编号”却未给这处冲突，读者若拿镜像编号做序列化会写错字段。
- **修复**：在 external-research 与深测报告 L58 各加一句：“镜像 `StreamInfo.vip_free=14` 与本地 `KStreamInfo.vipFree @ProtoNumber(17)` 不同，禁止用镜像编号构造/解析 x1.28.8 新模型；仓库已归档。”

### R-DT-06【minor】GitCode 摘要的版本限定被省略

- **位置**：`external-research-20261228.md:8`、`docs/v925-deep-test-report.md:61`、`web/gitcode.html` meta。
- **核对结果**：日期 2025-06-28 13:04:15、3,881 阅读、“登录后查看全文”、页尾“本文由 AtomGit 博客平台 AIGC 生成并经审核发布”均属实。meta description 原文限定“在多个哔哩哔哩客户端版本(**7.77.0至8.0.0**)中均存在”。报告只写“摘要称普通 UGC…番剧正常”，未带版本区间，易被读成 9.x 的现状。
- **修复**：补上“（摘要自限 7.77.0–8.0.0，早于 9.25 多个大版本）”。

### R-DT-07【minor】“请求改写 / 真实播放”措辞可再收紧，避免被读成 wire 或服务端层

- **位置**：`docs/v925-deep-test-report.md:7,11,32`；`README.md:10`。
- **核对结果**：主报告 L51、L86 与深测报告 L34 已明确“不是独立抓包、不证明序列化字节/服务端接受/实际画质”，且合成自测才是清除与改写的功能验证——**没有实质性过度声称**。但深测报告摘要（L7、L11）与 README L10 单独引用时，“请求改写”“正常触发真实 Unite 请求/回复”可能被二次传播为“服务端已收到改写”。另外 L32 写的固定序列省略了 `hasQn=false cleared=false`，且 `cleared` 在 `TrialBridge.java:68,89-90` 只是 `hadTrial` 的回显，不是清除动作的独立观测；报告未声称 cleared=true，但建议把完整日志行原样列出。
- **修复**：深测报告摘要与 README 各加半句“（仅 Java 对象字段；未抓包，不证明序列化后字节、服务端接受或真实会员流）”；L32 列出完整 `BRIDGE_REPLY_OK hasQn=… cleared=… total=… media=… changed=…`，并注明 `cleared` 为 `hasQn` 回显。

### R-DT-08【minor】探针证据的打包说明不足：样本上限、构造器范围、探针时段

- **位置**：`docs/v925-deep-test-report.md:48-50`、`runtime-observations-20261228.md:43-44`、两份 JSON、`kprobe_entry.js:3-4`、`kscan_entry.js:6`。
- **核对结果**：`kprobe_entry.js` 每 kind 最多留 10 条样本，故 JSON `samples` 只有 count 1..10 的 `SCAN_TOTAL`，而 `counts.SCAN_TOTAL=19`；“19 轮均为 0”成立的原因是任何 getter/构造/实例命中都会调用 `rec()` 产生新的 counts 键（`getNeedVip`、`CTOR_i`、`INSTANCE`），而 JSON 里只有 `CLASS_RESOLVED:1, HOOK_OK:4, CTORS:1, SCAN_TOTAL:19`，且 samples 合计 17 条未被 `slice(-25)` 截断。报告 L49 只写“无 KVideoVod 构造事件”，实际上 `kscan_entry.js` 同时对 KStreamInfo 与 KVideoVod 两个构造器挂钩，二者都无 CTOR 事件（events 仅 8 条 RESOLVED/CTOR_HOOKED）。
- **修复**：在证据注记里写明“样本每类上限 10；0 命中由 counts 键缺失判定”；L49 改为“两构造器均无构造事件”；补记探针起止时刻（见 R-DT-02）。

### R-DT-09【minor】若干口述细节未留档，其中 Activity 名不可从 UI dump 复核

- **位置**：`docs/v925-deep-test-report.md:32,38`、`runtime-observations-20261228.md:31,46,51-55`。
- **核对结果**：`ui*.xml` 全部 10 份实测——`ui4.xml`/`ui5.xml`（11:46:38/56）含“三体”，`ui-home.xml`（11:47:12）、`ui-normal.xml`（11:48:21）、`ui-controls.xml`、`ui-controls2.xml`、`ui-quality-attempt.xml`（11:51:42）含“解剖坚果墙”，与“11:46 三体 → 11:47 推荐卡进入普通视频”的叙述吻合；“无清晰度菜单”在多份 dump 中成立。但 **dump 内无 Activity 字段**，`StoryTransparentActivity` 无任何存档文本佐证；WM display 42 空点、Houdini 转译、frida-server-17、设备内 `sha256sum` 实际输出同样只有叙述/单行记录。
- **修复**：把 `dumpsys activity activities` 的当前 resumed Activity 行与 `getprop ro.product.cpu.abilist` 存档；做不到就把 Activity 名改为“据执行者记录”，不作为证据句。

### R-DT-10【说明，非缺陷】此前已披露的 `kbb` 整体替换与返回 null

- `apply_inline_patch.py:59-68` 确实把 `oZt.kbb` 整段替换为 `unlockRequest(p1)` 后 `return-object v0`（v0=0）。该点不是本轮新增，已在 `docs/review-v925-final.md:94-96`（R-04）与主报告 L92 披露，本轮文档延续“非完整原函数复刻”的定性，**无需重复记为缺陷**；深测报告“宿主处理前被调用”由 `Rxi` 入口插桩（`apply_inline_patch.py:73-82`）支撑，属实。深测报告未披露此点，不构成新隐瞒。

## 3. 已核对为真的关键事实（证据确认）

| # | 事实 | 独立核对依据 |
|---|---|---|
| 1 | 未把 Java 对象改写说成 wire/服务端/已解锁 | 主报告 L51“不是独立抓包；不证明序列化后字节、服务端接受或视频实际画质”、L86；深测报告 L34“既不是桥没触发，也不是已拿到真实会员视频”；README L8 |
| 2 | `changed=0` 语义正确 | `TrialBridge.java:64-90`：只对 `PlayViewUniteReply` 处理，`changed++` 仅当视频负载流 `getNeedVip()==TRUE`；`cleared` 打印的是 `hadTrial`。匿名三次回复 `hasQn=false` → 无 QnTrial 可清、无受限流可改，changed=0 与实现一致 |
| 3 | 不外推 changed=0 | 深测报告 L52“不能外推到登录会员的清晰度菜单、其他播放器分支或不同宿主版本”；L70 F-DT-004 open；L74 验收顺序 |
| 4 | 合成自测才是功能验证 | `evidence/v925/synth-selftest.json`：请求 false/272/false→true/85972/true 且 download=0；回复 5 条流中 q125/q116/q112 三条受限流改为 needVip=false vipFree=true，q80 免费流不动，q112 仅 CONTENT_NOT_SET 占位保持 needVip=true；changed=3 再调 0；与 E-004 描述一致 |
| 5 | `KStreamInfo` 静态存在与消费者 | jadx 模型头 L36 标明 loaded from `orig-dex/classes22.dex`；L37 `@Serializable`；L14-32 导入 `kotlinx.serialization.*`、`kotlinx.serialization.protobuf.ProtoNumber`；L990/L994/L1007/L1040 getNeedLogin/getNeedVip/getQuality/getVipFree 均有实体；`xref-KStreamInfo.txt` 42 处命中含 QualityStrategyService、TheseusPlayerQualityService、StoryQualityService、DownloadFloatLayerService、StoryRecommendGuideLayer$a 等 |
| 6 | 41 个 DEX、同名不同包旧类 | ZIP 枚举 `.dex` 恰 41 个；`classes26.dex` 含 `Lcom/bapis/bilibili/app/playurl/v1/KStreamInfo;`（旧包），playershared 描述符还分布于 classes2/7/8/9/10/11/12/18/19/22/25/35 |
| 7 | 探针负观测与报告一致，未说成“证明未使用” | 两份 JSON 均 `pid=53026`、`installed_apk_sha256=47eb…`、`android=15`/x86_64；kprobe counts 无任何 getter/CTOR/INSTANCE 键；kscan `instances`：PlayViewUniteReply=2，KStreamInfo/KVodInfo/KVideoVod/KQnGroup/QnGroup=0；报告 L44-52、L69 用“未观察到/候选/不能外推”，并写明 Java.choose 只统计采样时可达精确类实例 |
| 8 | 52pojie 引文、日期、人称 | `web/pojie.txt`：楼主 xww2652008969 第 7 楼 2026-3-11 00:31 回复“少不更事 发表于 2026-3-10 16:15 …完全不带用户信息（不登录）能取到流吗”，答“肯定带的啊 ，抓包一下就有了”；正文含 Qn=125/Fnval=4048/Download/Fourk=false/CODE265、PlayURLMoss.executePlayView→回填 Unite；报告 L9、L59 表述相符 |
| 9 | Linux.do 镜像正文转述 | `web/feedbbs.txt`：xcgx 2026-11-18 01:15 称 7.63.0 最后可用；4 楼 01:22 称 7.64 加额外校验；5 楼列身份层/播放流层两套 hook、称 9.19.0 命中旧 StreamInfo getNeedVip 且 playershared.StreamInfo getVipFree 后 UI 变但取流未变、提 KStreamInfo/KQnGroup/QnGroup；1/6 楼 kechuan 称 8.14 仍可 4K。报告 L60 与 external L10 未把任何一条当官方事实 |
| 10 | GitCode 自标 AIGC、登录墙、日期 | html：标题《BiliRoamingX项目新版播放器会员画质试看功能分析》，2025-06-28 13:04:15，3,881 阅读，“登录后查看全文”，页尾“本文由 AtomGit 博客平台 AIGC 生成并经审核发布”；报告 L61 与 external L8 定性为低权重检索方向 |
| 11 | proto 是社区镜像而非官方契约 | `proto.txt` 显示 `SocialSisterYi/bilibili-API-collect` 提交 `4645c1ef…`、路径 `grpc_api/bilibili/app/playerunite/v1/playerunite.proto`、仓库 2026-01-30 被 owner 归档；`playershared.proto` 含 VideoVod(fnval=5, download=6, fourk=8) 与 StreamInfo 字段；external L7 明写“并非 B 站官方契约…不能单独证明新服务端行为”，深测 L58 同义（编号冲突见 R-DT-05） |
| 12 | 截图全黑、UI 树无清晰度文本 | PIL：`ctrl.png`/`current.png` 均 720×1280、唯一色 1 种、max=0、像素值 >30 的数量 0、`getbbox()=None`、6358 B；`ui-quality-attempt.xml` 中“清晰度/画质/4K/HDR/高帧率/杜比/videoquality”均 0 次，“1080”唯一出现是 bounds 坐标；其余 ui*.xml 同样无清晰度文本 |
| 13 | 最终 APK 身份与主报告一致 | `dist/Bili-v9.25.0-x1.28.8-unlock-research.apk` 260,924,914 B，SHA-256 `47ebdefc4c7b1d0222c72b2d13d3ad6f7e6cd2a3c1e56b14f243cf3b6e81341a`，与清单 L1、README L5、主报告 L13-18、`work/v925/build/final-clean3-signed.apk` 相同；mtime 02:22:55，本轮未重建；`apksigner`：v1=false、v2/v3=true、v3.1/v4=false、1 signer，DN `CN=BiliRoamingX-LocalPatch,O=LocalTest,C=CN`，cert SHA-256 `c18e26…f5d`；`aapt2`：`tv.danmaku.bili` versionCode 9250300 versionName 9.25.0 minSdk 24 targetSdk 35 |
| 14 | 研究包只动两处载荷 | Python zipfile 对比原包：原 23261 条、研究包 23264 条；仅新增 `META-INF/LOCALTES.{RSA,SF}` 与 `MANIFEST.MF`；共同条目 23259 相同、2 个不同：`classes36.dex`（9,794,752→8,987,924 B，SHA-256 `2b46d8…bd52`，等于 `final-clean3-classes36.dex`）与 `lib/arm64-v8a/libbiliroamingx.so`（193,208 B，SHA-256 `feb289…d75b`）；与主报告 L13-18 一致 |
| 15 | 本轮未交付新 K patch | `git status` 仅 README.md、docs/v925-report.md 修改，新增 docs/v925-deep-test-report.md 与 evidence/v925/deep-test/；`patches/v925/` 无改动；`dist/` 无新文件；深测报告 L12/L74 明写“未交付未经验证的新 APK”“当前最终研究 APK 保持原哈希” |
| 16 | 唯一阻塞写明为普通非大会员/过期大会员账号，且不要密码 | 深测报告 L13、L72-74：说明匿名无受限媒体不能替代授权对照；要求本人在已运行 MuMu 内扫码/验证码登录，或私下短期 access_key 后撤销；“不要发送账号密码到仓库/报告”；匿名无受限媒体是继续条件而非完成（L7“状态保持未完成”） |

## 4. F-DT 状态裁定（对照双证据门）

| 编号 | 报告状态 | 复核裁定 | 依据与条件 |
|---|---|---|---|
| F-DT-001 | validated（本轮动态+既有源码/自测） | **维持 validated（附带 R-DT-02）** | 静态：`TrialBridge.java` + `apply_inline_patch.py` 入口插桩；动态：三组运行期摘录的 `BRIDGE_REQ_OK trial=true fnval=85972 fourk=true` 与 `BRIDGE_REPLY_OK … changed=0`。主张范围仅“Java 对象被写入并读回 + 回复入口被调用”，与该证据匹配；**不得**延伸为 wire/服务端。若 R-DT-02 的原始 logcat 无法补档，动态侧只剩二级摘录，应将本条降为 candidate 或把状态写为“validated（依赖未存档运行期摘录）”。 |
| F-DT-002 | validated（静态+动态存在） | **维持 validated** | 静态：classes22 jadx 模型（`@Serializable`、四条 getter、字段映射）+ 42 处 xref；动态：kprobe JSON `CLASS_RESOLVED=1`、`HOOK_OK=4`（四 getter 均挂接成功），kscan `RESOLVED` 六类成功。结论句“类真实存在并有消费者；只改旧 reply 不自动证明覆盖全部新模型”属静态+逻辑判断，被证据支撑。注：动态只证类可解析/已加载，未证消费者在播放中被执行，报告也没有这样声称。 |
| F-DT-003 | candidate（范围限定负观测） | **维持 candidate** | 负观测有 counts 支撑且报告明确限定“已测匿名 UGC/互动/Story 路径、采样时可枚举精确类”；未说“证明未使用”。探针在 11:51:53 那轮在线（约 11:51:26–11:52:06，由 mtime+40 s 推得），但该时段未写入证据（R-DT-02/R-DT-08）。 |
| F-DT-004 | open / candidate | **维持 open** | 无登录账号、无 needVip=true 受限流、无实际选中 HDR/4K 并播放超试看窗口的证据；截图全黑不能作画质证据。真实会员画质保持 NO-GO。 |

## 5. 仍无法验证（本轮审计不能给“已证实”）

1. 11:46–11:51 三组 logcat 行是否逐字来自原始进程输出——无原始 logcat 文件，只有手抄摘录（R-DT-02）。
2. “无新增崩溃/进程稳定”的完整范围——仅有摘录内无 `Fatal signal`/`VerifyError` 与 PID 存活旁证；无完整 tombstone/崩溃缓冲区导出、无长时稳定性。
3. `StoryTransparentActivity`、WM display 42 空点、Houdini 转译、frida-server-17、设备内 `sha256sum` 实跑输出——无原始命令输出存档。
4. 改写后的 Java 请求对象是否被原样序列化、服务端是否接受新字段、回复中的 `StreamInfo` 是否由服务端按会员语义裁剪——本轮无抓包、无服务端视角证据。
5. 登录态/会员态/清晰度弹窗路径是否使用 K 模型、K getter 是否被调用——未测；社区帖子与静态引用不足以确认。
6. Linux.do 原帖可达性与 Cloudflare 阻挡、GitCode 正文（登录墙）、52pojie 原帖当前是否仍在线——只有本地快照，无抓取状态记录。
7. ARM64 真机、官方签名覆盖安装、热更新场景——未测（报告自限 MuMu x86_64/Houdini/重签）。

## 6. 最终放行条件与最短修复清单

### 6.1 交付门（本轮文档 + 证据）

**Blocking（必须修，机械改动）**

1. **R-DT-01**：全部文档定稿后重算 `dist/SHA256SUMS.txt`，覆盖 README.md、docs/v925-report.md、docs/v925-deep-test-report.md 与 `evidence/v925/deep-test/` 的 4 个证据文件；复验全量通过后再提交。

**Major（放行前修，或按降级方案处理）**

2. **R-DT-02**：补档本轮原始 logcat 过滤输出并写入探针 attach/结束时刻；若缓冲已失，则把“完整摘录”改为“摘录”，并降级 F-DT-001 或注明依赖未存档摘录。

**Minor（同一次修订顺手做）**

3. R-DT-03：统一 E-DT 编号（runtime-observations 的 K 段改为 E-DT-003，补 E-DT-002 截图段）。
4. R-DT-04：归档 Linux.do 抓取 URL/状态或删去 Cloudflare 细节。
5. R-DT-05：注明镜像 `vip_free=14` vs 本地 `@ProtoNumber(17)`，禁止用镜像编号改新模型；注明仓库已归档。
6. R-DT-06：GitCode 摘要补版本限定 7.77.0–8.0.0。
7. R-DT-07：深测摘要与 README 加“仅 Java 对象字段、非 wire/服务端”半句；“无崩溃”限定为摘录窗口；L32 列完整 `BRIDGE_REPLY_OK` 行并注明 `cleared` 为 `hasQn` 回显。
8. R-DT-08：证据注记写明 kprobe 每类样本上限 10、0 命中由 counts 键缺失判定；L49 改为“KStreamInfo/KVideoVod 两构造器均无事件”。
9. R-DT-09：补存档 resumed Activity 与 ABI 行，或把 Activity 名改为“据执行者记录”。

### 6.2 真实会员画质的放行条件（在这些满足之前保持 NO-GO/candidate）

1. 机主本人在已运行的 MuMu 内扫码/验证码登录一个普通非大会员或已过期大会员的测试账号；不把密码、Cookie、完整 token 写入仓库/报告/聊天。
2. 同一 BV 在原版 APK 与研究包各冷启播放，区分免费流、试看流、完整会员流；记录账号等级/会员类型（不落盘令牌）。
3. 记录真实请求 `trial/fnval/fourk` 与回复中 DASH 负载、`StreamInfo needVip/vipFree`、K 模型是否实例化；同时保存原始 logcat 与可复核的抓包证据。
4. 实际选中 HDR/高帧率/4K 并播放超过旧试看窗口，验证是否自动降画质、试看提示条是否消失、媒体 Range 是否持续成功；取得选中画质与持续播放的直接证据。
5. 仅当证实 K getter 被调用，才做独立 K 路径补丁、合成自测与再次独立复核；在那之前 `KStreamInfo` 只作候选线索。

在上述条件满足前，任何基于“文档已追加/探针已跑”的升级表述都不成立；当前最终研究 APK 保持 `47ebdefc…341a` 不变。
