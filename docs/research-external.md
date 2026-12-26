# 外部公开来源调研：BiliRoamingX 闭源边界、无限试用画质与 native 库

- 调研范围：官方 GitHub、官方 Telegram 网关及频道镜像、公开 fork、归档 Release 文本、GitHub Issues、公开技术文档。检索与仓库引用核对截止 **2026-12-26（Asia/Shanghai）**。
- 本报告只写外部可核验事实。真实的 1.28.7 APK 内 native 实现须由样本二进制分析确认，本报告不替代它。
- 来源分层：**L1 一手实时**＝GitHub/git 当前响应、`t.me` 官方页面；**L2 一手内容的第三方归档/镜像**＝NewReleases 保留的已删除 GitHub Release 正文、Telemetr 保留的 `@bb_show` 帖子；**L3 社区二手**＝GitHub Issue 用户陈述、社区清单。L2/L3 均不等于我们直接读到了原帖或当前 Release 页。
- 命名核对：官方仓库是 `BiliRoamingX/BiliRoamingX`，产品名“哔哩漫游X”，包/发布标记常见 `@bb_show`。旧 Xposed 项目 `yujincheng08/BiliRoaming` 与个人 fork `KimmyXYC/BiliRoaming` 是另一条代码谱系，不能和 X 的闭源版本混称。

## 1. 结论速览

| 编号 | 结论 | 状态 |
|---|---|---|
| F-001 | 官方上游最后公开标签是 `v1.23.3`；`main` HEAD 为 `ae58109…`（2024-09-24），源码版本仍写 `1.23.3`。仓库许可证为 GPL-3.0。 | validated |
| F-002 | 官方 1.24.0 Release 正文明确写“出于多方面考虑，本版起不再开源”，并称“重构部分代码，更换过签方式”。这里的“闭源”是官方公告直接确认，不是从搜索不到源码推测。 | validated |
| F-003 | 2026 年 `@bb_show` 的 1.28.x 更新帖反复注明“使用条件是用户等级4级且是大会员”。该条件出现在频道镜像和 GitHub 议题；但 `t.me/bb_show` 现为私有频道入口，我们未直接读取私密原帖。 | validated（多源公告文本） |
| F-004 | “无限试用会员画质”确曾存在于公开 X 源码：可用标签 `v1.20.0` 至 `v1.23.3` 均包含；公开实验性设置原文明确“只解决试用次数问题，能否试用取决于官方接口，仅支持粉版”。 | validated |
| F-005 | 公开实现的原理是改请求/响应中的试用与 VIP 标志并覆盖 UI 标签：响应中把 `needVip=false, vipFree=true`，请求中置 `isNeedTrial=true`，并可将网络类型头改为 WIFI。没有生成媒体 URL、签名或绕过 CDN 取流的代码；媒体本身仍由官方接口返回。 | validated（静态源码）；服务端实际配额/白名单细节 candidate |
| F-006 | 公开 1.23.3 的 `libbiliroamingx.so` 已替代旧的预编译 `libbili*.so`；源码只有 37 行：用 Dobby 拦截 libc `exit()`，在 `fake_exit` 里解除 hook 并 `pthread_exit`。引入提交标题和补丁描述称其用于绕过签名校验；但源码只直接证明“拦截 exit”，未展示宿主的哪条校验路径调用 exit。 | validated |
| F-007 | 1.24.0 公告只确认“更换过签方式”，未说明新方法。公开搜索未发现对 1.24+/1.28.x 闭源 `libbiliroamingx.so` 的可靠独立逆向；DeepWiki 的页面索引的是仍标 `1.23.3` 的公开 fork，不能当作闭源库分析。新的 `.so` 是否继续只拦 exit、是否新增签名/完整性校验或反调试，均是 **candidate**。 | 公告 validated；具体作用 candidate |
| F-008 | 公开 1.23.3 已有远端 UID 黑名单检查，命中后把该账号所有设置读成默认值并弹不可取消“封禁说明”。这证明存在账号级远程停用机制，但它不是“等级4+大会员”资格判定；闭源版是否沿用/如何实现资格判定，外部资料不足。 | 公开机制 validated；闭源延续 candidate |

## 2. 官方开源边界、许可证与使用条件

### 2.1 官方最后公开源码

- 当前官方组织仓库列表只剩 `BiliRoamingX/BiliRoamingX` 一个公开仓库。`BiliRoamingX/BiliRoamingX-PreBuilds` 的当前 Git 访问报 `Repository not found`，GitHub 页面为 `Page not found`；因此下面的 1.24.x Release 文本依赖 NewReleases 的自动归档，不是现存的官方 Release 页面。
- 本地 `reference/open-upstream`：`HEAD=ae58109f3acdd53ec2d2b3fb439c2a2ef1886221`，提交时间 `2024-09-24T16:13:59+08:00`，标题 `feat: block live room qoe popup`；`origin=https://github.com/BiliRoamingX/BiliRoamingX.git`。
- 当前 `git ls-remote origin` 返回的 `refs/heads/main` 仍是 `ae58109…`；`refs/tags/*` 最高到 `v1.23.3`（`aa05fcd1980788bc2178f3d99aba3089fc0fc536`，2024-09-20 23:09:56 +0800，`build: bump to 1.23.3 [skip ci]`）。完整历史中共 2045 个 `HEAD` 可达提交，`v1.23.3..HEAD` 为 10 个提交；`gradle.properties:5` 为 `version=1.23.3`。
- `LICENSE` 是 GNU GPL v3 全文（553 行），SHA-256 `230184F60BAE2FEAF244F10A8BAC053C8FF33A183BCC365B4D8B876D2B7F4809`；README 第 70–72 行链接该许可证，GitHub 页面标注 GPL-3.0。结论只覆盖已公开发布的源码；对闭源新包作何许可证判断不在本调研范围。

### 2.2 1.24.0 起不再开源的直接证据

NewReleases 归档的 `BiliRoamingX/BiliRoamingX-PreBuilds` Release `android-v8.9.0-b15712930-p1.24.0`（标题“哔哩哔哩粉版 8.9.0(8090300) with 漫游X 1.24.0”）保留官方正文：

> 其它 重构部分代码，更换过签方式 重磅功能：支持 SponsorBlock  
> PS: (1) 出于多方面考虑，本版起不再开源 (2) SponsorBlock 不支持HD版，不支持旧版播放器 …

同一页的版本元数据含 Unix 时间戳 `1729331489`，换算为 `2024-10-19T09:51:29Z`。Play 版 `android_i-v3.19.2-b15154452-p1.24.0` 归档页有同样声明。此归档不是普通搜索结果摘要：页面保留了完整发布条目和版本字段，并与下面一手 GitHub Issue 时间线吻合。

