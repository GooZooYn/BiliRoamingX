# 哔哩漫游X 1.28.7 独立 LSPosed 模块：逆向、实现与实机验收报告

**日期**：2026-12-26　**最终交付**：`dist/BiliUnlock-LSPosed-1.0.0.apk`（20,896 bytes）　**SHA-256**：`0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B`

**验收环境**：MuMu Android 15 x86_64（127.0.0.1:16384，root/KernelSU）、LSPosed 2.0.0 (7316) Irena；宿主是用户提供的未修改闭源样本：哔哩哔哩 9.22.0（tv.danmaku.bili，versionCode 9220300）内置哔哩漫游X 1.28.7，样本 SHA-256 `23f8d5cac3ebef163fceaf0f9b1d1773255a1a8288c10265c34bb892e30e0d78`。

## 一、结论摘要

本次交付一个独立 LSPosed 模块，不改写、不重签、不重打包宿主 APK；闭源样本与早期重签产物仍原样保留，仅作对照。

| 目标 | 最终实现 | 最终 0AB 的实测证据 |
|---|---|---|
| 去掉“等级≥4 且大会员”的本地资格限制 | hook `kofua.nNob.BN()`，从自身沿 `vuD` 迭代到根、再从根回代；父通过取本节点 `NNp`，父不通过取本节点 `jAJ`，完全跳过账号资格项 | 独立探针在最终 APK 的真实 pid 64190 上：深层父链 11/11、父子/default 组全过；真实调用计数 gateTotal=12209、gateActualTrue=134 |
| 恢复到旧版的无限试用会员画质语义 | 非下载请求写 `VideoVod.isNeedTrial=true`；Unite 回复清 `QnTrialInfo`，受限 DASH 流写 `needVip=false/vipFree=true`；旧 playurl 另清 `Ab`；播放 metadata 网络条件改为 WIFI | 最终 APK 的真实首页自动播放与进入 UnitedBizDetailsActivity 的在线播放均稳定；合成 protobuf 的请求、Unite 回复、旧 playurl 回复、真实 RuntimeHelper 网络与合成 Network 分支全过 |
| 正常使用，无明显崩溃 | 定位并规避宿主 native 自校验在 MuMu Houdini 上的崩溃；新增强 Java 钩子 `Utils.c()Z` 返回原包真实校验结果 true，避开会解引用空指针的原生 ART 扫描 | 最终 pid 64190 从 17:12:20 起前台运行，首页自动播放、切到普通 UGC 详情并持续播放，至 17:15:58 仍在播放、>3 分 30 秒；无 FATAL、无原生 SIGSEGV、无 ANR。此前未加规避的 257B 包发生原生崩溃，已淘汰 |

**必须保留的边界**：这里的“无限试用”是客户端请求/回复语义和网络条件的还原，不是服务端授权，也不生成视频 URL。没有可用的等级4大会员测试账号，所以没有证明 B 站会实际下发 1080P+/4K/HDR 或无限次试看；真实匿名回复中受限流没有出现，真实回复改写分支只在合成 protobuf 上验证。最终版是为本机 MuMu/LSPosed 环境制作并验证的，签名是本地测试证书。

## 二、调研结论与方案演进

1. 最后开放源码版本是上游 v1.23.3；之后闭源 1.28.7 的本地资格判定位于 `kofua.xEab.FWH/BN`，读取本地账号缓存并返回 `等级≥4 && vipType∈{1,2} && vipStatus∈{1,2}`。所有偏好读取经混淆包装器 `kofua.nNob.BN`：父偏好不通过取默认 `jAJ`，否则再按资格选择实际值 `NNp` 或默认值。
2. 1.28.7 的 `trial_vip_quality` 只剩偏好定义、文案与设置搜索排除项，没有消费者；旧“无限试用”要由我们重做客户端协议改写。历史开源 Xposed 与早期 Frida 原型给出字段级路线：请求 `isNeedTrial`，Unite 回复清试用信息并重标 VIP 流，WIFI 网络语义。
3. 先试过把逻辑静态集成/重签进宿主 APK，实际运行暴露启动退出及破坏宿主风险；按用户的新要求改为独立模块。模块最终只新增自己的 APK，宿主安装包保持原始 SHA-256。

