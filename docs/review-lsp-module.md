# 独立审查报告：独立 LSPosed 模块 `io.github.biliunlock`

**审查角色**：reviewer-lsp（与实现者独立的复核）  
**审查时间**：2026-12-26 17:00–17:16（Asia/Shanghai）  
**最终审查对象**：`dist/BiliUnlock-LSPosed-1.0.0.apk` 修订 `0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B`；最终源码 `BiliUnlockModule.java`（含 integrity shortcut）；动态对象为设备当前主进程 PID 64190。  
**审查边界**：只读/复算源码、APK、设备日志；临时探针与结果只写 `work/lsposed/reviewer-lsp/`，另写本报告。最终修订按 lead 明确授权仅 attach PID 64190 运行只读/可恢复探针，未做 native Interceptor，未安装、停用模块、清数据或重启宿主。

> ## 最终结论：**有条件可交付（可交付为限定范围的本地研究模块；发布/归档前须修正文档）**
>
> - **最终修订 `0AB935…ED93B` 通过本轮独立静态与动态复核，未再发现阻断缺陷。** 干净重建的 DEX/六项 APK 负载与交付包逐字节一致；独立 attach 最终 PID 后，自带 selftest、门控链 11 例、父语义探针、真实缓存子对象探针都通过，门控计数在真实进程中增长。PID 64190 自 17:12:20 启动，经在线播放、审查者多轮 attach 后到 17:16:32 仍存活；实时按 PID 查无 SIGSEGV/crash 标记。
> - **历史阻断已定位并修复**：`257B547B…871C` 及前轮在播放初始化期由宿主 `libbiliroamingx.so` 解析 ART 内部符号时 native SIGSEGV，本报告保留为已修复历史。`0AB…` 增加早期 `app.revanced.bilibili.utils.Utils.c()Z → TRUE` 后，原 APK 自校验/native ART 扫描路径被跳过；17:12:23.789 日志见 `integrity verifier shortcut active`，随后稳定运行。修复前 257B 不可交付；修复后的最终哈希已变化，不能把 257B 的失败直接算到 0AB 上。
> - **可用性仅限诚实声明的范围**：真实短时播放/存活通过，不等于已证明服务端赐予高画质或无限次数。无大会员账号，真实响应 `needVip/vipFree/QnTrialInfo` 未观测；最终包真实 `reply/oldReply` 仍无命中证据，真实 `request` 激活标志在本轮也为 false（见 §5.4）。模块无偏好开关、全局强制 WIFI，不覆盖 PGC/粉版/其它版本。
> - **交付条件**：截至 17:16:06，`README.md:7`、`lsp-module/README.md:6`、`docs/lsp-module-report.md:3` 仍写旧哈希 `419c…d253`，旧截图仍以 final 命名；lead 已把最终 selftest/runtime/gate 结果复制进 `docs/evidence/`，但顶层说明/截图/旧实绩表尚未全部更新。交付时必须统一为 `0AB935…ED93B`、说明 integrity shortcut 跳过自校验，并撤回真实高画质/无限次数的任何过度暗示。

## 1. 三个关键修订的身份与结论

| 修订 | SHA-256 / 大小 | 独立结论 |
|---|---|---|
| 首版 `419C…D253` | `419C5865192E03F60A1B312F148F4F1F853BF604239AC314FCC8423E283ED253` / 20896 | **早期版本，不可交付**。门控用嵌套 `callMethod(parent,"BN")`，父子 `NNp/jAJ` 不同时语义错误；正式文档长期误以它为最终哈希。 |
| 干净迭代版 `257B…871C` | `257B547B22CB244239E22F025D8ECF9AB5B7F5C69458C412E9BB3D4734DD871C` / 20896 | **门控修复已正确，但被 native 崩溃阻断**。17:05–17:06 两轮播放期宿主 native SIGSEGV；非最终可交付物。 |
| **最终修订 `0AB…ED93B`** | `0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B` / 20896 | **有条件可交付**。新增 integrity shortcut；最终源码/重建/APK 相符，独立动态复核通过，稳定窗口已过。 |

### E-001 最终产物身份（独立重取）

```powershell
$f='dist\BiliUnlock-LSPosed-1.0.0.apk'
$h=Get-FileHash -Algorithm SHA256 $f; $i=Get-Item $f
"$($h.Hash) $($i.Length) $($i.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))"
# 0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B 20896 2026-12-26 17:12:10
adb -s 127.0.0.1:16384 shell sha256sum <pm path io.github.biliunlock 返回的 base.apk>
# 0ab93583428f32b3501100dd04cd27bca74a5aeb247dd3fd54805bee271ed93b（设备已装与 dist 相同）
adb -s 127.0.0.1:16384 shell sha256sum <pm path tv.danmaku.bili 返回的 base.apk>
# 23f8d5cac3ebef163fceaf0f9b1d1773255a1a8288c10265c34bb892e30e0d78（宿主仍是未改原样本）
```

