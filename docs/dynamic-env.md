# 动态环境与原包门禁验证记录（env-dynamic）

> 范围：本文件只记录本队友实际执行过的 MuMu/ADB/Frida/logcat 操作及动态证据。静态结论来自队友 `docs/static-dex.md`、`docs/static-native.md`，引用处明确标注。原始样本未修改；动态脚本、日志、截图和 native 副本全部在 `work/dynamic/`。

## 0. 交付摘要

- MuMu 实例 0（Android 15 / API 35 / x86_64）冷启动成功；ADB 在线且已是 root（KernelSU），`/system/bin/su` 存在。实例 1（Android 12）未启动，见 §7 边界。
- `/data/local/tmp/frida-server-17` 原本未运行；已用 root 启动并验证 Frida Python 客户端连上设备、枚举 80 个进程。Frida MCP 的 attach 实现绑定本机 device，不用于安卓；本报告使用可复用 Python 脚本直连。
- 原始 APK 经 `adb install -r` 安装成功；安装前实例 0 上无 `tv.danmaku.bili`、`com.bilibili.app.in`，是干净安装（原包 firstInstallTime 本地 05:07:03，uid `u0_a53`）。
- 冷启动实测 `MainActivityV2` 在 MuMu 的 **Display #2 / mumuscreen001**，不是默认 Display #0；scrcpy 默认画面看到的是主屏桌面。用物理 display id `4619827767814508545` 才能抓到哔哩哔哩画面，首启显示《哔哩漫游X》使用说明弹窗。
- 原生库 `libbiliroamingx.so` 已映射进目标进程；唯一导出 `JNI_OnLoad`（vaddr `0x7774`，size `17324`）。动态 Java 反射读到 3 个类共 15 个 native 方法，调用 `LibBili.getCpuCount()` 返回 `4`，说明原生注册已生效并可进入 native 实现。**没有直接断在 JNI_OnLoad 第一条指令**；入口逻辑与“只注册、不解 DEX”由静态队友验证。
- 模块欢迎页真实渲染，logcat 只有一条直接标签日志：`I BiliRoamingX: Add icon font drawable inflate delegate success`。模块字符串/SQL 等标记在 APK 的 `classes35.dex`、`classes36.dex` 中已静态存在；运行时枚举的 app loader 是 base.apk 的 PathClassLoader，未见独立 dex 文件加载。**动态侧没有证据支持“运行时解出额外 DEX”**，与静态 `F-004` 一致。
- Frida 17 已不内建 Java 桥。本机可复用的方案是 `frida-compile 19.1.0` + 已有 `frida-java-bridge 7.0.13`；注意 ESM 默认导出，必须 `bridgeModule.default || bridgeModule`。已用此桥在**原始未改包**上实测：`xEab.BN()=false`、`xEab.Xxo()=false`、`FWH()` 返回 null 对象、静态布尔 `FWH=false`、`uckb()=0`、`NNp=null`；272 个 `nNob` 活跃实例的 `NNp` 与默认 `jAJ` 全部相等（非默认差异 0）。
- 临时 Frida 实验（只在进程内存，不写 DEX/APK）：将 `kofua.jnjb.VDkb`（`trial_vip_quality`，默认 false、无依赖）的运行期实际字段 `NNp` 置 true 后，总闸仍使其 getter 返回 false；临时让 `nNob.BN` 在依赖通过时返回 `NNp`，getter 变 true（此时 `xEab.Xxo()` 仍 false）；恢复后再临时让 `xEab.Xxo()` 返回 true，getter 也变 true。撤销钩子后 getter/Xxo 均回到 false。**两种单点绕过方向均在原包上产生可观察结果。**
- 重要状态提示：实验后旧安装的后续进程一度读到 `trial_vip_quality.actual=true`（详见 §7），随后检测到外部已卸载并重装（新 firstInstallTime 05:24:32、uid `u0_a63`、shared_prefs 为空）。不是本队友执行的新安装，本队友在该重装后未再 attach/启动/改任何状态；Lead 已接手 gateoff 安装测试。