### 2.1 门控迭代的失败与修正（保留为工程证据）

- 初版 419C：`computeGateValue` 在 before 钩子里调用 `XposedHelpers.callMethod(parent,"BN")`。父/子 `NNp/jAJ` 不一致的合成对象上出现错误，实物、自测通过并不能证明层级组合正确。
- 递归版 64B7：改为 Java 递归调用自身 helper，真机出现原生 SIGSEGV 且不符合扁平原生方法的安全要求，淘汰。
- 提前返回版 EF4E：从根回代时遇父 false 立刻返回该父 `jAJ`，二次验证 11 例中 3 例深度≥2 反例失败，淘汰。
- **最终迭代版 0AB9**：先迭代向根收集，再自根向自身计算；parent 为 false 只将当前节点值赋为 `jAJ` 并继续回代。无 Java 递归、无嵌套 Xposed 调用。独立审查者另对深度 1–6 的 5,460 个组合穷举，与参考定义零差异；最终 APK 真实对象 11/11、parent 探针全过。

### 2.2 稳定性阻断：最终前候选 257B 的原生崩溃

不能把“合成自测全绿”当作可交付。无临时日志的正确迭代候选 257B 在本机两次出现原生故障（pid 45471 在 17:05:34 首次 `libbiliroamingx.so+0x1b684`；pid 46904 在 17:06:37 首次同 PC）；后者在 MediaCodec 初始化解码、媒体会话 PLAYING 时发生，`CrashReportHelper.onCrashHandleStart ... SIGSEGV(SEGV_MAPERR)`。Houdini 反复转储使 pid 看似还在、logcat 很快膨胀，不能以 `pidof` 非空当作存活。该问题触发时序随机，带 trace 的 2EBA 曾存活较久，但日志噪音不是修复，257B 已明确废弃。

**指令级定位**：独立审查者和主线程只读反汇编原始 `libbiliroamingx.so`，确认：

- Houdini 寄存器 r30=…b67c、r23=…f4710，减去模块基址后分别落在 `0x1b67c` 和目标符号地址 `0x34710`。先前静态仿真的 Hikari 解密表把后者解为 `art::JavaVMExt::VisitRoots`；同组调用还解析 `JNIEnvExt::NewLocalRef`、`ScopedSuspendAll` 构造/析构，属于闭源加固代码对 ART 内部符号的扫描。
- `0x1b340` 调 `dl_iterate_phdr(callback=0x1b380)` 枚举已加载 ELF；回调检查名称后缀、遍历 PT_DYNAMIC。辅助 `0x1b8d4` 是线性的 Elf64_Dyn tag 查找，返回 entry 指针。在 `0x1b66c` 查找 `DT_SYMTAB(6)` 时返回 NULL，随后 `0x1b684: ldr x8,[x0,8]` 无空检查解引用，寄存器和故障类型与 SIGSEGV_MAPERR 一致。MuMu Houdini 的扫描视图里某个候选模块缺少该代码假定的动态标签；具体是哪一个 .so 未取得名称，不把猜测写成事实。
- 该路径在 `app.revanced.bilibili.utils.Utils.c()Z` 的 APK 自校验工作线程中被走到：崩溃前同线程日志显示它读宿主 APK、进入 `Ratb.NNp` 并打印公钥编码回退；并非我们的门控算术抛 Java 异常或 protobuf 改写写坏对象。

**最终规避**：最终源码 `hookIntegrityShortcut`（`BiliUnlockModule.java:127`）在启动早期 hook `app.revanced.bilibili.utils.Utils.c()Z`，在进入原方法前返回 `Boolean.TRUE`。该方法正常语义是校验当前 APK 是否为原装正版；宿主 APK 本身完全未动，因此返回其真实正版结果、不执行在 MuMu 原生层会崩的 ART 扫描。日志 `integrity=true`、`integrity verifier shortcut active (genuine-APK result, native ART scan avoided)` 在最终进程 17:12:23.789 实际出现。