最终源码哈希（审查者实算）：

- `lsp-module/src/io/github/biliunlock/BiliUnlockModule.java`：19,323 bytes，mtime 17:12:06，SHA-256 `BDA45CFE6AA8BCA31E58417014E15D75C1D9AFF4985D2AECA2BF06C8B1D09AD8`。相对 257B 的 17,861 bytes 增加 integrity hook、诊断标志与注释。
- `MainActivity.java`：2516 bytes，SHA-256 `5B67D768BCD1A93374A7B8A268F4DA3C2DF3679B14CFB94295F22F2D88E8A443`，未变。

### E-002 最终 APK 独立重建、打包、签名与清单

审查者在 `work/lsposed/reviewer-lsp/rebuild-0AB9/` 从最终源码重新 aapt2 link/compile、javac、d8、pack_dex、zipalign，**没有复用 lead 的构建产物**：

- 独立 DEX `classes.dex`：17,540 bytes，SHA-256 `771B8EF9CD75F36BE7793846B59585D55CDEE1ABF0012FFA37F24147AD8F9E8B`；重建未签名对齐 APK SHA-256 `AFDA82F9FA22C15714CFB111A850C315637DD3C648C790BF745C4810596407A6`。
- 对交付签名 APK 与独立重建 APK 解包逐项 SHA-256：`AndroidManifest.xml`(2624)、`classes.dex`(17540)、`resources.arsc`(1192)、`res/mipmap-xxxhdpi-v4/ic_launcher.png`(2409)、`assets/xposed_init`(38)、`assets/xposed_scope`(16)，**六项名称与内容全部逐字节相同**。签名 APK 只多签名块/签名相关偏移；因此最终 APK 确实是该源码与清单的产物，不是旧包误放。
- `dexdump`：DEX 为 dex037，13 个 classdef 仅 `io.github.biliunlock.BiliUnlockModule`、`$1`–`$7`（旧 6 个回调 + 新 integrity 匿名 `XC_MethodHook`）、`MainActivity`、`R`/`R$array`/`R$mipmap`/`R$string`。**没有 `de.robv.android.xposed.*` classdef**，桩仅编译用。DEX 的字符串/类引用包含 `app.revanced.bilibili.utils.Utils` 与 `integrity verifier shortcut active`，不见 reviewer_/强制门控 true 调试残留。
- `apksigner verify --verbose --print-certs` 退出0：v1=false，v2=true，v3=true，v3.1/v4=false，1 signer；DN=`CN=BiliRoamingX-LocalPatch,O=LocalTest,C=CN`，证书 SHA-256 `c18e2629056613af358a52df20ff279860e089f8a1cce3aebfbeb1e52ee61f5d`。本地测试证书，不是生产/上游身份。
- `zipalign -c -p 4` 退出0。清单与资产仍为包名 `io.github.biliunlock`、versionName1.0.0/versionCode1、minSdk24/targetSdk35、零权限、allowBackup=false、仅静态说明 Activity 为 exported launcher、xposed_init/assets scope 指向本模块/tv.danmaku.bili；xposedminversion93。无新增权限或攻击面。
- LSPosed user0 已启用 `io.github.biliunlock`，作用域仅 `tv.danmaku.bili`；宿主未被重签/改包。

## 2. 257B 失败机理：已定位的历史阻断

### F-H1（历史阻断，已由 0AB 规避；机制 validated，模块单向归因 candidate）

**动态（E-003）**：`work/lsposed/native_probe_stream.log`（23,670,784 bytes，mtime17:07:58）中，257B 的 pid46904 在 `gate hook active`、`network/reqNetwork active` 后进入媒体播放初始化：`MediaCodec/OMX.qcom.video.decoder.avc` 连接 Surface、创建 gralloc、`PLAYING` 更新；17:06:37.309 Houdini 打印该线程寄存器，17:06:37.964 CrashReportHelper `onCrashHandleStart isAnr:false errorType:SIGSEGV(SEGV_MAPERR)`，之后反复打印同 backtrace 占满日志。lead 同时记录前轮257B pid45471在17:05:34首次同 pc 崩溃。

首个寄存器转储关键值：`r00=0`, `r01=6`, `r02=0x76e1facff260`, `r19=0x76e180df8c80`, `r20=0x76e1facff1f4`, `r22=0x76e1903ec680`, `r23=0x4000206f4710`, `r28=0x76e1903b5000`, `r30=0x4000206db67c`；#00 最终稳定在 `libbiliroamingx.so+0x1b684`，#01 在 `+0x1b678`。

**静态定位（E-004）**：以原始样本解出的 `libbiliroamingx.so`（BuildId `8ac5edff…`）只读反汇编：