## 1. 设备、实例与 Frida 环境

### E-DYN-01 MuMu 初始状态与启动结果
- 命令：`& 'D:\Tools\MuMuPlayer\nx_main\MuMuManager.exe' info -v all`
- 摘录（初始）：两个实例均 `is_android_started:false`、`is_process_started:false`；只读 PID 可见 `MuMuNxMain`、`MuMuNxService` 等，没有可用 adb 设备。
- 启动：`MuMuManager.exe control launch -v 0` 返回 `{"errcode":0,"errmsg":""}`；随后 `adb connect 127.0.0.1:16384`，最多 5 轮探测，`device offline → device`。启动日志中 `player_state: starting_rom → start_finished`、`adb_port:16384`、`is_android_started:true`。
- 未启动实例 1（`127.0.0.1:16416`，Android 12）。原因：实例 0 启动后 `Win32_OperatingSystem.FreePhysicalMemory` 仅约 786 MB；且随后 Lead 指示阶段收尾。没有对实例 1 做安装/数据改动。
- 证据文件：`work/dynamic/device-before.txt`、`packages-before.txt`。

### E-DYN-02 设备属性、root、su
- 设备 serial：`127.0.0.1:16384`，型号 `23117RK66C`，`ro.build.version.release=15`，`sdk=35`，`ro.product.cpu.abi=x86_64`；ABI list 中以 x86_64 为首（其余输出被本环境脱敏为占位符）。
- `adb shell id` → `uid=0(root) gid=0(root) … context=u:r:ksu:s0`；`adb root` → `adbd is already running as root`；`persist.nemu.root_state=open`；`command -v su` → `/system/bin/su`；包列表含 `me.weishu.kernelsu`。
- `/data` 可用约 105G（126G 总量，使用 21G）。
- 初始安装前：`pm path tv.danmaku.bili`、`pm path com.bilibili.app.in` 均无输出；`pm list packages -3` 无 Bilibili 包。

### E-DYN-03 Frida server 启动与客户端连通
- 启动前 `ps -A | grep -i frida` 无进程；`/data/local/tmp/frida-server-17` 已存在，约 111 MB，`file` 为 x86-64 ELF（Android 21，NDK r29）。
- 启动命令：`adb -s 127.0.0.1:16384 shell 'nohup /data/local/tmp/frida-server-17 >/data/local/tmp/frida-env-dynamic.log 2>&1 </dev/null &'` → `started_pid=3089`；`ps -A` 可见 `root 3089 … frida-server-17`，设备 `ss` 见 `127.0.0.1:27042 LISTEN`。该进程在收尾时仍保留，供后续测试复用。
- 可用客户端：`D:\OpenCode Workspace\reverse-lab\toolchain\venv\Scripts\frida.exe --version` → `17.17.0`。Python API `enumerate_devices()` 返回设备 id `127.0.0.1:16384`、type `usb`；可枚举 80 个进程。
- 坑 1：`D:\Tools\python\Scripts\frida.exe` / `frida-ps.exe` 报 `ModuleNotFoundError: No module named 'frida_tools'`；改用 reverse-lab venv。
- 坑 2：`frida-ps -U` 在该环境静默 exit 1；用 Python API 正常。`mcp__frida-mcp__attach_to_process(3344)` 返回 `unable to find process with pid 3344`，源码 `frida_mcp/cli.py:119-123` 写死 `frida.get_local_device()`；安卓测试不要经过该 MCP 的 attach。
- `adb -s … forward tcp:27042 tcp:27042` 已建立；并非连通所必需，Frida 的 `-U`/设备枚举也能发现设备。

## 2. APK 标识、原始安装与启动画面