- GitHub Issue [#538](https://github.com/BiliRoamingX/BiliRoamingX/issues/538)（2024-10-21，用户 `My-Responsitories`）报告文件名 `BiliPlay-v3.19.2-x1.24.0@bb_show.apk` 无法被 npatch 重打包，维护者 `zjns` 关闭并答复“不支持修改”。这直接证明 1.24.0 二进制当时已存在，而源码标签未跟上。
- 归档的 `p1.24.1` 粉版/Play/HD 页面仍在，版本字段 `1024001`、时间戳 `1730026275`＝`2024-10-27T10:51:15Z`。
- 1.24.0 之前并非没有 native：下面第 4 节的 Dobby 方案在公开 `v1.23.0` 已发布；1.24.0 公告说的是“更换”，不能解读成首次引入 native 或已经采用商业加固壳。

### 2.3 “等级4且是大会员”的公开来源

1. **频道镜像（L2）**：[Telemetr `BB Show` 帖子页](https://telemetr.io/en/channels/1546664044-bb_show/posts)显示频道为 Closed channel，但保留 2026 年更新帖。1.28.7“适配 9.22.0”帖尾（页面标注 06 Dec，2026-12-06 与样本版本相符）以及 1.28.1–1.28.8 各帖均含同一段：
   > PS: (1) 使用条件是用户等级4级且是大会员 (2) 禁止B站站内及国内公众平台传播和宣传 (3) 建议开启禁止热更新以防止模块功能失效 (4) … #哔哩哔哩 #哔哩漫游X Developed by BB Show.
   页面还列有 1.28.8（适配 9.25.0，25 Dec），说明现时频道已推进到 1.28.8；用户样本是 1.28.7 并不矛盾。
2. **官方 Telegram 实时页（L1）**：直接抓取 `https://t.me/s/bb_show` 只暴露频道早期迁移说明；[`t.me/bb_show/14` 的 embed](https://t.me/bb_show/14?embed=1&mode=tme) 原文为 `Base58 encoded private channel link: … Decode above text and join the channel to get latest BiliRoamingX.`，时间 `Dec 7, 2024 at 04:35`。这证明最新包在私密频道内分发，也解释了为何最新版公告只能从公开镜像读到；该链接的实际值不在本报告复述/访问。
3. **维护者所在 GitHub 仓库的 Issue（L1/L3 混合）**：
   - [#851](https://github.com/BiliRoamingX/BiliRoamingX/issues/851)（2026-07-11）请求改成“初始条件4且是大会员或者硬核会员”，并称硬核会员也可达到“限制使用人数”的目的。维护者 `zjns` 拒绝并关闭，没有否认4级+大会员这一既有条件。
   - [#570](https://github.com/BiliRoamingX/BiliRoamingX/issues/570)（2024-11-30）用户称登录后被封禁；其他用户回复“你应该去用1.25.0 而且你也满足使用条件”，维护者给出 `https://t.me/bb_show` 并关闭。此处是用户评论而非维护者逐字声明，证据权重较低。
   - [#567](https://github.com/BiliRoamingX/BiliRoamingX/issues/567)（2024-11-23）请求向非大会员开放部分功能，维护者关闭为 not planned；提问者随后说“我去充大会员吧”。
   - [#783](https://github.com/BiliRoamingX/BiliRoamingX/issues/783)（2026-01-24）用户自述“等级和大会员都满足条件，但是出现弹窗”；这只是用户报告，不能据此断定服务端原因，也不能把所有弹窗都归因为资格不够。
4. **独立社区清单（L3）**：[Easyllls/AppList README 第 315 行](https://github.com/Easyllls/AppList/blob/main/README.md#L315)写“哔哩哔哩@bbshow：基于 revanced 方案的改包，补丁是 哔哩漫游X（使用条件是用户等级4级且是大会员）”。仅作旁证。

**边界**：以上足以确认这是 2026 年官方更新公告反复声明的使用条件；不足以证明它在哪个版本首次引入、检查位于 Java/native/远端哪一层、是否每台设备每次都强制，或与黑名单是否同一机制。公开 1.23.3 的试用代码只检查 `!Accounts.isEffectiveVip()`，未见用户名等级检查；不要把旧公开代码的试用分支当作闭源版总资格门槛。

### 2.4 不能忽略的公开 fork

- `sti-233/BiliRoamingX` 是 GitHub 页面明确标注的官方仓库 fork，当前 `main=86a5d5c99b14ac77c8d20491f092e40550a8a641`（2026-02-22，`fix: custom splash`），有 2025–2026 维护提交，但 `gradle.properties` 仍是 `version=1.23.3`，native `biliroamingx.cc` SHA-256 与官方快照一致（`4642B63B…D2D202`）。它是公开旧源码的社区兼容维护，不是闭源 1.24+ 源码。
- `KimmyXYC/BiliRoamingX` 当前 `main=c29d79d86280c9543cb0cde6a87aa04fa50e2445`（2024-11-01，`chore: temporary blacklist server`），版本也仍为 `1.23.3`。相对官方 HEAD 只多 1 个提交、只改 `Accounts.kt` 一行（更换编码后的黑名单 API 常量）。属于公开个人 fork 的后续小改，不应称作官方 1.24 开源。
- 因此更准确说法是“**官方上游**最后公开发布/提交为1.23.3/ae58109；之后官方不再公开源码”，而非“GitHub 上不存在任何 2024 年后的相关源码”。

## 3. 旧版“无限试用会员画质”

### 3.1 旧 Xposed 提交与对应关系

- 任务点名的 [KimmyXYC/BiliRoaming commit `209e5ff8539b9d847c6cdbbe76a2fd3a1a406875`](https://github.com/KimmyXYC/BiliRoaming/commit/209e5ff8539b9d847c6cdbbe76a2fd3a1a406875.patch) 日期 `2023-08-06 14:04:57 +0800`，作者 `エルフです`（KimmyXYC），主题 `feat: Trial vip quality unlimited`，新增 `TrialVipQualityHook.kt` 105 行。
- 可达性核对：该精确哈希在 `KimmyXYC/BiliRoaming` 中不是任何抓到的远端分支/标签祖先（`git merge-base --is-ancestor` 返回 1，`branch -r --contains`/`tag --contains` 空）；同一作者、同一时间、同一主题的提交 `6e5a8cc94e64e1fa2a4a449e55edc1fbb38b2624` 在 `origin/master` 上。两者父提交不同，表现像 rebase/cherry-pick 的副本。引用 209e5ff 时应写“公开可访问提交”，不要直接写“已随某 release 发布”；主线对应提交和 X 的后续标签是更直接的发布证据。
- 该提交的中文设置摘要（`res/values/strings_x.xml` 新增行）原文：`通过将视频流信息设置为限免达到无限试用会员画质目的，目前只对大部分UP主投稿视频有效，启用后针对非会员用户投稿视频播放会强制使用旧版播放器`。繁体资源行也提到仅对大部分 UP 主投稿影片有效。

### 3.2 `TrialVipQualityHook.kt` 静态行为（209e5ff）

| 行 | 代码/动作 | 含义 |
|---|---|---|
| 14–17 | `isEffectiveVip` 反射调用 B 站账号信息 `isEffectiveVip()`，失败回退 false | 判断当前账号是否有效大会员；失败按非会员处理 |
| 19–27 | 取 `try_listening_tips`→“限免中”、`player_try_watching`→“试看中”、`player_try_watch_enable`→“可试看” | 文案映射，无授权逻辑 |
| 31–48 | 仅在 `hidden && trial_vip_quality` 时启用；`forceOldPlayer` 时把 `GeminiPlayerFFKt` 的无参布尔方法替为 false；`forceOldPlayer` 或启用试用且非有效 VIP 时把 `playerController.getPlayer` 的 `args[1]` 改成 false | 实验开关；切换/强制旧播放器路线 |
| 49–57 | hook `playURLMoss.playView(PlayViewReq)` 响应后；有效 VIP 或 `getDownload()>=1` 直接返回；否则 `makeVipFree(videoInfo)` | 旧播放接口、非会员、非下载才改 |
| 59–68 | hook `playerMoss.playViewUnite(PlayViewUniteReq)` 响应后；有效 VIP 或 `vod.getDownload()>=1` 返回；否则 `makeVipFree(vodInfo)` | 新 Unite 接口同样处理 |
| 70–89 | 若 !有效VIP 且实心 badge 是 `限免中`，隐藏实心 badge，按选中态显示“试看中”/“可试看” | 只换 UI 显示 |
| 92–104 | 遍历 `getStreamListList`，过滤 `hasDashVideo() || hasSegmentVideo()`；`getNeedVip()` 为真则 `setNeedVip(false)`、`setVipFree(true)` | 对 DASH 与分段流解除客户端播放门控标记；不改 URL |

### 3.3 BiliRoamingX 公开 v1.23.3 的对应实现

关键点均位于 `reference/open-upstream`，均可直接按行号复核：

| 位置 | 事实 |
|---|---|
| `patches/.../strings.xml:233–234` | 设置标题“无限试用会员画质”；摘要“只解决试用次数问题，能否试用取决于官方接口，仅支持粉版，如不生效，尝试将播放器版本切换为旧版。” |
| `patches/.../biliroaming_setting_customize_player.xml:133–140` | 开关 key=`trial_vip_quality`，放在标题“实验性”的 `category_unstable` 中。 |
| `integrations/.../settings/Settings.kt:35` | `TrialVipQuality = BooleanSetting(key = "trial_vip_quality")`。 |
| `integrations/.../patches/TrialQualityPatch.java:22–32` | `makeVipFree(PlayViewReply)`：`clearAb()`，仅遍历 `hasDashVideo` 流；`needVip` 为真则 `setNeedVip(false); setVipFree(true)`。 |
| `.../TrialQualityPatch.java:34–44` | `makeVipFree(PlayViewUniteReply)`：`clearQnTrialInfo()`，仅遍历 `hasDashVideo` 流，同样翻转 `needVip/vipFree`。 |
| `.../TrialQualityPatch.java:46–61` | `onBindOnline`：非有效 VIP 且文案为 `try_listening_tips` 时，隐藏实心“限免中”徽章，改显示 `player_try_watching`/`player_try_watch_enable`，调整 padding。 |
| `.../patches/protobuf/BangumiPlayUrlHook.kt:107–120` | `hookPlayViewUniteBefore`：设置开启且非有效 VIP 时 `req.vod.isNeedTrial = true`；若字段不存在则经 `IS_NEED_TRIAL_FIELD_NUMBER` 写入 unknown fields，失败只记日志。 |
| `.../patches/protobuf/MossPatch.kt:169–174,181–189` | 命中 `PLAY_VIEW_UNITE_API` 且启用试用、非有效 VIP、客户端为 Pink/Play 时，解析 `x-bili-network-bin` 的 `Network` protobuf，把 `type` 改成 `NetworkType.WIFI` 并重新 base64。 |
| `.../patches/okhttp/hooks/GrpcPlayViewUnite.kt:24–44` | OkHttp+gRPC 路径也把 `x-bili-network-bin` 解码后 `type = NetworkType.WIFI`（同样条件）；显示层另有 `authorization = identify_v1 …` 处理。 |
| `.../patches/protobuf/BangumiPlayUrlHook.kt:512–514` | Unite 番剧响应结束后，仅 `!isDownloadUnite && !Accounts.isEffectiveVip && Settings.TrialVipQuality()` 调用 `makeVipFree`。 |
| `.../patches/protobuf/hooks/PlayURLPlayViewUGC.kt:58–60` | UGC 旧 PlayView 响应仅 `req.download < 1 && !Accounts.isEffectiveVip && Settings.TrialVipQuality()` 调用 `makeVipFree`。 |
| `.../account/model/VipUserInfo.kt:44–46`；`Accounts.kt:59` | 有效 VIP＝`(vipType==1 || vipType==2) && vipStatus==1`；`Accounts.isEffectiveVip` 从账号缓存取，缺省 false。 |
| `patches/.../TrialQualityPatch.kt:21–46` | ReVanced 构建时指纹匹配 `QualityViewHolder` 的 5 参绑定方法（`Z`+两个 `TextView`），保留原方法并追加 `TrialQualityPatch.onBindOnline(p2,p4,p5)` 调用。 |

**与旧 209e5ff 的差异**：BiliRoamingX 公开版不再对 segment 流置限免，只处理 DASH；Unite 额外清 `qnTrialInfo`，旧 PlayView 清 `Ab`；加入显式 `req.vod.isNeedTrial=true` 和 WIFI 网络声明；不再由试用开关本身强制旧播放器，而是提示用户可尝试切换旧版。不要把这些新版细节反推给 2023 年旧 Xposed 提交。

### 3.4 服务端参与、生效上限与“无限”的真实边界

1. **改的是播放票据的客户端语义，不是媒体密文/权限本身。** 源码只修改 `PlayViewReply.videoInfo` / `PlayViewUniteReply.vodInfo` 的 `StreamInfo` 标志，并在请求中声明愿意试用；未见构造 playurl 媒体地址、重写 `baseUrl/backupUrl`、伪造大会员 token、解密付费流或取消 CDN 鉴权。故官方接口必须先给出可试用流和地址，客户端再把本地标注改为“限免/免费”以避开本地计数或门控。此为对完整公开路径的静态结论；**服务端为何仍给流、给多久、哪些清晰度/内容给，属于 candidate，未做动态验证**。
2. **官方文案自己给出限制**：`只解决试用次数问题，能否试用取决于官方接口，仅支持粉版，如不生效，尝试将播放器版本切换为旧版。` 这来自公开资源，不是第三方猜测。代码中 Pink/Play 分支与“仅支持粉版”文案并存，但用户可见兼容承诺应以文案为准；HD 未列入。
3. **仅非有效大会员且非下载路径**：真实有效 VIP 不使用额外试用补丁；`download>=1` 被跳过；UGC 和 PGC/番剧命中不同 hook，不能保证所有业务/所有播放器都走 `makeVipFree`。
4. **未命名的宿主类**：在 `reference/open-upstream` 中对 `TheseusPlayerVipQualityTrialService` 的精确检索无命中（0 条），也未见它被直接调用。X 的公开实现通过 `PlayURLMoss/PlayerMoss/PlayViewReq/PlayViewUniteReq/PlayViewReply/PlayViewUniteReply` 等生成协议类介入；该宿主服务类若存在于原 B 站 APK，其角色应由单 dex/so 分析确认，不能由本仓库臆测。旧 fork 主线上另有 2025-01-09 提交 `1f2f8bfe` 改 `TryWatchVipQualityHook`，那是用户设置“禁止试看/提醒”的适配，不是无限试用功能。
5. **适用版本**：官方 X 公开标签 `v1.20.0`–`v1.23.3` 均包含试用代码；可用 `git tag --contains c8b0bf18` 验证 `v1.20.3` 起已含 Unite 修复，`v1.20.0` 起含早期试用实现。1.24.0 起无公开源码、1.28.1 起的近期公告也未提及此功能；它在闭源 1.24+/1.28.7 是保留、改名、失效还是移除，公开资料不能判定。

## 4. 1.24+ / 1.28.x 与 `libbiliroamingx.so`

### 4.1 公开 1.23.x 可确认的 native 事实

- `integrations/app/src/main/jni/biliroamingx.cc` 全文 37 行，SHA-256 `4642B63BBE51FFBB246E15B90B073472684F3287D3F89FD81B8A94B129D2D202`。关键行：
  - `29–31`：`DobbyHook((void *) exit, reinterpret_cast<dobby_dummy_func_t>(fake_exit), nullptr)`；成功只打 debug 日志。
  - `18–22`：`fake_exit` 记录日志，`DobbyDestroy((void *) exit)`，然后 `pthread_exit(nullptr)`，只结束当前线程而非整进程。
- `CMakeLists.txt:14–22`：静态纳入 `LSPosed/Dobby` 子模块、`add_library(biliroamingx SHARED biliroamingx.cc)`、链接 `dobby` 与 `log`。`build.gradle.kts:25–72,104–112` 为本模块编出 arm、release 使用 `-Oz`、LTO、隐藏符号、裁掉异常/unwind 表，并排除已由宿主提供的 `libc++_shared.so`；这是体积/性能编译选项，不等于商业加壳。
- `integrations/.../patches/main/ApplicationDelegate.java:75–83` 静态块先 `System.loadLibrary("biliroamingx")`（失败只记日志），随后 `fakeSignatures(Pair.create(Utils.currentPackageName(), officialSignature))`。`:137–164` 的 `fakeSignatures` 是 Java 层包装 `PackageInfo.CREATOR`，将本包 `signatures[0]`/`signingInfo` 签名替换为内置官方签名。
- `patches/.../BiliLibraryPatch.kt:11–33` 描述直接写“so库修补（目前绕过了签名校验）”，把打包好的 `libbiliroamingx.so` copy 到宿主 `lib/<abi>/`。
- 历史提交 `7b454c022fa8b95bbc4f07848148ff24941137fb`（2024-07-16，标题 `feat: bypass signature verification through dobby`）新增本 native 库；diff 删除三份旧的 `libbili-*.so` 预编译替换物（旧 `libbili.so` 大小约 835–875 KB），改为四个 ABI 都注入自编 `libbiliroamingx.so`。`git tag --contains 7b454c02` 首个可用标签为 `v1.23.0`。
- **证据边界**：把该提交称为“过签方案”有 commit 标题/补丁描述支持；当前源文件只能直接看到对 `exit` 的 hook。最大概率用途是宿主 native 完整性校验失败会调 `exit()`，拦截后不让进程退出；但公开源码未包含该调用点的 B 站代码，不能把具体触发链写成已证实。

### 4.2 闭源 1.24+ 已知与未知

- 已知（官方归档公告）：1.24.0 “重构部分代码，更换过签方式”“本版起不再开源”。说明签名/重打包防护路线有变，但未给实现细节。“更换过签方式”也可能是改 Java 层方案或换/扩展 native hook，不能只凭这句话判定 1.24+ 的 `.so` 同样挂 `exit`，更不能判定其功能清单。
- 未知（无一手公开材料）：1.28.7 内 `libbiliroamingx.so` 是否仍仅拦 `exit`、是否改为直接处理签名校验/完整性校验、是否加入反调试/反 Frida/反注入、是否包含网络黑名单或资格判定、是否加壳/混淆/控制流平坦化。**必须由 1.28.7 与 1.23.3 的 ELF 导出/导入、`JNI_OnLoad`、字符串/xref、`.init_array/.text` diff 来回答**。本报告把它全部列为 candidate。
- 公开可见的防扩散/账号控制（不是二进制加固）：1.24.0 后包走 Telegram 私密频道；近期公告要求不在 B 站及国内公众平台传播；1.23.3 及 Kimmy fork 有远端 UID 黑名单（见 4.4）。这些说明分发和账号侧治理，不等于 `.so` 内有加固。
- 近期 1.28.x 公告是功能/兼容性日志（1.28.7 适配 B 站 9.22.0、停支持独立 HD；1.28.8 适配 9.25.0、多路播放加速等），均未公开 native 架构或加固细节。公告只建议开启“禁止热更新”以防模块功能失效，未说明它与 `.so` 自我保护有关，不能拿它当 native 加固证据。

### 4.3 是否有公开的闭源库分析

- 公开检索（Exa 多组中英文查询：`libbiliroamingx.so`＋逆向/加固/分析、`BiliRoamingX 1.24`＋闭源/native、GitHub Issues `libbiliroamingx`/`1.28`）**未发现**可核验的人工逆向作品对真实 1.24+/1.28.x 的 `libbiliroamingx.so` 做反汇编/过签分析。GitHub 官方仓库 Issues 搜索 `libbiliroamingx`、`1.28` 均为 0 条。
- 搜到的 [DeepWiki: min09577/BiliRoamingX Native Library](https://deepwiki.com/min09577/BiliRoamingX/3.4-native-library-(biliroamingx-and-dobby))（Last indexed 2026-06-18，`e098e6`）和 [sti-233/BiliRoamingX](https://deepwiki.com/sti-233/BiliRoamingX/2.2-integrations-module:-runtime-code)（Last indexed 2026-03-26，`86a5d5`）描述的都是 `biliroamingx.cc:18-37` 的 exit hook。后者索引哈希等于公开 fork `sti-233` 的 `main`，该 fork 版本仍 `1.23.3`；`min09577` 仓库当前已不可 clone，但页面引文与公开 1.23.3 源完全一致。它们是自动生成文档，不是对闭源版本的分析。
- 结论措辞应为“**截至查询时未发现公开可靠逆向**”，不是证明从未有人做过。

### 4.4 公开源码已有的远端黑名单/停用能力（与4级大会员门槛分开）

公开 `v1.23.3` 已含，不是闭源后新增：
- `Accounts.kt:174–231` `checkUserStatus()`：UID>0 时按 `user_status_last_check_time_$mid` 做 1 小时间隔；访问编码后的远端 API `$api/$mid`，解析 `BlacklistInfo`。当 `info.isBlacklist && info.banUntil.time > current` 时写 `user_blocked_$mid=true`、`Accounts.userBlocked=true`，弹不可取消/不可点外关闭的“封禁说明”，正按钮跳 `https://t.me/BiliRoamingServerBlacklistLog`；解除时清标志并提示重启。
- `BlacklistInfo.kt:10–21`：字段 `uid/is_blacklist/is_whitelist/status/ban_until`，注释状态 `0正常，1白名单，2黑名单`。
- `Setting.kt:46–48`：`if (Accounts.userBlocked || …) defValue else value`，即账号被标记后所有设置读取回默认值。`strings.xml:440–444` 明确“你因违反哔哩漫游X使用规则已被拉入黑名单，模块所有功能将不可用，解封时间：%1$s”“使用资格已恢复，重启生效”。
- KimmyXYC 个人 fork 的 `c29d79d` 只把 `Accounts.kt:184` 的编码 API 常量换掉（标题 temporary blacklist server），验证码、请求/缓存/禁用逻辑不变。这进一步支持该机制是真实运行路径。
- Issue 旁证：[#570](https://github.com/BiliRoamingX/BiliRoamingX/issues/570) 用户报告登录即封；[#660](https://github.com/BiliRoamingX/BiliRoamingX/issues/660) 用户自述5级年度大会员仍“黑名单检查失败”；[#788](https://github.com/BiliRoamingX/BiliRoamingX/issues/788) 用户自述有大会员仍弹使用说明；[#884](https://github.com/BiliRoamingX/BiliRoamingX/issues/884) 2026-10 讨论老版本黑名单检查失败，评论称老黑名单服务器已关、新版正常，维护者关闭为 not planned。这些是用户报告/评论而非官方公告，不能据此断言服务器当前状态，但提示“大会员身份”与“模块使用资格/黑名单状态”可能受不同环节影响。
- 但公开源码未见按 B 站等级/大会员有效性决定“整个模块是否允许运行”的后端检查；`!Accounts.isEffectiveVip` 在公开代码里是 trial 功能自身分支。故不能把公开黑名单直接当作等级4+大会员门槛的实现。

## 5. 仍需二进制/动态验证的项目（交给主线）

1. **1.28.7 的 native 真作用**：列出 `libbiliroamingx.so` 导出的 JNI 符号/`.init_array`、是否保留 `exit` hook、新增哪些 libc/libart/libc++ 导入或字符串；与用公开源码和 NDK 自编译的 1.23.3 基线比较规模、函数与段结构。判断是否只是换过签触发点，还是有额外反调试/完整性校验。
2. **闭源保护程度**：DEX 是否仅 R8/混淆，native 是否 stripped、是否有控制流平坦化/OllVM、加固壳段、反 Frida/反调试；README/公告只说“不再开源”“更换过签”，不能替代这些检查。
3. **试用功能是否仍在1.28.7**：在 DEX 查设置 key `trial_vip_quality`、文案“无限试用会员画质/只解决试用次数问题”、类/方法 `TrialQualityPatch`/`TrialVipQualityHook`，以及 `PlayViewUniteReq.vod.isNeedTrial`、`setVipFree/clearQnTrialInfo` 的调用；如果存在，核对它是否改为仅粉版、是否与等级/VIP资格联动，或已移除。
4. **资格门槛实现**：搜索“等级4”“大会员”“使用条件”“使用说明”“禁止热更新”“黑名单检查失败”等资源，追弹窗/退出的调用链；判断是本地读取账号等级/VIP、远端接口还是两者；区分正常资格拒绝、账号黑名单、网络故障。
5. **服务端行为**：被官方 API 发回的 trial 流有哪些 qn/清晰度、是否仅部分视频、超时/次数/域名/CDN授权如何；`isNeedTrial=true` 与伪 WIFI 头分别是否必要，仅在授权测试环境做最小动态试验并记录响应字段，不可从静态代码推断无限额度。
6. **版本差异**：1.24.0 公告说更换过签；若取得中间版本（1.24.0/1.24.1/1.25.0/1.28.x）可做 native/DEX 差异，确认是从1.24.0即切换还是后续小版本演进。1.25.0 存在目前只有 Issue #570 用户评论佐证。

## 6. 证据链（E）与结论（F）

### E-001 官方仓库当前 HEAD、版本、许可证
- title: 公开上游最后提交与 GPLv3
- location: `reference/open-upstream`（remote `BiliRoamingX/BiliRoamingX`）
- repro_command: |
  ```powershell
  git -C reference/open-upstream log -1 --format='%H%n%an <%ae>%n%aI%n%s'
  git -C reference/open-upstream ls-remote --heads origin
  Get-Content reference/open-upstream/gradle.properties
  Select-String -Path reference/open-upstream/LICENSE -Pattern 'GNU GENERAL PUBLIC LICENSE|Version 3' | Select-Object -First 2
  Get-FileHash reference/open-upstream/LICENSE -Algorithm SHA256
  ```
- raw_excerpt: `ae58109f3acdd53ec2d2b3fb439c2a2ef1886221`；`2024-09-24T16:13:59+08:00`；`feat: block live room qoe popup`；`version=1.23.3`；LICENSE `GNU GENERAL PUBLIC LICENSE / Version 3, 29 June 2007`。

### E-002 远端当前引用、标签与公开发布归档差异
- title: 官方标签只到 v1.23.3；预构建仓库当前不存在；历史来自归档
- location: GitHub `BiliRoamingX/BiliRoamingX`、`BiliRoamingX-PreBuilds`；NewReleases 缓存
- repro_command: |
  ```powershell
  git -C reference/open-upstream ls-remote --tags origin
  git -C reference/open-upstream ls-remote https://github.com/BiliRoamingX/BiliRoamingX-PreBuilds.git
  ```
  `web_fetch https://github.com/orgs/BiliRoamingX/repositories`；`web_fetch https://github.com/BiliRoamingX/BiliRoamingX-PreBuilds`
- raw_excerpt: 远端标签最高 `aa05fcd1980788bc2178f3d99aba3089fc0fc536 refs/tags/v1.23.3`；org 页面 `Repositories list 1 repository`；PreBuilds 页面 `Page not found · GitHub`。

### E-003 1.24.0 官方 Release 正文（归档）
- title: 本版起不再开源；重构代码并更换过签方式
- location: `https://newreleases.io/project/github/BiliRoamingX/BiliRoamingX-PreBuilds/release/android-v8.9.0-b15712930-p1.24.0`；同内容 Play 条目 `android_i-v3.19.2-b15154452-p1.24.0`
- repro_command: `web_fetch https://newreleases.io/project/github/BiliRoamingX/BiliRoamingX-PreBuilds/release/android-v8.9.0-b15712930-p1.24.0`
- raw_excerpt: `哔哩哔哩粉版 8.9.0(8090300) with 漫游X 1.24.0`；`其它 重构部分代码，更换过签方式`；`PS: (1) 出于多方面考虑，本版起不再开源`；时间戳 `1729331489` → `2024-10-19T09:51:29Z`。

### E-004 GitHub Issue 证明 1.24.0 二进制先于源码标签出现
- title: 1.24.0 无法 npatch；维护者拒绝重打包
- location: `https://github.com/BiliRoamingX/BiliRoamingX/issues/538`
- repro_command: `web_fetch https://github.com/BiliRoamingX/BiliRoamingX/issues/538`
- raw_excerpt: 标题 `[BUG] 1.24.0版无法被npatch打包 #538`；用户 `My-Responsitories` 2024-10-21；版本号栏 `BiliPlay-v3.19.2-x1.24.0@bb_show.apk`；回复 `不支持修改` 并 closed as not planned。

### E-005 官方 Telegram 网关/私密频道入口
- title: 最新版在私密频道；公共页只有早期迁移帖
- location: `https://t.me/s/bb_show`、`https://t.me/bb_show/14?embed=1&mode=tme`
- repro_command: `web_fetch https://t.me/s/bb_show`；`web_fetch https://t.me/bb_show/14?embed=1&mode=tme`
- raw_excerpt: `Base58 encoded private channel link: [redacted] Decode above text and join the channel to get latest BiliRoamingX.`；`t.me/bb_show /14`、`Dec 7, 2024 at 04:35`。

### E-006 2026 官方频道更新帖重复声明使用条件（Telemetr镜像）
- title: 等级4且大会员；1.28.x 连续版本同文
- location: `https://telemetr.io/en/channels/1546664044-bb_show/posts`（频道 ID `1546664044`）
- repro_command: `web_fetch https://telemetr.io/en/channels/1546664044-bb_show/posts`
- raw_excerpt: `哔哩漫游X 1.28.7 · 适配 9.22.0`；`PS: (1) 使用条件是用户等级4级且是大会员 (2) 禁止B站站内及国内公众平台传播和宣传 (3) 建议开启禁止热更新以防止模块功能失效 … Developed by BB Show.`；页面还列 `1.28.8 · 适配 9.25.0`。同页 1.28.1–1.28.6 帖尾重复同一 PS。

### E-007 GitHub 议题与独立清单旁证资格政策
- title: 资格条件、非会员被拒、用户自述满足资格仍弹窗
- location: Issue #851、#570、#567、#783、#788；`https://github.com/Easyllls/AppList/blob/main/README.md#L315`
- repro_command: `web_fetch https://github.com/BiliRoamingX/BiliRoamingX/issues/851`（#570/#567/#783/#788 同法）；`web_fetch https://raw.githubusercontent.com/Easyllls/AppList/main/README.md`
- raw_excerpt: #851 `建议将使用条件修改为初始条件4且是大会员或者硬核会员`；#570 评论 `你应该去用1.25.0 而且你也满足使用条件`，维护者给 `https://t.me/bb_show`；#567 用户结尾 `我去充大会员吧`；#783 `等级和大会员都满足条件，但是出现弹窗`；AppList `使用条件是用户等级4级且是大会员`。

- title: 维护者态度/关闭记录
- location: 同 #851/#567/#570
- repro_command: 同上
- raw_excerpt: #851 `Closed as not planned`；#567 `Closed as not planned`；#570 `zjns … https://t.me/bb_show` 并 closed as completed。

### E-008 试用设置在 X 公开源码的官方文案
- title: “只解决试用次数问题”与实验性标签
- location: `reference/open-upstream/patches/src/main/resources/bilibili/host/values/strings.xml:233-234`；`.../xml/biliroaming_setting_customize_player.xml:133-140`
- repro_command: `Get-Content reference/open-upstream/patches/src/main/resources/bilibili/host/values/strings.xml | Select-Object -Skip 232 -First 2`；`Get-Content reference/open-upstream/patches/src/main/resources/bilibili/xml/biliroaming_setting_customize_player.xml | Select-Object -Skip 132 -First 8`
- raw_excerpt: `<string name="biliroaming_trial_vip_quality_title">无限试用会员画质</string>`；`只解决试用次数问题，能否试用取决于官方接口，仅支持粉版，如不生效，尝试将播放器版本切换为旧版。`；`<string name="biliroaming_unstable_feature_title">实验性</string>`；`android:key="trial_vip_quality"`。

### E-009 公开 v1.23.3 响应改写与 UI 逻辑
- title: 仅改 StreamInfo 标志与徽章文案
- location: `reference/open-upstream/integrations/app/src/main/java/app/revanced/bilibili/patches/TrialQualityPatch.java:22-61`
- repro_command: `Get-Content reference/open-upstream/integrations/app/src/main/java/app/revanced/bilibili/patches/TrialQualityPatch.java | Select-Object -Skip 21 -First 40`
- raw_excerpt: `playViewReply.clearAb()`；`playViewUniteReply.clearQnTrialInfo()`；`.filter(Stream::hasDashVideo)`；`if (streamInfo.getNeedVip()) { streamInfo.setNeedVip(false); streamInfo.setVipFree(true); }`；`if (Settings.TrialVipQuality.get() && !Accounts.isEffectiveVip() && Utils.getString("try_listening_tips")…`。

### E-010 公开 v1.23.3 请求标志、WIFI 头、调用条件、VIP 判定
- title: 请求声明 isNeedTrial + x-bili-network-bin→WIFI；仅非 VIP、非下载响应改写
- location: `.../patches/protobuf/BangumiPlayUrlHook.kt:107-120,512-514`；`.../MossPatch.kt:169-174,181-189`；`.../okhttp/hooks/GrpcPlayViewUnite.kt:31-41`；`.../protobuf/hooks/PlayURLPlayViewUGC.kt:58-60`；`.../account/model/VipUserInfo.kt:44-46`；`.../account/Accounts.kt:59`
- repro_command: `grep -rn -E 'isNeedTrial|setNeedVip|setVipFree|makeVipFree|NetworkType.WIFI|isEffectiveVip' reference/open-upstream/integrations/app/src/main/java`
- raw_excerpt: `req.vod.isNeedTrial = true`；`headers["x-bili-network-bin"] = newNetworkBin`；`type = NetworkType.WIFI`；`if (req.download < 1 && !Accounts.isEffectiveVip && Settings.TrialVipQuality()) TrialQualityPatch.makeVipFree(reply)`；`get() = (vipType == VIP_TYPE_VIP_TRUE || vipType == VIP_TYPE_VIP_TRUE_YEAR) && vipStatus == VIP_STATUS_WITHIN_DATE`。

### E-011 旧 209e5ff 提交与主线副本、旧功能适用范围
- title: 209e5ff 非分支祖先；6e5a8cc9 在 origin/master；旧摘要与 hook
- location: `https://github.com/KimmyXYC/BiliRoaming/commit/209e5ff8539b9d847c6cdbbe76a2fd3a1a406875.patch`；旧 fork `origin/master`
- repro_command: |
  ```powershell
  git clone --filter=blob:none --no-checkout https://github.com/KimmyXYC/BiliRoaming.git $env:TEMP\br-old
  git -C $env:TEMP\br-old merge-base --is-ancestor 209e5ff8539b9d847c6cdbbe76a2fd3a1a406875 origin/master; $LASTEXITCODE
  git -C $env:TEMP\br-old show -s --format='%H %aI %s' 6e5a8cc9
  git -C $env:TEMP\br-old show '209e5ff8539b9d847c6cdbbe76a2fd3a1a406875:app/src/main/java/me/iacn/biliroaming/hook/TrialVipQualityHook.kt'
  ```
- raw_excerpt: 父提交分别为 `ea99ac8b…`（209e）与 `e744ff04…`（6e5a）；两者作者/日期/主题同 `エルフです … 2023-08-06T14:04:57+08:00 feat: Trial vip quality unlimited`；祖先检查 exit=1，`branch -r --contains 6e5a8cc9` 有 `origin/master`。Hook 关键行：`:49-56` playView、`:59-67` playViewUnite、`:92-104` `hasDashVideo() || hasSegmentVideo()` → `setNeedVip(false); setVipFree(true)`；`:77-81` 文案替换。旧资源摘要“目前只对大部分UP主投稿视频有效…强制使用旧版播放器”。

### E-012 官方 X 历史中试用引入、修复与标签范围
- title: 试用代码在 v1.20.0–v1.23.3 可用标签中
- location: `https://github.com/BiliRoamingX/BiliRoamingX` 全历史
- repro_command: |
  ```powershell
  git clone --filter=blob:none --no-checkout https://github.com/BiliRoamingX/BiliRoamingX.git $env:TEMP\brx
  git -C $env:TEMP\brx rev-list --count HEAD
  git -C $env:TEMP\brx log --all --regexp-ignore-case --grep='trial' --format='%h %aI %s'
  git -C $env:TEMP\brx tag --contains c8b0bf18 | Select-Object -First 5
  git -C $env:TEMP\brx describe --contains c8b0bf18 --tags
  ```
- raw_excerpt: `2045`；`e26fd71e 2023-08-20 fix: trial vip quality unlimited`；`5762104d 2024-01-05 fix: no need force old player when trial vip quality unlimited`；`cdab0ef0 2024-01-11 update trial vip quality logic`；`8cd96381 2024-03-18 trial vip quality unlimited for hd and play client`；`4f5607e3 2024-04-18 merge patches into project`；`c8b0bf18 2024-05-01 fix: trial quality unlimited not working on unite player`；`describe --contains c8b0bf18` → `v1.20.3~22`；`tag --contains e26fd71e` 首项 `v1.20.0`。

### E-013 公开 native 源码、Java 签名伪装、替换旧预编译库历史
- title: Dobby 只见 exit hook；Java fakeSignatures；7b454c02 引入并进入 v1.23.0
- location: `reference/open-upstream/integrations/app/src/main/jni/biliroamingx.cc:18-35`；`CMakeLists.txt:14-22`；`ApplicationDelegate.java:75-82,137-164`；`patches/.../BiliLibraryPatch.kt:11-33`；commit `7b454c022fa8b95bbc4f07848148ff24941137fb`
- repro_command: |
  ```powershell
  Get-Content reference/open-upstream/integrations/app/src/main/jni/biliroamingx.cc
  git -C $env:TEMP\brx show --format=fuller --stat 7b454c02
  git -C $env:TEMP\brx show --unified=3 7b454c02 -- integrations/app/src/main/java/app/revanced/bilibili/patches/main/ApplicationDelegate.java
  git -C $env:TEMP\brx show --unified=3 7b454c02 -- patches/src/main/kotlin/app/revanced/patches/bilibili/misc/other/patch/BiliLibraryPatch.kt
  git -C $env:TEMP\brx tag --contains 7b454c02
  ```
- raw_excerpt: `DobbyHook((void *) exit, reinterpret_cast<dobby_dummy_func_t>(fake_exit), nullptr)`；`DobbyDestroy((void *) exit); pthread_exit(nullptr);`；commit 标题 `feat: bypass signature verification through dobby`；补丁描述 `so库修补（目前绕过了签名校验）`；删除 `libbili-pink.so / libbili-play.so / libbili-hd.so`，目标 `biliroamingx`；标签列表首项 `v1.23.0`；Java `Parcelable.Creator<PackageInfo> originalCreator = PackageInfo.CREATOR;`、替换 `signatures[0]`。

### E-014 公开 fork 仍为1.23.3；没有闭源库分析线索
- title: sti fork 2026 提交仍沿用公开旧源码；DeepWiki 索引对应 fork；个人 fork仅一行黑名单服务器改动
- location: `https://github.com/sti-233/BiliRoamingX`、`https://github.com/KimmyXYC/BiliRoamingX`、DeepWiki min09577/sti-233
- repro_command: |
  ```powershell
  git ls-remote --heads https://github.com/sti-233/BiliRoamingX.git
  git ls-remote --heads https://github.com/KimmyXYC/BiliRoamingX.git
  ```
  `web_fetch https://github.com/KimmyXYC/BiliRoamingX/commit/c29d79d86280c9543cb0cde6a87aa04fa50e2445.patch`；`web_fetch https://deepwiki.com/sti-233/BiliRoamingX/2.2-integrations-module:-runtime-code`；`web_fetch https://deepwiki.com/min09577/BiliRoamingX/3.4-native-library-(biliroamingx-and-dobby)`
- raw_excerpt: `sti main=86a5d5c…` 日期 `2026-02-22T13:24:12+08:00 fix: custom splash`、`gradle.properties version=1.23.3`、native SHA-256 `4642B63B…D2D202`；DeepWiki `Last indexed: 26 March 2026 (86a5d5)`、`Last indexed: 18 June 2026 (e098e6)`；Kimmy `main=c29d79d…`、`2024-11-01 16:25:00 +0800 chore: temporary blacklist server`，diff `1 file changed, 1 insertion(+), 1 deletion(-)` 且在 `Accounts.kt:184`。

### E-015 公开远端黑名单机制与账号级停用
- title: 1小时缓存的 UID 黑名单查询；命中后所有设置回默认；fork仅换端点
- location: `reference/open-upstream/integrations/app/src/main/java/app/revanced/bilibili/account/Accounts.kt:174-231`；`account/model/BlacklistInfo.kt:10-21`；`settings/Setting.kt:46-48`；`patches/.../strings.xml:440-444`
- repro_command: `Get-Content reference/open-upstream/integrations/app/src/main/java/app/revanced/bilibili/account/Accounts.kt | Select-Object -Skip 173 -First 58`；`Get-Content reference/open-upstream/integrations/app/src/main/java/app/revanced/bilibili/settings/Setting.kt | Select-Object -Skip 45 -First 3`
- raw_excerpt: `val checkInterval = TimeUnit.HOURS.toMillis(1)`；`val info = HttpClient.get("$api/$mid")?.data<BlacklistInfo>()`；`if (info.isBlacklist && info.banUntil.time > current)`、`userBlocked = true`、`setCancelable(false)`；`Setting.kt`: `return if (Accounts.userBlocked || …) defValue else value`；资源：`模块所有功能将不可用，解封时间：%1$s`。API 编码常量及解码明文已脱敏，不在报告展示。

### F-001
- status: validated；evidence_ids: [E-001, E-002]；confidence: high
- 公开官方上游最后状态及许可证见 2.1。
- repro_steps: 运行 E-001/E-002 命令，对比当前远端 HEAD/标签与本地。

### F-002
- status: validated；evidence_ids: [E-002, E-003, E-004, E-005]；confidence: high
- 1.24.0 起官方公告停止开源并更换过签方式；公开 1.24.0 二进制确实存在。注意发布正文来自自动归档，当前 GitHub 原页不存在。
- repro_steps: 打开 E-003 归档页；核对 E-004 Issue 时间/文件名；E-005 私密频道入口。

### F-003
- status: validated（资格政策有多源文本）；evidence_ids: [E-005, E-006, E-007]；confidence: high
- “等级4且是大会员”是2026官方更新公告反复给出的模块使用条件。具体执行机制不在此结论内。

### F-004
- status: validated；evidence_ids: [E-008, E-009, E-010, E-011, E-012]；confidence: high
- 试用功能在公开 X 标签 v1.20.0–v1.23.3 可用；public 源码的原理是客户端侧标志/UI及请求头改写；官方文案限定只解决次数，依赖官方接口。
- repro_steps: 运行 E-008/E-009/E-010 的读取/检索命令核对 X 公开实现；运行 E-012 的 clone/log/describe 命令核对历史与标签；用 E-011 归档 patch 对照旧 Xposed 实现。

### F-005
- status: candidate；evidence_ids: [E-009, E-010]；confidence: medium
- 服务端是否按 WIFI 头特别放行、isNeedTrial 的精确配额/期限/清晰度上限，以及是否所有内容都返回可试用 URL，没有运行响应证据；不可宣称“无限额度”或“解锁全部大会员画质”。
- repro_steps: 复跑 E-009/E-010 可确认客户端代码的边界；服务端假设需另行抓包并用不同网络头/isNeedTrial 开关做对照，不能由本报告单独升级为 validated。

### F-006
- status: validated；evidence_ids: [E-013, E-014]；confidence: high
- 1.23.0 起公开包改为自编 Dobby 库（初期 38 行，后续修正为 37 行）；公开 1.23.3 源码直证仅见 exit hook；提交标题/补丁描述支持其目的为过签。1.24+ 是否仍此实现未知。
- repro_steps: 运行 E-013 的读取/clone/show/tag 命令核对 native 源码、Java fakeSignatures 与 7b454c02 diff；E-014 说明公开 fork/DeepWiki 仍对应 1.23.3，闭源版本另需二进制验证。

### F-007
- status: candidate；evidence_ids: [E-003, E-014]；confidence: medium
- 1.24+ `.so` 具体新增作用/闭源加固强度没有可靠公开分析。公开 DeepWiki 只能解释 1.23.3 基线。
- repro_steps: 复读 E-003 官方归档公告并检索 E-014 所列来源；要判定真实 1.28.7 行为，需按第 5 节对样本 ELF/DEX 做导入导出、字符串与函数 diff。

### F-008
- status: validated（公开机制）；闭源延续部分 candidate；evidence_ids: [E-015, E-014]；confidence: high（仅限公开机制）
- 账号级远程黑名单与资格门槛是不同层：前者公开实现按 UID 查远端封禁并全局降级设置；后者公告以等级+大会员表述。不能混为同一检查。
- repro_steps: 运行 E-015 读取命令核对公开 Accounts/Setting/strings；用 E-014 的 Kimmy commit patch 核对只有一行端点变化；资格门槛的来源与边界见 E-006/E-007。

## 7. 未采信/冲突信息

- 搜索结果有 2026-07-06 媒体报道“哔哩漫游（原项目）收律师函删库”，对象是 `yujincheng08/BiliRoaming` 谱系；与本次官方 `BiliRoamingX/BiliRoamingX` 仍可访问且 HEAD 停在2024年不是同一事件，未拿它证明 X 闭源。
- Linux.do 2024-11 帖子称“删库跑路”，与本次实时 `git ls-remote` 和 GitHub 页面仍可见矛盾；只证明社区当时传闻，不作事实。
- 下载站/博客大量“解锁大会员画质”标题属于推广用语；与公开源码/官方文案“只解决试用次数、取决于官方接口”不符，未作为技术证据。