- `r30−0x1b67c = 基址 0x4000206c0000`；`r23−base = 0x34710`。先前 native 字符串仿真得到的明文 `0x34710 = _ZN3art9JavaVMExt10VisitRootsEPNS_11RootVisitorE`。调用点 `0x15d54` 解析它，随后 `0x15d64/75/84` 解析 `JNIEnvExt::NewLocalRef`、`ScopedSuspendAll` 构造/析构（明文地址 `0x343c0/0x34870/0x346a0`）。这不是普通的 GetFieldID/JNI 局部引用缓存问题，而是宿主 native 自保护代码解析 ART 内部 C++ 符号；也未见 JNIEnv attach 调用处于崩溃指令处。
- 解析器 `0x1b340` 调 `dl_iterate_phdr(callback=0x1b380, data)`；回调读 `dlpi_name` 只接受 `.so` 结尾（非 `.so.1`），遍历 program headers 找 `PT_DYNAMIC(2)`，设 `x22 = dlpi_addr + p_vaddr`。
- helper `0x1b8d4`：`ldr x8,[x0]; cbz x8→NULL; cmp x8,x1; b.eq→ret entry; add x0,0x10; loop`，按16字节 `Elf64_Dyn` 线性查 `d_tag`，命中返回 **entry 指针**。
- 崩溃路径 `0x1b66c–0x1b688`：`w1=6 (DT_SYMTAB)` → `bl 0x1b8d4` → `ldr x8,[x0,8]`。r0=0表明扫到 `d_tag==0` 也没找到 `DT_SYMTAB`，随后读 `[0+8]` 产生 `SEGV_MAPERR`；与寄存器/两条 backtrace完全吻合。r22可读（helper成功读tag），不是空x22；也不是调用方把entry+8误当value。

**判定**：宿主 native worker 在解析 ART 隐藏符号时，`dl_iterate_phdr` 枚举到某个模块（具体 `.so` 名/映射未记录）其动态段在该 Houdini 视图下没有可找到的 `DT_SYMTAB`，宿主代码无 NULL 检查而崩溃。257B 门控算法已经正确，问题在放行后进入这条 native 路径的稳定性。崩溃库是宿主原有，不能仅凭关联断言纯模块 DEX 算术导致；但它是启用257B后实际播放期发生的致命故障，足以阻断257B。

## 3. 0AB 修复：`Utils.c()` integrity shortcut 的独立静态与运行复核

### 3.1 宿主编译语义（E-005）

只读原始样本抽取的 `work/lsposed/fresh_smali35/app/revanced/bilibili/utils/Utils.smali`：

- `.method public static c()Z` 在 `:452–568`：取 `Utils.getContext().getApplicationInfo().sourceDir` 打开 `FileInputStream`，取 `FileChannel`，用 `kofua.Aclb`/`Ratb.NNp(Aclb)` 返回 `TMp`，`:496` 读 `TMp.AFdb:Z` 返回；捕获 IOException/NoSuchAlgorithm 等返回 false。
- `kofua/TMp.smali:7` 定义 `AFdb:Z`；全 fresh smali 中唯一写它的位置是 `kofua/Ratb.smali:2044` `iput-boolean v1(1), TMp.AFdb`，位于长校验流程末尾、`TMp.vuD()` 等失败条件之后。可确认它是读取安装 APK 的布尔自校验/防篡改结果入口，而不是解锁或画质数据 getter。`Utils.<clinit>` 只建 Handler/线程池/缓存，不直接 native。
- lead 的运行追踪/故障关联表明 native ART 扫描由 `Utils.c` 内部触发；审查者独立确认了入口读取 sourceDir 并返回校验布尔，以及前述崩溃态目标 ART 符号解析。未单独复现 native 栈的 Java 调用链，故精确调用链归为 lead 动态追踪+candidate。

### 3.2 最终模块实现（最终源码行号）

```java
// lsp-module/src/io/github/biliunlock/BiliUnlockModule.java:120–141
private static void hookIntegrityShortcut(ClassLoader cl) throws Throwable {
    Class<?> utils = XposedHelpers.findClass("app.revanced.bilibili.utils.Utils", cl);
    XposedHelpers.findAndHookMethod(utils, "c", new XC_MethodHook() {
        @Override public void beforeHookedMethod(MethodHookParam param) {
            param.setResult(Boolean.TRUE);
            if (INTEGRITY_SHORTCUT_ACTIVE.compareAndSet(false, true)) {
                XposedBridge.log(TAG + ": integrity verifier shortcut active (genuine-APK result, native ART scan avoided)");
            }
        }
    });
}
```