### E-DYN-04 样本/Manifest/安装回执
- 样本 SHA256 实算：`23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78`，大小 261,810,348 bytes，与任务给定一致；收尾复算哈希未变。
- 命令：`& 'D:\Tools\Android\build-tools\35.0.0\aapt2.exe' dump badging 'samples\Bili-v9.22.0-x1.28.7@bb_show.apk'`（完整输出 `work/dynamic/aapt2-badging.txt`）。
- 摘录：`package: name='tv.danmaku.bili' versionCode='9220300' versionName='9.22.0'`；`targetSdkVersion:'35'`；`application-label:'哔哩哔哩'`；`launchable-activity: name='tv.danmaku.bili.MainActivityV2'`。
- zip 只读清点：24803 entries，`AndroidManifest.xml` 389768 bytes，含 `classes.dex`、`classes2.dex`…`classes40.dex`，`lib/…/libbiliroamingx.so`。ABI 目录/native-code 字段被本环境占位符脱敏；设备实际解出目录为 `lib/arm64/libbiliroamingx.so`。
- 命令：`adb -s 127.0.0.1:16384 install -r 'samples\Bili-v9.22.0-x1.28.7@bb_show.apk'` → `Performing Streamed Install` / `Success: streamed 261810348 bytes` / `Success`，exit 0；证据 `work/dynamic/install.txt`。
- 原始安装 `dumpsys package tv.danmaku.bili`：`versionName=9.22.0`、`versionCode=9220300 targetSdk=35`、`firstInstallTime=2026-12-26 05:07:03`、`lastUpdateTime=2026-12-26 05:07:03`、uid 后文进程日志为 `u0_a53`，用户数据起初仅有 `cache/`、`code_cache/`，没有旧登录数据可覆盖。
- 安装后路径（旧安装）：`/data/app/~~VVMm1FCm5DRBjBGnpe-UGg==/tv.danmaku.bili-jdmjQaPlSMhiTbDQlM00bQ==/base.apk`；native 目录其下 `lib/arm64/`，安装了 shared objects；其中 `libbiliroamingx.so` 193,416 bytes。

### E-DYN-05 实际启动、日志与截图
- 启动前 `adb logcat -c`、`am force-stop tv.danmaku.bili`；宿主机 `Start-Process adb logcat -v threadtime` 重定向到 `work/dynamic/logcat-launch.txt`（启动时 pid 98544，收尾已停止）。
- `adb shell am start -W -n tv.danmaku.bili/tv.danmaku.bili.MainActivityV2` → `Status: ok / LaunchState: COLD / Activity: tv.danmaku.bili/.MainActivityV2 / TotalTime: 3053 / Complete`。应用 PID `3344`。
- 关键 logcat 摘录（emulator 本地时间 2026-12-26 05:07）：
  - `05:07:44.423 I ActivityTaskManager: START u0 {flg=0x10000000 cmp=tv.danmaku.bili/.MainActivityV2} …`
  - `05:07:44.935 I houdini : … Initialize library(version: 15.0.0.Netease_com3.0 RELEASE) … successfully.`
  - `05:07:47.445 I ActivityTaskManager: Displayed tv.danmaku.bili/.MainActivityV2 for user 0: +3s53ms`
  - `05:07:46.033 3344 3344 I BiliRoamingX: Add icon font drawable inflate delegate success`