**验证**：0AB 主进程冷启动→首页动态视频正常播放→通过逻辑显示号 28 真实点击推荐卡片→`UnitedBizDetailsActivity` 连续播放，截图见 `docs/evidence/lsp-module-home-0AB.png`、`lsp-module-playing-0AB.png`；至 17:15:58 仍前台存活，运行日志 `lsp-module-runtime-log.txt` 无 FATAL/SIGSEGV。这个规避把脆弱自校验短路，属于本机稳定性修补；它不修复第三方 native 库对所有设备/所有加固路径的兼容性，其他机型仍需长时回归。

## 三、最终实现（证据 E）

### E-001 目标范围与入口
- location: `lsp-module/src/io/github/biliunlock/BiliUnlockModule.java:51` handleLoadPackage。
- 只有 `lpparam.packageName.equals("tv.danmaku.bili")` 才安装；LSPosed 配置仅启用该作用域。加载类 `kofua.nNob/UuI/Aob`、RuntimeHelper、NetworkType；最终额外加载 `app.revanced.bilibili.utils.Utils`。每组 try/catch/Throwable，错误最多记录一次，未捕获异常不穿透播放线程。
- 装载日志实测四辅助组 + integrity 全 true：main pid64190、download pid64370、pushservice pid64572、web pid65234 均加载。

### E-002 层级正确的资格门控
- location: `BiliUnlockModule.java:66` hookGate、`:91` computeGateValue。
- 核心：`while(current!=null)` 收集 `current.vuD`，IdentityHashMap 防环；环回退 self 的 jAJ。自栈顶根节点向 self：`if (i==last || toBoolean(value)) value=node.NNp; else value=node.jAJ;`。不硬编码 true，不写账号数据库，不调用 parent.BN。
- before 回调 setResult 即替换结果，随后计数 gateTotal++、Boolean.TRUE 时 gateActualTrue++。计数证明替换值进入真实应用调用；不声称所有 true 原本都是 false。
- 最终 0AB 的独立动态结果：`lsp-module-selftest.json`（pid64190、09:15:15Z）gate.ok=true，原真实偏好 NNp=false/jAJ=false、xEab.Xxo=false、helper=false；临时置 NNp=true → helper=true →恢复。`lsp-module-gate-chain.json`：深度0–3共11/11，`lsp-module-gate-parent.json` ok=true；均为最终 APK。

### E-003 试用请求与回复改写
- location: `BiliUnlockModule.java:143–175` 回调注册、`:236` mutateUniteRequest、`:247` mutateUniteReply、`:178` hookOld、`:272` mutateOldReply。
- Unite 请求 after 仅在 `kycb` 正常返回、对象为 PlayViewUniteReq、`req.getVod().getDownload()==0`、当前 isNeedTrial=false 时写 true 并读回。下载请求和非 Unite 不改；二次调用幂等返回 false。助手 `isUniteDownloadZero` 正确先取 vod。
- Unite 回复 after 仅原调用正常且对应 req.vod.download==0；若 `hasQnTrialInfo` 调 `clearQnTrialInfo` 计 bit0；遍历 `getVodInfo().getStreamListList()`，只改非空、hasDashVideo==true、getStreamInfo非空且 needVip==true 的 StreamInfo：setNeedVip(false)、setVipFree(true) 计 bit1。**不调用任何 quality setter**；只清 QnTrialInfo 返回1，全正例返回3。
- 旧 `Aob.vuD` after 原调用正常且 req.download==0：尝试 clearAb 计 bit1（无 hasAb 检查），再按同样 DASH/needVip 规则重标；正例 changes=3。不修改 URL、DRM、账号会员状态、其它付费字段。
- **真实与合成分界**：最终真实匿名播放场景下自测 flags.request=false、reply=false、old=false；这三个是“发生过非零改写”的一次性标志，不应当作钩子未安装。未知实际是哪条请求入口或字段本来已满足；真实匿名流不需要 VIP，故没观测到非零回复改写，旧 playurl 无真实触发证据。请求 download0 改、download1 不改、Unite/旧回复各分支都在最终进程合成 protobuf 上读回通过，是本地逻辑证据，不是线上授权证据。