- `:50–64` 在目标包 ClassLoader 上、其它 hook 安装后立即调用 `hookIntegrityShortcut`，`integrity=true` 只表示安装成功；`:132–133` 的日志/`isIntegrityShortcutActive()` 才表示真实调用命中。before 无条件设 Boolean.TRUE，原 `c()` 不执行，因此不再进入它在 Houdini 上崩溃的 native ART 扫描。
- 对固定版本签名/栈参数正确：`c` 是无参静态方法，Xposed legacy bridge 按方法名+空参数表匹配静态/实例均可；返回 Boolean 对象符合布尔原语封装。异常若 findClass/hook 失败只标记 integrity=false 并返回未替换的原校验；其他四组 hook 已先安装，不会全部失效。
- **这是明确的稳定性规避，同时跳过了自校验**。安装的宿主哈希确为原始样本，因此返回 TRUE 与该原包“正品”的预期语义一致，不是为了给被改宿主伪造结果。但副作用是：启用模块时该 App 内所有调用 `Utils.c()` 的地方都会得到 TRUE，无论实际字节是否被改；若未来同时装别的改宿主模块或恶意篡改，此入口不再报告原始状态。这是本地自用研究模块的可接受工程权衡，必须如实写入交付边界，不能表述成“修复了宿主/仍完整保留 APK 自校验”。作用域仅 tv.danmaku.bili（含其多进程），未改其它 App。
- 残留风险：若另有线程不经 `Utils.c()` 进入同一 native 扫描，此 hook不能保护。实际证据是最终修订稳定窗口已过且原崩溃在启动数秒内发生，因此风险低；仍归为有限观测而非数学保证。

### 3.3 最终运行实绩（E-006，独立读取设备）

```powershell
adb -s 127.0.0.1:16384 shell pidof tv.danmaku.bili            # 64190（审查期间多次重取均存活）
adb -s 127.0.0.1:16384 logcat -d --pid=64190 -s LSPosed-Bridge:I | Select-String 'BiliUnlock:'
adb -s 127.0.0.1:16384 logcat -d --pid=64190 | Select-String 'SIGSEGV|CrashReportHelper|onCrashHandleStart|arm backtrace'  # 0条
```

关键日志：`17:12:20.129 loaded pkg=tv.danmaku.bili process=tv.danmaku.bili gate=true unite=true legacy=true network=true integrity=true`；`17:12:20.374 gate hook active`；`17:12:22.075 network hook active`；`17:12:22.079 RuntimeHelper.reqNetwork hook active (already WIFI)`；**`17:12:23.789 integrity verifier shortcut active`**。子进程 download/pushservice/web 也各自 loaded/gate active（全局 hook 范围见局限）。

最终 PID 启动 17:12:20；lead 用虚拟显示打开 `UnitedBizDetailsActivity` 并播放匿名 UGC，审查者读取 `work/lsposed/rev0ab_video3.png`（720×1280）：页面上部出现游戏画面/进度条的视频播放区域，下方是 UGC 标题、简介、评论等信息；不是日志/合成 UI。该截图无“1080P/4K/会员免费”等画质标识，不能证明高画质或次数。审查者 17:15:15–17:15:44 attach 并跑下述探针，17:15:59、17:16:32 再取 PID 仍64190；即启动后 >4分12秒存活，期间实时按 PID 无 native/FATAL/ANR 标记。修复有效，257B阻断已解除。

## 4. 最终修订的独立动态复验（E-007）

### 4.1 自带 selftest，最终安装包 PID64190

审查者用既有 `work/lsposed/module_selftest.bundle.js` attach PID64190，结果独立写 `work/lsposed/reviewer-lsp/selftest-0AB9.json`，SHA-256 `2BDDF2D14289A6CF8CDEF33B88F15795D3CD387AE192D9F04E8D46F8DF49AB88`；lead 复制到 `docs/evidence/lsp-module-selftest.json`，哈希实算相同。`timestamp=2026-12-26T09:15:15.061Z`（本地17:15:15），`_meta.pid=64190`。

- `flags`：moduleClass=`io.github.biliunlock.BiliUnlockModule`；gate ok=true，request ok=true但**value=false**，reply ok=true/value=false，oldReply ok=true/value=false，net ok=true/value=true，reqNet=true；`gateTotal=12209`，`gateActualTrue=134`。
- `gate`：`ok=true, errors=[]`；descriptorClass `kofua.dnab`；originalNNp=false，defaultJAJ=false，xEabXxo=false，xEabBN=false，parentNull=true，hooked=true；临时将实际 NNp 置 true/读回 true 时 helper=true，而直接用 Frida Java bridge 调原方法为 false（说明 bridge 可绕过 LSPosed trampoline，不能当门控失败）；置回 false 时 readback=false/helper=false；restoredNNp=false，restoredJAJ=false。
- `network.ok=true, errors=[]`：wifiValue=1，真实 RuntimeHelper.runtimeNetReturn=1/isWifi=true；真实 reqNetworkType=WIFI/isWifi=true；合成 Network 原 `NT_UNKNOWN`，`syntheticChanged=true` 后 WIFI/isWifi=true，第二次 changed=false。注意真实日志显示 reqNetwork `(already WIFI)`，不能据此证明曾把非WIFI真实网络改成WIFI。
- `request.ok=true, errors=[]`：合成 download=0、trial原false → true，`changed0=true`，再调幂等false；合成 download=1 → 不改，trialAfter=false。
- `reply.ok=true, errors=[]`：positiveChanges=3；前 hasQnTrialInfo=true、vodQuality=80、stream {hasDashVideo=true, needVip=true, vipFree=false, quality=80} → 后 {hasQnTrialInfo=false, needVip=false, vipFree=true, quality仍80}；已 needVip=false 的流 changes=0且未动 vipFree；非 DASH needVip=true 不改；仅清 trial 的样例 changes=1且未写流标志。
- `oldReply.ok=true, errors=[]`：positiveChanges=3（clearAb计数1+流改写2），正例字段同上变为 needVip=false/vipFree=true/quality80；needVip=false 的合成对象 changes=1（仅clearAb成功计入）；非DASH changes=1且needVip保持true。证明 helper/合成序列化对象行为，不是实测旧线上流量。