- 唯一直接含 `BiliRoamingX` 的启动日志已保存 `work/dynamic/biliroamingx-log-hits.txt`（1 行）。
- 首屏真截图：`work/dynamic/screencap-display2-phys.png`（720×1280 PNG，162213 bytes）。画面是灰遮罩上的《哔哩漫游X》白色说明弹窗，粉字按钮 `退出` / `了解` / `了解并前往设置`；正文第 5 条显示“需要登录并且账号等级不低于4级且是大​会员才能使用”，第 6 条“设置入口：我的 -> 设置 -> 哔哩漫游X”。这是模块已执行并绘出自身 UI 的直接画面证据。
- 多屏坑：`dumpsys activity activities` 显示 `Display #2 … topResumedActivity=…tv.danmaku.bili/.MainActivityV2`；`dumpsys display` 显示 Display #2 = `mumuscreen001`，physical unique id `local:4619827767814508545`；Display #0 才是 launcher 桌面。
  - `scrcpy_start_session({serial:'127.0.0.1:16384',maxSize:720})` 返回 connected；其截图显示的是主屏桌面（`work/dynamic/scrcpy-default-display-home.jpg`，404×720），默认 `screencap` 也抓到主屏桌面（`work/dynamic/adb-default-display-home.png`，720×1280）。两张只证明“默认显示不是 Bili”，不用于判断 app 前台。
  - 正确抓图命令：`adb shell 'screencap -p -d 4619827767814508545 /sdcard/dynamic-env-dphys.png'` 再 `adb pull`。传逻辑 id `-d 2` 实测失败 `Status: -2`。后续操作 MuMu 实例0 的 UI 应显式针对 display 2（`input -d 2 …`）或另法把 Activity 起在 display 0；本队友未点击弹窗，原包停在首启页。
- scrcpy 会话已 stop；host logcat 已 stop；未留后台 adb logcat。

## 3. JNI_OnLoad、native 注册与 DEX 观察

### E-DYN-06 库映射与 ELF 导出
- `/proc/3344/maps` 保存 `work/dynamic/maps-launch.txt`；其中三行（r--p、r--p、rw-p）均指向 app `lib/arm64/libbiliroamingx.so`，起始 `4000206c0000`、后续 `4000206ed000`、`4000206f2000`。同一 maps 还见 `libart.so`、`libhoudini.so`、app `base.vdex` 等。
- 从设备拉回安装后的 so：`work/dynamic/native/libbiliroamingx.installed.so`，SHA256 `2ED1263F038450B53B1A5750C540DA84860F59BA269598F5C4F51F99A639E89C`，193,416 bytes，与静态队友 E-021 一致。
- `rabin2 -I`：ELF64 ARM aarch64 Android、clang 17.0.6 Hikari-LLVM15；`rabin2 -E` 中匹配到 `GLOBAL FUNC 17324 0x00007774 JNI_OnLoad`。静态队友完整导出表确认这是唯一导出。

### E-DYN-07 Java 反射证 native 注册已生效
- Frida Java 桥（§4）在原始进程内读取三个类的 declared native 方法，完整输出 `work/dynamic/gate-baseline.json` 的 `registered_native_methods`：
  - `kofua.rr`：4 个 native —— `a(int):String`、`b(String):String`、`c():void`、`d():void`。
  - `kofua.lb`：7 个 native —— `a(String)`、`ao(String,int,int)`、`b(String):IvParameterSpec`、`s(SortedMap):SignedQuery`、`so(SortedMap,int,int):SignedQuery`、`so(SortedMap,byte[]):SignedQuery`、`st(byte[],SortedMap,String):byte[]`。
  - `com.bilibili.nativelibrary.LibBili`：4 个 native —— `d(long,Rt):void`、`dp(boolean):byte[]`、`getCpuCount():int`、`getCpuId():int`。
- 实际调用 `Java.use('com.bilibili.nativelibrary.LibBili').getCpuCount()` 返回 `4`（`native_call_getCpuCount:{ok:true,value:'4'}`）。没有注册/绑定的 native 声明无法这样返回；这直接验证 JNI 注册副作用已发生。
- 与静态队友 `E-007/E-008` 的注册表 4/7/4、函数地址 0x2b50…0x4978 完全对应。**本队友未在 Houdini ARM64 模块入口上下断点**：Frida `Process.enumerateModules()` 只列 x86_64 的 libart/libhoudini，不列 ARM64 `libbiliroamingx.so`；直接入口 hook 未完成。因此“入口内部只做注册”引用静态反汇编+Unicorn，而非声称我步进了入口。