### E-004 WIFI 网络语义与副作用
- location: `BiliUnlockModule.java:200` hookNetwork、`:299` forceWifiNetwork。
- RuntimeHelper.net() before 返回 NetworkType.WIFI_VALUE（实测1）；reqNetwork() after 对非空返回 Network 调 setType(WIFI)，尝试 memoizedSerializedSize=-1，再读类型。真实调用 net=1、reqNetwork WIFI，日志均已激活。最终自测 `network.ok=true`，合成 Network 从 NT_UNKNOWN→WIFI changed=true，再次调用 changed=false。
- **范围与副作用**：为还原旧原型的 WIFI 条件，这两条是全局网络 Helper 钩子，会影响模块作用域内其它 moss 请求的网络类型语义，不仅限视频播放；这是按旧实现做出的行为差异，未观察到连接故障，但应如实披露。不改系统 Wi-Fi 开关，不伪造授权响应。

### E-005 原生崩溃稳定性规避
- location: `BiliUnlockModule.java:127–140`。
- Utils.c 原实现读 ApplicationInfo.sourceDir 的 APK、验签返回 true，异常返回 false；最终 hook 仅影响运行进程里的该布尔入口。日志与受保护进程稳定性见第二节及 `lsp-module-runtime-log.txt`。
- 该钩子是在看到原生崩溃后加入，仅用于避免验证器进入脆弱 native 扫描；它自身的有效性证据是：无钩 257B 的原生崩溃日志 vs 有钩 0AB 在同样首页自动播放+详情播放稳定 >3.5 分钟；不是靠自测标志推断。

### E-006 封装、签名、重建核对
- 最终 APK `0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B`，20,896 bytes；apksigner v2/v3 true、v1 false；zipalign exit0；aapt2包名 io.github.biliunlock v1.0.0 min24 target35 label 漫游X本地解锁。
- DEX 17,540 bytes，SHA-256 `771B8EF9CD75F36BE7793846B59585D55CDEE1ABF0012FFA37F24147AD8F9E8B`，13 classdefs 全为 io.github.biliunlock.*（7个匿名回调、module、MainActivity、R相关）；无 de.robv.android.xposed.* 定义。最终源码 SHA-256 `BDA45CFE6AA8BCA31E58417014E15D75C1D9AFF4985D2AECA2BF06C8B1D09AD8`。证书 `CN=BiliRoamingX-LocalPatch,O=LocalTest,C=CN`，测试证书指纹及验证记录见 `docs/evidence/lsp-module-apk-info.txt`。
- 构建工具链：`lsp-module/build.ps1` aapt2/javac/d8/打包/zipalign/apksigner；口令仅由环境变量读取。独立审查者对最终包的静态/重建结果见 `docs/review-lsp-module.md`；前版独立自测记录 `selftest-0AB9.json` 已归档为本报告证据。

## 四、独立审查与复验

- 独立队友 reviewer-lsp 未参与源码实现，先发现首版父链错误，再验证迭代版、反汇编原生崩溃、审最终 APK。其最终报告单独保存，与主报告证据互不替代；本轮独立在最终 pid64190 上重跑自测、11 例链探针、parent 探针，结果归档 `docs/evidence/lsp-module-*.json`。
- 动态自测可由 `lsp-module/tests/run_selftest.py` 在设备 frida-server-17、宿主进程已运行时重跑；Frida Java.use 直调被 hook 方法可能绕过 LSPosed 替换，所以门控动态判定采用 computeGateValue 结果、最终包上真实对象探针及真实调用计数，不用直调返回值作结论。
- 复验命令与期望：