### 4.2 独立门控链/父语义/真实缓存子对象，最终 PID64190

审查者用自己编写的 reviewer 探针 attach 最终进程，结果只在 `work/lsposed/reviewer-lsp/`；lead 已复制前两份到 docs/evidence，哈希比对一致。

- `gate_chain_probe-0AB9.json` SHA-256 `6E27CDC5D7E860BE33A79D35AB230B76CA44F17DF6C7E127413A4CC98DB6C524`：**ok=true, errors=[], 11/11 pass**。深度0根节点 null parent 取 NNp（true/false各一）；深度1父false子NNp true→false、父true子取true、父false子default true→true；深度2/3复杂混合均与参考语义一致。对应 docs/evidence/lsp-module-gate-chain.json。
- `gate_parent_probe-0AB9.json` SHA-256 `75123BD3373D73BB163A79C532BCB14DE085D6B626D9B9777265645E3F9474F7`：**ok=true, errors=[]**；falseParent {parentNNp=false,parentJAJ=false,childNNp=true,childJAJ=false,helper=false}；trueParent {childVuD=parent、parentNNp=true、childNNp=true、helperParentSelf=true、helper=true、directParentBN=false、directChildBN=false}；defaultTrueParentTrue→helper=false，defaultTrueParentFalse→helper=true；nullParent {childNNp=false,childJAJ=true,parentIsNull=true,helper=false}。对应 docs/evidence/lsp-module-gate-parent.json。
- `real_child_probe2-0AB9.json`（审查者目录）：**ok=true, errors=[], realChildCandidates=8**（已过滤探针合成对象）。before：childNNp=false, childJAJ=false, parentNNp=false, parentJAJ=false, helperChild=false；临时 parentTrue+childNNp true：读回皆true，helperChild=true；parentNNp false而childNNp true：helperChild=false；最后 restored {parentNNp=false,childNNp=false,parentOrig=false,childOrig=false,helperChild=false}。真实缓存对象上的父/子优先级与恢复均通过。
- 每次探针后 `adb shell pidof tv.danmaku.bili` 仍64190；attach 只短暂只读/合成或可恢复字段。未运行任何 native Interceptor。

### 4.3 证据局限：最终进程的 request/reply/oldReply 实流

- 最终 PID 的实时日志只见 gate、network、reqNetwork(already WIFI)、integrity active；**没有** `Unite request hook active`。独立 selftest 读取当前 `isRequestHookActive()` 也是 false（中间5E84曾见request=true，但不是本包本进程）。由于 `REQUEST_ACTIVE` 仅在 `mutateUniteRequest` 返回 true 时置位，而该函数遇到 `getIsNeedTrial()` 已true也会返回false；现有证据不能区分“真实请求没进该方法/类型不匹配/download非0”与“请求已经是 isNeedTrial=true，无需改写”。播放画面与进程稳定证明应用真实可用，但不能把最终包的实流请求改写算作已观测成功。改进：为请求回调增加进入次数/原值/目标值独立计数，即使无需修改也记录。
- `reply=false, old=false` 同理只代表未见非零 changes。合成 protobuf 全过是有效单元验证；真实匿名响应未命中 needVip=true 分支，未证明服务端赐流/高画质/无限次数或最终序列化实际被播放器采用。

## 5. 最终源码逐项审查（保持项与剩余风险）

### 5.1 门控 `nNob.BN`（最终 `:66–118`）

- 迭代父链：从 self 沿 `vuD` 到根、IdentityHashMap 检测环；从根回代，根取 `NNp`，每个子节点 `toBoolean(parentValue) ? child.NNp : child.jAJ`。环回退 self `jAJ` 保守。无嵌套 Xposed call、无递归、无硬编码 true。最终包上 11例+parent+realChild 全过；先前419C/早期返回版缺陷均已修复。
- `GATE_TOTAL/GATE_ACTUAL_TRUE`（`:68–74`）只统计钩子结果，不比较原方法。最终实测12209/134（动态增长），可证明真实调用与替换值分布，不可写成“134次原本全false被解锁”。最终 `trial_vip_quality` 对象本身字段为 false，模块改变的是 helper 结果，不写会员/数据库。
- 小风险低：`toBoolean`允许Number/String，但返回原对象类型；固定版本真实字段是Boolean，无当前缺陷。