### E-DYN-08 模块代码静态已在 DEX；运行时没有观察独立解包 DEX
- zip 只读扫描所有 `.dex`，ASCII 标记实算：
  - `classes35.dex`：`BiliRoamingX` ×17，`Add icon font drawable inflate delegate success` ×1。
  - `classes36.dex`：`BiliRoamingX` ×2。
  - `使用说明`、`了解并前往设置` 在 DEX 字节中计数 0；静态队友已定位这些文案在 `resources.arsc`（`E-007`），不矛盾。
- Frida Java 桥枚举运行期 loaded classes：42425 个；app 主加载器为 `dalvik.system.PathClassLoader[DexPathList[[zip file "/data/app/…/base.apk"], nativeLibraryDirectories=[…/lib/arm64,…]]]`，可见一个 `PathRootClassLoader(dynamics=[], parent=该 PathClassLoader)`；枚举到的 classloaders 未出现 `InMemoryDexClassLoader` 或 DexClassLoader 指向额外 dex 文件。完整输出 `work/dynamic/frida-java-classes.json`。模块类名混淆为 `kofua.*`，不能用 `roam` 关键字筛出；这不影响其已在 base 的类加载器命名空间内可用（§5 正直接调用 `kofua.xEab`）。
- Frida `Memory.scanSync` 扫全部 `rw-` ranges：1448 ranges / 约 4236.6 MB。`BiliRoamingX` 26 命中分布在 dalvik main/non-moving、scudo 字符串区及 `base.vdex`；`使用说明` UTF-8 0 命中、`dex\n035` 0；`dex\n039` 55 个表象命中全部落在同一块 262144-byte scudo 分配。转储该块 `work/dynamic/mem-scudo-dex039-region.bin`，并在 `frida-memory-inspect.txt` 展示首个命中上下文：命中只是 ART interned 字符串等结构中的 `dex\n039\0` 字面量，后随随机/指针，不是有效 DEX header；不能当成运行时解出的 dex。
- `app_blkv/biliroaming_cache.blkv` 只是 app 启动时同批创建的 4096-byte BLKV 文件之一；未发现它与独立 DEX 的对应关系，不能当作 dex。
- **动态判定边界**：上述为启动后、rw- 已映射内存与已枚举 classloader 的阴性观察，不能数学排除 jit/其他保护页或瞬时缓冲。结合静态队友已验证 so 无 DEX/ZIP 容器、JNI_OnLoad 无 InMemoryDexClassLoader 调用路径，结论应为：模块 Java 代码静态编入 APK DEX，运行期不靠额外解出 DEX 来显示 UI；动态证据与该结论一致。

## 4. Frida Java 桥可用调用方式（Frida 17）

### E-DYN-09 可复用工具链与最小命令
- 直接用纯 Python `frida` 脚本时 `Java` 未定义；MCP 不适用（§1）。已有同机依赖（只读复用，不改其他项目）：
  - `D:\Tools\nodejs\node.exe` v24.19.0，`frida-compile` 位于 `D:\DSH Workspace\chat\member-demo-vip\frida\agent\node_modules\frida-compile\dist\cli.js`（19.1.0）。
  - `frida-java-bridge` 位于 `D:\DSH Workspace\chat\member-demo-vip\frida\agent\node_modules\frida-java-bridge`（7.0.13，ESM）。
- 最小 agent 入口写法（本报告实际使用 `work/dynamic/frida_gate_entry.js`，编译产物 `frida_gate_bundle.js` 约 763 KB）：

```javascript
'use strict';
var m = require('../../../chat/member-demo-vip/frida/agent/node_modules/frida-java-bridge');
globalThis.Java = m.default || m;
rpc.exports = {
  baseline: function () {
    var out = {};
    Java.performNow(function () {
      out.Xxo = String(Java.use('kofua.xEab').Xxo());
      out.cpu = Java.use('com.bilibili.nativelibrary.LibBili').getCpuCount();
    });
    return out;
  }
};
```

- 编译（在项目根执行；实际已运行）：