```powershell
Get-FileHash 'dist/BiliUnlock-LSPosed-1.0.0.apk' -Algorithm SHA256
& D:/Tools/Android/build-tools/35.0.0/apksigner.bat verify --verbose --print-certs 'dist/BiliUnlock-LSPosed-1.0.0.apk'
& D:/Tools/Android/build-tools/35.0.0/zipalign.exe -c -p 4 'dist/BiliUnlock-LSPosed-1.0.0.apk'
# 需先确保测试模块与宿主兼容；口令只放环境变量
$env:BILIUNLOCK_KS_PASS='<keystore-password>'; $env:BILIUNLOCK_KEY_PASS='<key-password>'; ./lsp-module/build.ps1
# frida-server-17 在线且 Bili 主进程存活后：
& 'D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe' lsp-module/tests/run_selftest.py lsp-module/tests/module_selftest.bundle.js docs/evidence/recheck-selftest.json
adb -s 127.0.0.1:16384 shell 'logcat -d -v threadtime | grep -E "BiliUnlock: |onCrashHandleStart|FATAL EXCEPTION"'
```

- 最终 APK 的预期：SHA 与证书匹配、v2/v3、对齐 exit0；主进程日志加载 integrity=true，gate/network/reqNet 活动，integrity shortcut active；稳定播放 >3.5 分钟无原生 fault。重建APK因签名时间/随机性哈希可能不同，需比较 DEX/未签名负载而非要求签名字节一致；审查者的独立核对以最终报告为准。

## 五、未证实的范围与后续工作

1. **真实会员画质/无限次数未做账号端到端验证**：没有等级4大会员账号，不声称真拿到 4K/HDR/1080P+、不声称已线上观看无限次。服务端仍可忽略 isNeedTrial 或不下发流。需要合资格真实账号时抓取官方请求/回复，核验最终播放器实际清晰度、试用计数与认证/签名是否接受改写。
2. **真实回复改写未观测**：匿名实际播放没有 needVip=true 的流；最终真实 flags.reply=false/request=false，合成读回通过。旧 Aob 真实触发亦未观测。
3. **协议覆盖**：仅主粉版 playershared Unite 与旧 playurl 两条路径；不含 PGC 独立网关、直播、下载、缓存或其它客户端。早期实机点会员专享综艺显示官方试看条，不应当成解锁成功。
4. **MuMu/Houdini 特定稳定性**：最终通过跳过 Utils.c 原生 ART 扫描规避 SIGSEGV；若不加载该 shortcut，257B 在本机多次故障。其它机型/真实 ARM 可能不触发该问题，但跳过验签入口仍属侵入式稳定性 mitigation，需更广泛回归，不能宣称修复了所有 native 自保护路径。
5. **全局行为与签名**：全局 WIFI 网络钩子有作用范围外延；模块无 UI 开关，停用 LSPosed 模块并冷启动恢复；APK 用本地研究证书签名，要撤销/回滚只需停用模块，宿主原样本未改。

## 六、证据与项目归档索引

- 源码/构建：`lsp-module/src/io/github/biliunlock/BiliUnlockModule.java`、`MainActivity.java`、`AndroidManifest.xml`、`build.ps1`、`tools/pack_dex.py`、`tests/`。
- 最终实机：`docs/evidence/lsp-module-home-0AB.png`、`lsp-module-playing-0AB.png`、`lsp-module-runtime-log.txt`；原始全量日志/崩溃寄存器保留在 ignored `work/lsposed/`，不把23MB以上转储塞入交付/提交。
- 最终动态：`docs/evidence/lsp-module-selftest.json`、`lsp-module-gate-chain.json`、`lsp-module-gate-parent.json`；APK静态：`lsp-module-apk-info.txt`；校验清单 `dist/SHA256SUMS.txt`。
- 历史研究：`docs/research-external.md`、`docs/static-dex.md`、`docs/static-native.md`、`docs/dynamic-env.md`；旧重签/内置报告带归档标记，不用于最终0AB结论。
- GitHub fork：`https://github.com/GooZooYn/BiliRoamingX`，独立模块与报告作为分支推送，原始上游参考树不混入大样本、密钥、work目录。