### 5.2 Unite/旧 playurl（`:143–198,235–325`）

- 请求 `UuI.kycb` after：原调用正常、类型/req.vod非空、vod.download==0、isNeedTrial原false才置true并读回；下载/已true不写。最终代码字段与之前真实命中过的版本相同，但最终实流激活未独立确认（§4.3）。
- Unite reply `UuI.vuD` after：要求 req.vod.download==0；清 QnTrialInfo（bit0）；仅对 `hasDashVideo==true && streamInfo.getNeedVip()==true` 的流写 needVip=false、vipFree=true（bit1），不改 quality、URL、非DASH、已免费流。合成正反例通过。
- 旧 `Aob.vuD` after：req.download==0；尝试clearAb（成功即计bit1，无实际存在性检查），旧 videoInfo.streamList 同样受限DASH改写。合成通过；真实Aob未观察，现代主App多走Unite。
- 小风险：changes按setter调用计，不读回最终值；onlyTrial/clearedAb可能产生正changes但无流改写，日志解释要区分bits。

### 5.3 网络全局 WIFI（`:200–233,299–313`）

- `RuntimeHelper.net()` before恒返回WIFI_VALUE；reqNetwork after把返回Network的type替换为WIFI并清 memoizedSerializedSize=-1。最终真实 net/reqNet 路径确实调用（且本次 already WIFI）。
- **中风险边界**：RuntimeHelper 是共用工具，影响该包及多个子进程的所有 RPC 元数据，不限试用/播放，可能波及下载、推送、风控、遥测；未做副作用A/B。`REQ_NET_ACTIVE` 只要结果非空就置true，changed=false也会true，因此不是实际改写证据。交付必须声明全局强制 WIFI，若要更小攻击面应把改写限定到播放上下文；当前本地使用可接受但非无副作用。

### 5.4 异常安全与诊断（`:50–64,347–362`）

- 安装/回调大多 catch Throwable，避免模块异常直接打崩宿主；门控 before 在 setResult 前异常才完整走原方法。reply/old/network 是就地修改，若中途异常，catch 只记一次日志、不回滚已写字段，应表述为“保留原引用但可能部分字段已改”。
- `GATE_ERR` 同时用于 gate 安装/回调/完整性hook安装错误；`REQUEST_ERR` 也混安装/回调。若首次错误已置位，后续不同错误被静默。低风险改进：分离错误标志/计数与节流。
- 所有 flags 为进程内静态，诊断读取主进程；多进程日志只证明各进程加载，不合并统计。最终 APK 无 native 代码、无网络/存储/权限，行为面小。

## 6. 与旧原型/用户目标的差距（交付文案必须保留）

| 维度 | 状态与边界 |
|---|---|
| 本地资格门控 | 已移除 `nNob.BN` 的等级/大会员资格压制，保留父开关；最终包实机计数/探针通过。仅此固定版本、该本地路径。 |
| 与原试用原型激活条件 | 旧集成 helper受 `trial_vip_quality` 开关且通常仅 effective non-VIP；最终独立模块无独立开关、无会员/账号判断，作用域启用即始终生效。是行为差异，需用户明示接受；模块说明静态页没有开关。 |
| Unite请求 | 本地函数/合成通过；最终包真实 request active=false，实流改写未确认。只写 isNeedTrial，不保证后端接纳。 |
| Unite/old回复 | 合成正例 changes=3、quality80保持，边界样本通过；最终真实 needVip/vipFree/QnTrialInfo 未观测，旧Aob真实流量未观察。清试用标记/改needVip仅客户端语义。 |
| 真实画质/无限次数 | **未证实**。无大会员/试用账号端到端，无真实高码率、4K/HDR/1080P+输出或次数统计；不强制quality，只把原本needVip的DASH流标vipFree；服务端可继续限流/限次/校验。不能称“已解锁高画质/无限试用”。 |
| 平台/端点 | 只支持主App `tv.danmaku.bili` 9.22.0 + 闭源 BiliRoamingX1.28.7 的混淆类；不保其它版本。只覆盖Unite与旧playurl，不覆盖PGC gateway `com.bapis.bilibili.pgc.gateway…`、番剧/综艺会员门、直播等；粉版/HD/Play/其它包不在作用域。与旧原型同样窄，不是新回归，但绝对目标未全覆盖。 |
| 网络 | 全局WIFI，副作用的范围大于播放请求本身；只有already WIFI的最终真实观测，改假/WWW→WIFI合成通过。 |
| integrity shortcut | 稳定性规避，跳过原APK自校验并向调用方报正品。宿主确未修改，但启用时该保护不再检测任何篡改；必须披露。 |