```powershell
& 'D:\Tools\nodejs\node.exe' 'D:\DSH Workspace\chat\member-demo-vip\frida\agent\node_modules\frida-compile\dist\cli.js' -o 'work\dynamic\frida_gate_bundle.js' 'work\dynamic\frida_gate_entry.js'
$py = 'D:\OpenCode Workspace\reverse-lab\toolchain\venv\Scripts\python.exe'
$pidNow = [int]((& 'D:\Tools\platform-tools\adb.exe' -s 127.0.0.1:16384 shell pidof tv.danmaku.bili).Trim())
& $py 'work\dynamic\frida_rpc.py' $pidNow 'work\dynamic\frida_gate_bundle.js' baseline 'work\dynamic\gate-baseline.json'
```

- `frida_rpc.py` 核心：`dev=frida.get_device_manager().get_device('127.0.0.1:16384'); sess=dev.attach(pid); script=sess.create_script(open(bundle).read()); script.load(); result=getattr(script.exports_sync,call)(); sess.detach()`。每次 attach 是独立会话；脚本 detach 后其内存钩子消失。
- Java 桥可用 API 实测：`Java.performNow`、`Java.use`、`Java.choose('kofua.nNob',{onMatch,onComplete})`、`enumerateLoadedClassesSync`、`enumerateClassLoadersSync`、通过 `Class.getDeclaredField/setAccessible/get/set` 反射读写。Frida 对同名的字段和方法（`nNob.BN`/`jAJ`/`vuD` 等）在实例上优先暴露为方法函数，读字段用 Java 反射，不能 `inst.BN.value`。

## 5. 原包门禁基线、Frida 临时放行实验

### E-DYN-10 原始干净安装基线（原包，无补丁）
- 证据 `work/dynamic/gate-baseline.json`（最终成功版，含 native 注册）；第一次原包干净探测 `work/dynamic/gate-baseline.txt` 同值。
- `kofua.xEab`：`BN()` 返回 `false`；`Xxo()` 返回 `false`；`FWH()` 返回 null 对象（反射 `FWH` 静态布尔字段为 `false`，静态 `NNp` 缓存字段为 null）；`uckb()` 返回 `0`（无 uid）；`NNp()` 返回空串；`AFdb(0)` 返回 null。与静态 `E-006`“无本地账号模型→BN=false”一致。
- `Java.choose('kofua.nNob')` 枚举 272 个活跃实例；反射读 `BN`(key)、`NNp`(实际值)、`jAJ`(默认值)、`vuD`(依赖)，并调用 final `BN()` getter：**实际值 ≠ 默认值的实例数 0**。
- 代表项（均 actual=default=getter）：`debug=false`、`show_hint_new=false`、`trial_vip_quality=false`（parentKey=null）、`allow_download=false`（parentKey=`main_func`）。全部 272 条在 JSON `instances`。
- 因是干净安装、无账号无用户设置，此时即使打开门禁，纯 getter 也可能仍返回相同默认值；所以必须有下面的非默认实际值实验，才能验证门禁因果。

### E-DYN-11 临时内存修改+hook：两种绕过均改变 getter（原包，不写补丁）
- 证据 `work/dynamic/gate-hook-experiment.json`。`gateExperiment` 仅使用 Frida Java 反射与 `implementation` 临时改行为；未改磁盘 shared_prefs（实验当时的操作只有 `Field.set(NNp)` 与覆盖方法返回），未改 APK/DEX。目标：`Java.use('kofua.jnjb').VDkb.value`，即 `trial_vip_quality`，实际/默认/父依赖见上。

| 步骤（进程内即时读取） | actual `NNp` | default `jAJ` | getter `target.BN()` | `xEab.Xxo()` |
|---|---:|---:|---:|---:|
| baseline_clean | false | false | false | false |
| 仅将运行期 actual 置 `Boolean.TRUE`，门禁仍关 | **true** | false | **false** | false |
| 临时 hook `nNob.BN`：保留父依赖检查，去掉 `Xxo()` 条件，依赖通过即返回 `NNp` | true | false | **true** | **false** |
| 恢复 `nNob.BN` 后，临时 hook `xEab.Xxo()` 恒返回 true（原 `nNob.BN` 未hook） | true | false | **true** | **true** |