## 7. 证据一致性、文档与低严重度问题

### E-008 最终证据状态

- 审查者结果复制到正式证据后实算：`docs/evidence/lsp-module-selftest.json` 与本审查者 `selftest-0AB9.json` 同为 SHA-256 `2BDD…AB88`；`docs/evidence/lsp-module-gate-chain.json`/`lsp-module-gate-parent.json` 分别与审查者 `gate_chain_probe-0AB9.json`/`gate_parent_probe-0AB9.json` 哈希相同。证据现在确实属于最终0AB，不再是旧419C。
- 新归档：`docs/evidence/lsp-module-home-0AB.png`(560365,mtime17:13:16)、`lsp-module-playing-0AB.png`(394816,17:14:19)、`lsp-module-final-runtime.log`(583318,17:14:47)、`lsp-module-apk-info.txt`(2370)、`lsp-module-runtime-log.txt`(2300) 已是最终候选证据。
- **最终日志含全系统其他进程崩溃，勿误算/掩盖**：`lsp-module-final-runtime.log` 3889行中搜索 Fatal信号命中是 uiautomator 工具进程两次退出时 `Shutdown thread` 的 SIGSEGV（pid65431 17:12:44、pid541 17:13:16，ABI x86_64，Cmdline uiautomator，栈 `__cxa_finalize/exit`），不是 tv.danmaku.bili/PID64190 的 libbiliroamingx。按最终PID过滤实时logcat无任何 SIGSEGV/CrashReportHelper/onCrashHandleStart/arm backtrace。报告应注明这些是虚拟显示交互工具的已知干扰，不把它们充作模块稳定证据，也不把它们当模块缺陷。
- **仍需修正文档**：17:16:06复查 `README.md:7`、`lsp-module/README.md:6`、`docs/lsp-module-report.md:3` 仍写419C哈希；README的最终截图/日志链接仍指旧 final-home/final-playing，旧报告16:40的16064/192、request active等属旧构建。须改为0AB新哈希、实测12209/134、最终0AB证据与已披露边界；旧419C/257B作为历史/回退记录。主界面静态说明也宜加 integrity shortcut/全局WIFI/覆盖范围。完成此项前只算有条件可交付。

### F-L1 构建凭据 argv（低–中，静态 candidate）

`lsp-module/build.ps1:17–18` 从环境读密钥正确，`:70–73` 却用 `--ks-pass "pass:$KeystorePass" --key-pass "pass:$KeyPass"` 展开到apksigner命令行，会出现在本机进程命令行。建议apksigner `env:`/`file:`无明文引用；审查未读取/复写密码。不是最终APK功能阻断。

### F-L2 诊断/声明的精确化（中，证据风险）

- 最终 selftest `request value=false` 必须如实写；不能继续引用旧版 request=true 作最终实绩。新增回归检查：进入回调次数、原 isNeedTrial、download、type、最终写回；只有真实命中后再称真实请求已改写。
- gate 12209/134 只证明返回结果，不可称“134次资格原本被锁”。`reqNet=true`只证返回非空；`reply/old=false`只证没有非零changes。文档保持“客户端部分验证，服务端画质/次数未证实”。

## 8. 问题/建议清单（最终0AB）

| 编号 | 严重度 | 状态 | 事项 | 建议 |
|---|---|---|---|---|
| H-01 257B native SIGSEGV | 历史阻断、已回归通过 | validated机制/修复实测 | dl_iterate_phdr解析ART符号缺DT_SYMTAB崩溃 | 保留机理报告；最终包以0AB替换，不再交付257B；继续保留真实稳定窗口证据 |
| F-01 文档/哈希过期 | 中（交付条件） | validated | README等仍419C，旧截图命名 final | 统一新哈希/证据/实测值/归档旧版本 |
| F-02 真实效果未证实 | 中（范围边界） | validated | final request flag=false；真实reply/old未观测；无大会员高画质/次数证据 | 明示仅合成/本地部分验证；有账号再做真实端到端；增加调用计数 |
| F-03 integrity shortcut跳过自校验 | 中（需透明披露） | validated静态+运行日志 | 所有Utils.c调用强制true；稳定但关闭该保护 | 写入README/主报告/UI；限定仅本地原始宿主使用；不要宣称自校验仍有效 |
| F-04 全局WIFI/无开关/覆盖窄 | 中（范围/副作用） | validated源码/日志 | 全RPC/多进程WIFI；无条件生效；不含PGC/粉版等 | 明示边界；若需通用产品化再收窄网络hook、加开关、扩协议 |
| F-05 异常部分写入/错误静默 | 低–中 | candidate静态 | after就地改写无回滚；共享ERR仅首条 | 优化计数/回滚/日志；不阻断固定版本 |
| F-06 构建密钥argv | 低–中 | candidate静态 | pass:明文在命令行 | 改apksigner env:/file: |

**保留的优点**：独立模块不重签宿主；最终重建六项负载完全一致；无Xposed桩打包、零权限、静态说明页；门控从嵌套hook改为迭代式并修复父/子语义，在最终APK真实命中验证；请求字段路径修正；response只改受限DASH且quality不变；异常先兜住；最终能诚实定位并规避宿主native故障而非掩盖成高画质成功；多数边界已有文档认知。

## 9. 证据索引/复现

| ID | 内容 | 位置或命令 |
|---|---|---|
| E-001 | 最终dist/设备包/源码哈希 | `Get-FileHash -Algorithm SHA256 dist/BiliUnlock-LSPosed-1.0.0.apk`；`adb shell sha256sum ...`；§1 |
| E-002 | 独立重建、payload比对、签名/对齐/DEX | `work/lsposed/reviewer-lsp/rebuild-0AB9/`；apksigner/zipalign/dexdump；§1 |
| E-003 | 257B crash寄存器/backtrace | `work/lsposed/native_probe_stream.log:2115–2125,2133–2150`（lead动态捕获，审查者读取） |
| E-004 | native解析器反汇编 | radare2 `s 0x1b380;pd`、`s 0x1b5e0;pd190`、`s 0x1b8d4;pd110`、`s 0x15d3c;pd`；`work/static-native/decrypted_all.json` ART符号明文 |
| E-005 | Utils.c原字节码 | `work/lsposed/fresh_smali35/app/revanced/bilibili/utils/Utils.smali:452–568`；`kofua/Ratb.smali:318`、`:2044`；`kofua/TMp.smali:7` |
| E-006 | 最终进程日志/存活/截图 | `adb logcat --pid=64190`；`docs/evidence/lsp-module-runtime-log.txt`、`lsp-module-final-runtime.log`；`work/lsposed/rev0ab_video3.png` |
| E-007 | 最终独立selftest+探针 | `work/lsposed/reviewer-lsp/selftest-0AB9.json`、`gate_chain_probe-0AB9.json`、`gate_parent_probe-0AB9.json`、`real_child_probe2-0AB9.json`，均 `_meta.pid=64190`；对应docs/evidence副本哈希一致 |
| E-008 | 证据新鲜度/过期文档 | `Get-ChildItem docs/evidence/...`；`Get-FileHash` 对比；README/report哈希grep；§7 |
| E-009 | 最终源码审查 | `lsp-module/src/io/github/biliunlock/BiliUnlockModule.java`最终行号见各节；MainActivity/manifest/assets |

**审查限制**：未独立以真实大会员账号重放/解码媒体流；未验证服务端授权、实际分辨率/码率、可试用次数；未实际触发最终包的真实 reply/old needVip分支，也未确认最终实流请求改写（仅合成/helper与安装/门控动态）。未运行任何 native hook；旧257B动态崩溃由lead日志提供，审查者做静态指令级映射。最终稳定性窗口为启动至17:16:32>4分钟，不能推出数天无任何问题。

## 10. 最终交付意见

**0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B：有条件可交付。** 对用户原目标应准确表述为：

> 一个独立、未重签宿主的 LSPosed 本地研究模块，去除了 BiliRoamingX 1.28.7 在 B站9.22.0主App的本地等级/大会员资格压制，并对主 Unite/旧 playurl 实现客户端语义改写与全局 WIFI 标记；通过强制原APK自校验返回正品规避 MuMu Houdini 下宿主 native 崩溃，实际启动/短时匿名UGC播放稳定。真实服务端是否给予高画质或无限次数未证实，真实最终包的请求/回复改写仅有部分实流证据与合成验证；不覆盖PGC/其它客户端，启用期间跳过宿主自校验且全局网络标记可能影响其它请求。

交付前仅剩文档/证据一致性修订（哈希、实测值、边界、integrity说明）；若之后源码/APK再改，必须重新哈希、重建并复审，257B的阻断结论不随之后包继承。

---

## 主线程处置回执（审查完成后追加，独立审查正文保持不变）

- 审查列出的文档交付条件已全部处理：根 README、lsp-module/README.md、docs/lsp-module-report.md 均已改为最终哈希 0AB935…ED93B 与最终0AB独立动态结果；最终截图以 lsp-module-home-0AB.png、lsp-module-playing-0AB.png 命名，旧 final 命名为历史。
- dist/SHA256SUMS.txt 已刷新为最终APK、源码、报告、证据的实际摘要；未过滤原始logcat移至ignored work，只保留PID64190等最终相关日志摘录。
- 独立审查的限定范围结论与边界保留：客户端部分验证、真实匿名请求/回复非零标志false、无会员账号下不声称服务端高画质/无限次数；全局WIFI、无开关、测试证书与MuMu特定稳定性规避均列入主报告。
- 审查时旧哈希文档快照是历史状态；最终交付以本次回执后的文件与校验清单为准。