- 撤销输出（同一 JSON）：`restore_nNob_method:"false"`、`restore_Xxo:"false"`、`after_restore:"false"`、`after_restore_Xxo:"false"`。说明 detach 前已恢复方法并恢复字段。
- 动态结论：`xEab.Xxo()` 是实际可用的单点放行开关；`nNob.BN()` 的分支确实是“实际值 vs 默认值”的因果闸，去掉该层后即使 Xxo 仍 false 也返回实际值。对应 Lead 的静态候选方向；**本队友未安装或验证 gateoff APK 字节**。
- 与静态补丁的细微差别：我们为演示“闸”的语义，将 `nNob.BN` 临时实现成保留父依赖、依赖通过返回 `NNp`；对目标 `trial_vip_quality`（无父依赖）等价于去掉 Xxo 条件。`Xxo()` 恒 true 是另一个更广的单点实验。

### 实验副作用与旧安装/新安装状态（交接必读）
- 第一次成功实验后脚本正常 detach，原进程 3344 的 after_restore 为 false/false。随后（local 05:23:30）logcat 显示 `ActivityManager: Killing 3344 … stop tv.danmaku.bili due to from pid 46396`，外部已有 force-stop/接管动作。
- 由于进程 pid 变化，我在 local 05:24:21 对当时旧安装的新 pid 46725 重跑只读 baseline，读到 `trial_vip_quality.actual=true/default=false/getter=false`，`with_nondefault_actual=1`。该结果保留在 `work/dynamic/gate-probe-after-experiment-old-install.json`（**不是干净基线**）。它提示我们的字段改写/放行 hook 可能被 app 写回（或同时存在外部操作），确切机制未做进一步确认；不对新安装做推断。
- local 05:24:32 再次只读检查发现旧安装已被外部卸载并重装：包路径变为 `/data/app/~~rYauuTJDZa2GnkzddqHe_Q==/tv.danmaku.bili-Wx0w8Dmc8LC7gB3fme34Bw==/base.apk`，`firstInstallTime=05:24:32`，uid `u0_a63`，`/data/data/tv.danmaku.bili/shared_prefs` 为空；另见 `Killing 46441 … due to from pid 46688`、`Killing 46725 … due to from pid 46944`。这不是本队友命令；本队友没有在新安装上再 attach、改值或启动，当前新包版本/签名的实际内容由 Lead 验收。原 uid53 安装连同测试写入的旧数据已被外部重装清除。
- 若后续用 Frida 做会改实际值的实验，建议先备份该 app 的 SharedPreferences/只读配置，或只用不持久化字段的 hook，实验后核对是否写回并必要时清数据重装。

## 6. 产物索引（均在 `work/dynamic/`）

- 设备/环境：`device-before.txt`、`packages-before.txt`、`frida-before.txt`、`install.txt`、`aapt2-badging.txt`。
- 启动：`logcat-launch.txt`、`biliroamingx-log-hits.txt`、`maps-launch.txt`、`frida-runtime-probe.json`、`frida-java-classes.json`。
- 画面：`screencap-display2-phys.png`（真实 app 首屏）；`scrcpy-default-display-home.jpg`、`adb-default-display-home.png`（默认显示≠app，多屏证据）。
- native：`native/libbiliroamingx.installed.so`；内存检查 `frida-memory-scan.json/.txt`、`frida-memory-inspect.txt`、`mem-biliroamingx-tag-context.bin`、`mem-dex039-hit-context.bin`、`mem-scudo-dex039-region.bin`。
- Frida 桥：`frida_agent_entry.js`→`frida_agent_bundle.js`（初版类枚举）；`frida_gate_entry.js`→`frida_gate_bundle.js`（gate baseline+experiment）；`frida_rpc.py`、`frida_bundle_probe.py`、`frida_env_probe.py`。
- 门禁：`gate-baseline.json`（原包干净基线+native注册）、`gate-baseline.txt`、`gate-hook-experiment.json`（成功实验，权威源）；`gate-probe-after-experiment-old-install.json` 仅作副作用记录。`gate-original-withpref*.json` 不是本队友生成，未纳入结论。

## 7. 未验证事项与最小外部条件

1. **gateoff APK 未由本队友安装/测试**：Lead 已接手。本队友交付的是原包动态基线、Java 桥及临时 hook 因果证据；新补丁的字节、校验、重签与 UI 由 Lead 验证。
2. **无真实账号登录**：原包干净安装 `uid=0` 无账号；只观察到首启说明弹窗，未点按钮，未访问真实设置列表/播放页。要验真实正向资格，需要用户自愿在模拟器登录的 Bilibili 账号同时满足等级≥4 且当前为大会员（vip.type/status ∈ 允许集合，静态 E-003）；要验边界区分需额外登录不满足其中一项的账号（无登录已验=false；普通未大会员或等级不足未验）。无需用户提供密码给文档；可让用户在模拟器自行输入。
3. **root/Frida server 已具备，不需用户额外提供**：但 Frida 17 自动化测试必须使用已编译 Java bridge bundle；新会话/新进程 pid 需重新取。若重启模拟器，需按 mumu SOP 重连，并按需重启 frida-server。
4. **真实网络/后端行为未验**：未测试真实视频清晰度、下载、接口签名/TLS快照或任何会员服务器鉴权；本地门禁只控制客户端资料资格判断，不等同服务器鉴权（静态 F-001~F-003）。需要有效登录态、模拟器外网可达及有意愿的网络抓取样例/测试对象。
5. **多屏 UI 自动化未完成**：本队友只抓图未点击。后续若用 adb，使用 `input -d 2` 并先 `uiautomator`/布局定位；scrcpy 当前工具默认画面落在 display0 时不要凭坐标盲点。实例1（Android 12）未检查，可能存有历史数据，不应未经确认把它当干净环境。
6. **JNI_OnLoad 入口直接动态跟踪未完成**；动态已证 native 注册生效和库已映射，入口行为/无 DEX 容器由静态队友证据支撑。内存扫描阴性不等于完整证明。

## 8. 证据编号速查

| Evidence | 内容 | 关键工件/命令 |
|---|---|---|
| E-DYN-01 | MuMu 实例初始未启，实例0启动成功 | `MuMuManager info -v all` / `control launch -v 0` |
| E-DYN-02 | A15 x86_64、KernelSU root、干净无 Bili | `device-before.txt`、`packages-before.txt` |
| E-DYN-03 | frida-server 启动、client 连通、MCP局限 | `frida-before.txt`、`frida_env_probe.py` |
| E-DYN-04 | APK 哈希/包名/版本/安装结果 | `aapt2-badging.txt`、`install.txt` |
| E-DYN-05 | 冷启动、Display2、欢迎弹窗、日志 | `logcat-launch.txt`、`screencap-display2-phys.png` |
| E-DYN-06 | so 映射、拉回哈希、JNI_OnLoad 导出 | `maps-launch.txt`、`native/libbiliroamingx.installed.so` |
| E-DYN-07 | 4/7/4 native声明，getCpuCount返回4 | `gate-baseline.json` |
| E-DYN-08 | DEX 标记在 classes35/36；运行时无额外 DEX loader；内存扫描阴性 | `frida-java-classes.json`、`frida-memory-inspect.txt` |
| E-DYN-09 | Frida17 Java桥 bundle 可编译可用 | `frida_gate_entry.js`、`frida_gate_bundle.js`、`frida_rpc.py` |
| E-DYN-10 | 原包 BN/Xxo/FWH/uid=无资格，272实例全默认 | `gate-baseline.json` |
| E-DYN-11 | actual=true仅改动；hook nNob或Xxo均使getter true；恢复false | `gate-hook-experiment.json` |

—— env-dynamic，seal K7X9-F3