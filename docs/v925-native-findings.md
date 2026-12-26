# v9.25.0 / x1.28.8 libbiliroamingx.so 原生完整性与退出路径调查

范围：只读分析样本 APK（samples/Bili-v9.25.0-x1.28.8@bb_show.apk）解出的 lib/biliroamingx/libbiliroamingx.so（193208 字节，SHA256 f982628fbd24bf8ad2077a41751b32bf4ec1f7cfd1863e6912281d9cb4bdabde）+ 只读对比 9.22 旧 so（work/static-dex/libbiliroamingx.so，193416 字节）+ 读已解 smali（work/v925/smali36/37/41）+ 读现有日志（work/v925/logs/）。未修改设备、未改现有候选/样本。

工件：work/v925/native-investigation/
- libbiliroamingx.so（从新 APK 解出）；01-info.txt 02-sections.txt 03-imports.txt 04-exports.txt 10-r2-afl.txt
- 12-func-diff.txt, 20-decrypted-v925.json/.txt, 21-string-diff.txt, 22-relro-rels.txt, 30~36 等
- apk_cert_hash.py → APK v2/v3 签名块证书哈希
- 40-e96c.asm → fcn.0000e96c（29.7KB）完整反汇编（7686 行）
- bl_callmap.py / find_adrp_refs.py / scan_literals.py / emu_38a0.py / verify_patch_bytes.py / check_patch_encoding.py

======================================================================
一、结论摘要 (F)
======================================================================

F-101 (validated, 静态+仿真): 9.25 so 与 9.22 so 结构同构，没有发现新增的独立退出/自毁代码。
  - 新 so 193208 B（旧 193416 B），同样 Hikari-LLVM15 编译，导出仅 JNI_OnLoad(0x7724, 17420 B)。
  - 导入表与旧完全相同（62 个，无 exit/_exit/exit_group/kill/pthread_exit）。
  - r2 函数：新 349（旧 338），按 (size,hash) 一致的函数体 112；其余差异来自整体前移 0x110 与 Hikari 字符串块抖动。
  - 全量函数仿真解密：新 so 240 条 distinct 明文、旧 261 条；新独有 8 条、旧独有 29 条，均为噪声短串或 Dobby 日志换行差异，无新增检测词。
  - 与 lead 的 A/B 一致：触发点与签名相关，与 trial 业务补丁无关。

F-102 (validated, 静态): so 本身没有 exit(0)/_exit/exit_group 路径。
  - 导入 62 个符号中没有 exit/_exit/exit_group/kill/tgkill/pthread_exit（只有 pthread_create/once/mutex/cond/key 族）。
  - 唯一用到 syscall 的位置：fcn.00023c28（0x23c38 mov w0,0xb2; 0x23c3c bl syscall）→ w0=0xb2=178=aarch64 gettid。不是退出系统调用（exit_group=231/0xE7，exit=93/0x5D）。
  - pthread_create 仅一处 0xe8e0（在 fcn.0000de04 签名主入口内），用于 Environment worker。
  - abort 多处（fcn.0x26b0 等）是 libc++/Dobby 断言类，不会产生 Zygote exited cleanly(0)。
  ⇒ clean exit(0) 是别处（Java System.exit(0) / 其他组件）触发；so 只能通过“返回值/回调”把校验失败结果交给上层。

F-103 (validated, 强证据): so 内存在对 APK 签名证书的 native 自校验，硬编码期望值正是原签证书 MD5。
  新 so fcn.0xe96c（由 0xe964 prologue 起）：
  1) 0x14370 mov w9,0x871a; 0x14378 movk w9,0x7109,lsl16 → w9=0x7109871a（APK Signature Scheme v2 block ID）
     后面接 4-byte 长度前缀的解析循环（0x14384..0x14454）→ native 解析 APK Signing Block v2。
  2) 0x144b0..0x1453c: 把解析出来的证书摘要字符串与 0x34660 处常量做等值比较
     raw: 0x144c4 adr x1,0x34660 ; bl fcn.000290cc ... 0x144fc b.ne 0x14550 ; ... 0x1453c b 0x14558
  3) 0x14550: mov w20,wzr; b 0x14634    ← 不相等（重签/其他证书）→ w20=0，直接跳出
     0x14558: 相等 → FindClass("app.revanced.bilibili.utils.Utils") (0x34760) → GetStaticMethodID(..., "c", sig@0x3486c) → CallStaticBooleanMethod → w20
     0x14658: tbnz w20,0,0x146b8        ← w20==1 才跳过失败处理块 0x1465c..0x146b4
  4) 常量 0x34660 在明文仿真中为 "d6cd98a96eee91706e8689ddffb9bf68"。
  独立验算（apk_cert_hash.py，自写 APK Signing Block v2 解析）：
    原 APK v2 signer0 证书 DER: len 692, der[:16]=308202b030820198a00302010202086b
    MD5  = d6cd98a96eee91706e8689ddffb9bf68  ← 与 native 常量完全相同
    SHA1 = 9760c9eb19eee29425cbc39522b4f482759c1158
    SHA256 = 4ac19c0edb79427fa4f31b71dc32f362336e6f5e56b1fdfcde639b30176a7f08（= lead 给的原签证书 SHA256 4ac19c0e…7f08）
  ⇒ 期望值 = 原签 BiliRoamingX 证书。重签之后 MD5 变 → 比较不等 → 0x14550 → w20=0 → 0x14658 不进跳过分支 → 走失败处理 → 后续按 w20 决定结果。
  ⇒ 这正解释了为什么 full 候选把 Utils.c 恒 true 仍然 clean exit：native 在调用 Utils.c 之前先比对了证书 MD5，重签导致 native 根本不走 Utils.c 路径，直接走失败分支。
  失败分支 0x1465c..0x146b4 的精确语义没有人工翻译完（有 fcn.00018ae4 / strchr(':') / 两次经函数指针的调用，w0=0x65/0x5e）。后续 w20 被谁消费、如何变成 exit(0) 的最后一跳未在 so 里找到（见 F-102）。

F-104 (validated): Utils.c 是 native 经 JNI 调用的（不是 Java 调用的），并且还有其他 Utils 方法被 JNI 使用。
  - 在全部已解 smali（36/37/41）中 grep Utils;->c()Z = 0 处（没有 Java 直接调用）。
  - 原版日志（orig-afteragree.txt 05:10:03.752）栈证明原版运行中确实调用 Utils.c：
      at kofua.VPhb.dMP(:241) / at app.revanced.bilibili.utils.Utils.c(:33)
      （"Caught a exception encoding the public key: kofua.vvkb: ..."）
    候选日志 after-first-exit.txt 中无任何 vvkb/Utils.c 行（候选没走到这条路径，与 F-103 一致）。
  - e96c 在 0x145a0 用 GetStaticMethodID（env vtable+0x388）查 "c"（0x34874）
  - native 还会调 Utils.getVersionName / getPackageName（fcn.000051ac / 0x5190 的 dp() 路径，字符串 0x329cc/0x32960），以及 Toasts.show(String,int,int)（e96c, 0x33f0c/0x34570）。所以 Utils 类不是只有 c() 一个 JNI 入口；只把 c() 恒 true 不改变这些。

F-105 (candidate, 逻辑推断): so 不直接调 Utils.muo / System.exit。
  - 新 so 全部 240 条解密明文里没有 muo/restart/exit/System.exit/killProcess/java/lang/System 字样（只有 dalvik/system/* 的 classloader 字符串）。
  - Java 层 kofua 内 System.exit 只有两处：kofua/DDF.onClick 的 pswitch_3（菜单点击）与 Utils.muo() 内部；Utils.muo 的调用者只有 kofua/CIab.Rxi pswitch_5（设置项点击）和 DDF（菜单）。kofua 内无 killProcess/Runtime.exit/halt/Os.exit。
  - 因此 lead 的 native 验签失败后调 Java Utils.muo() 猜测目前没有静态支持（native 连 muo 字符串都没有）。更可能是别的 Java 代码接收到 native 结果后 System.exit(0)，或另一个 native 库/B站自有校验触发；需要进一步在 Java 层找 谁在失败分支调用 exit。
  - 最直接的可验证测试：先做 F-106 的 native 补丁（让 e96c 视同通过），看 exit 是否消失。若消失 → 走通了检测链；若仍 exit → 退出点另有其处。

F-106 建议的最小 native 补丁（candidate，未实机执行；字节已用 capstone 验证解码）

  方式 A（最省事）：0x14550 处把 不相等→w20=0 改成 w20=1
    文件偏移 = vaddr（该 so 首段 paddr==vaddr，.text 0x2080 起）
    旧 4 字节: F4 03 1F 2A   (mov w20, wzr)
    新 4 字节: 34 00 80 52   (mov w20, #1)
    效果：证书 MD5 不等 → 0x14550 → w20=1 → 0x14658 tbnz w20,0 → 跳 0x146b8（视同通过），不再进入失败处理块。
    注意：这条会跳过 Utils.c 的 JNI 调用（w20 直为 1），无需依赖 Utils.c 的 Java 修改；但仍建议保留 lead 的 Utils.c 恒 true 作为防御（相等分支会调用它）。

  方式 B：0x14658 把条件跳转改成无条件
    旧 4 字节: 14 03 00 37   (tbnz w20,#0,0x146b8)
    新 4 字节: 18 00 00 14   (b 0x146b8)
    效果：无论 w20 如何（包括 md5 不等走到 0x14550 的 w20=0）都走 通过 路径。

  方式 C（不改分支、改期望值）：把自己的重签证书 MD5 写进预期值。
    预期串 "d6cd98a96eee91706e8689ddffb9bf68" 位于 .data 的 Hikari 加密缓冲区（e964 prologue 解密后才可读），不能直接明文替换；需要定位密文并逐字节 XOR 原 key（或运行时改内存）。不如 A/B 简单。

  应用步骤（离线，不碰设备）：
    1) 复制候选 apk 的 lib/biliroamingx/libbiliroamingx.so 到临时目录；按 A 或 B 改 4 字节（python：d=bytearray(open(...,'rb').read()); d[0x14550:0x14554]=bytes.fromhex('34008052')）。
    2) 重打包替换该 .so 项（保持 STORED/对齐；zipalign；重签）。lead 的 pack 脚本需适配替换 lib（不是 dex）。
    3) 装到测试设备验证：是否仍出现 "Installed Bilinet TLS success-wait hook" 后 ~4s 的 Zygote exited cleanly(0)。
  验证脚本：work/v925/native-investigation/check_patch_encoding.py 已确认上述两条新指令 capstone 解码为 "mov w20, #1" / "b #0x146b8"。

F-107 (validated, 旁证): Bilinet TLS hook 与 integrity 无关，只是 player 相关 hook：
  - kofua/rr.c()V 的 native 体（table1 fn=0x38a0，注意 r2 afl 未识别它）仿真解密出:
      0x32450 'Failed to hook player GetMaxPlayRate' / 0x324a0 'BiliRoamingXNative' / 0x324c4 'GetMaxPlayRate' / 0x32500 'GetAICenterOutput'
    → rr.c = hook player GetMaxPlayRate / GetAICenterOutput（Dobby 符号扫描 dl_iterate_phdr/dlsym）。
  - kofua/rr.d()V（fn=0x3828）→ dl_iterate_phdr(callback 0x16424) → 安装 TLS success-wait hook，打印 "Installed Bilinet TLS success-wait hook"（0x34930）。日志里该行出现只说明 rr.d 成功跑了，不代表校验通过。
  ⇒ clean exit 与该日志 先后紧跟 只是时序（都在启动流程内），不是因果。

F-108 (validated): JNI 注册表（v9.25 so 地址）
  table1 @0x2d978 → kofua/rr: a(I)String→0x2b50, b(String)String→0x3744, c()V→0x38a0, d()V→0x3828
  table2 @0x2d9d8 → com.bilibili.nativelibrary.LibBili: getCpuId→0x41d0, getCpuCount→0x41d4, dp(Z)[B→0x5190, d(JRt)V→0x76e0
  table3 @0x2da38 → kofua/lb: a→0x41e8, ao→0x41f4, s→0x4200, so→0x4204, so→0x4208, b→0x420c, st→0x4930
  与旧版一一对应（仅地址偏移）。

======================================================================
二、证据（E，关键摘录）
======================================================================

E-101 新 so 指纹：Size 193208, SHA256 f982628fbd24bf8ad2077a41751b32bf4ec1f7cfd1863e6912281d9cb4bdabde（python zipfile 解包 + hashlib）。.comment 同为 Hikari-LLVM15 @91ca319f clang 17.0.6，NDK r26d。
  复现：python -c "import zipfile,hashlib; z=zipfile.ZipFile(r'samples/Bili-v9.25.0-x1.28.8@bb_show.apk'); d=z.read([n for n in z.namelist() if 'libbiliroamingx' in n][0]); open('work/v925/native-investigation/libbiliroamingx.so','wb').write(d); print(len(d),hashlib.sha256(d).hexdigest())"

E-102 新旧对比：
  python work/v925/native-investigation/diff_funcs.py → 12-func-diff.txt：old funcs 338 / new 349, identical bodies 112
  python work/v925/native-investigation/compare_strings.py → 21-string-diff.txt：old distinct 261 / new 240; NEW only 8 条全为噪声，OLD only 29 条为噪声 + Dobby 日志换行差异
  导入 diff 空：Compare-Object 旧/新 rabin2 -i 无输出。

E-103 退出相关导入为空：rabin2 -i 新 so 无 exit/_exit/exit_group/kill/pthread_exit；只有 abort（fcn.0x26b0 等 15+ 处）。
  r2 xrefs（30-xrefs-imports.txt）：syscall 仅 fcn.00023c28 0x23c3c；pthread_create 仅 fcn.0000de04 0xe8e0；dlopen/dlsym 仅 fcn.00003df8 0x3e94/0x3ea4。
  31-syscall-dlopen-pthread.txt: 0x23c38 mov w0,0xb2 ; bl syscall → gettid。

E-104 e96c 的 APK 签名证书校验（详见 F-103、40-e96c.asm）：
  行 5858/5860: 0x14370 mov w9,0x871a ; 0x14378 movk w9,0x7109,lsl16
  行 5998: 0x1455c adr x0,0x34760 ("app.revanced.bilibili.utils.Utils")
  行 6010+: 0x145a0 ldr x8,[x8,0x388]（GetStaticMethodID）
             0x14590 adr x2,0x34874 ("c") ; 0x14598 adr x3,0x3486c (sig)
             0x145ac mov x20,x0 ; 0x145b0.. bl fcn.00016170 ; 0x145c8.. bl fcn.00018554
             0x145f8 tst w20,0xff ; cset w20,ne
  行 6048: 0x144c4 adr x1,0x34660 ; bl fcn.000290cc
  行 6050+: 0x144d0..0x1453c 逐字节比较串；0x144fc b.ne 0x14550；0x14528 b.ne 0x14550
  行 6054: 0x14550 mov w20, wzr ; 0x14554 b 0x14634
  行 6085: 0x14658 tbnz w20,#0,0x146b8  (之后 0x1465c..0x146b4 为失败/告警块)

E-105 原 APK 证书哈希 <=> native 常量（apk_cert_hash.py 输出）：
  eocd 0xf721515 cd_off 0xf582000 ; block 4096 bytes ; pairs 0x7109871a(1350) / 0xf05368c0(1350) / 0x42726577(1328)
  block 0x7109871a signer 0 certlen 692 md5 d6cd98a96eee91706e8689ddffb9bf68 sha256 4ac19c0edb79427fa4f31b71dc32f362336e6f5e56b1fdfcde639b30176a7f08
  block 0xf05368c0 同一证书同一 md5。
  native 明文（20-decrypted-v925.json, e96c）0x34660 = 'd6cd98a96eee91706e8689ddffb9bf68' 完全一致。

E-106 日志对照（work/v925/logs/）：
  after-first-exit.txt: 05:06:26.104 58948 59022 I BiliRoamingXNative: Installed Bilinet TLS success-wait hook → 05:06:29.175 679 I Zygote: Process 58948 exited cleanly (0)（约 3.07s；pid 58948 05:05:31.698 出生 → 存活 57.5s）。无 FATAL/signal。
  orig-afteragree.txt: 05:10:03.752 & 05:10:05.734 60230 60781 System.out/err: "Caught a exception encoding the public key: kofua.vvkb: kofua.trvb is not annotated with kofua.iIg" … 栈 at kofua.VPhb.dMP(:241) → at app.revanced.bilibili.utils.Utils.c(:33)。
  after-first-exit.txt 无 vvkb/Utils.c 行。
  orig-afteragree.txt 05:10:05.676 "Installed Bilinet TLS success-wait hook" 后原版继续运行（60230 仍活）。

E-107 Java 侧 exit 调用点（smali grep，smali36/37/41）：
  Ljava/lang/System;->exit(I)V：Utils.smali:974(Utils.muo 内)、kofua/DDF.smali:99(pswitch_3)、blcrash、bugly、CloudCrashHandler、IjkMediaPlayerService.smali:318 等
  Landroid/os/Process;->killProcess(I)V：fe80、blcrash、bugly、CloudCrashHandler、UpdateApk；kofua 无
  Landroid/system/Os;->：只有 ZOZ.getpid 与 BiliDocumentsProvider 文件操作；无 Os.exit
  Utils.muo 调用者：kofua/CIab.smali:181 (Rxi pswitch_5 设置项)、kofua/DDF.smali:119/126 (菜单)
  Utils.c()Z 直接调用者：0 处（已解 smali）
  kofua/rr.c()V 调用者：uFlb.smali:1873 (kXK)；rr.d()V 调用者：Gqnb.smali:880 (iaz)

E-108 rr.c 解密串（emu_38a0.py；r2 afl 漏了 0x38a0，因为它是 table1 fn 0x38a0，不在 afl 列表里，用 Unicorn 单跑）：
  0x32450 'Failed to hook player GetMaxPlayRate' ; 0x324a0 'BiliRoamingXNative' ; 0x324c4 'GetMaxPlayRate' ; 0x32500 'GetAICenterOutput'
  （rr.c 的 0x3df0 起即 fcn.00003df0：dl_iterate_phdr → dlopen/dlsym 扫描器。rr.d 0x3828 → dl_iterate_phdr callback 0x16424 → 0x1642c TLS hook。）

E-109 关键字节（check_patch_encoding.py）：
  orig @0x14550 f4031f2a = mov w20,wzr ; @0x14658 14030037 = tbnz w20,#0,0x146b8
  candidate A @0x14550 34008052 = mov w20,#1
  candidate B @0x14658 18000014 = b 0x146b8

======================================================================
三、阻碍与下一步
======================================================================
- 尚未闭环：0x14658 失败后 w20=0 被谁消费、如何走到 exit(0)。so 内无 exit 系统调用；疑似 Java 层（或 B 站其他 native 库）依据结果调用 System.exit(0)。需要（不能 Frida spawn 重签包，会 SIGSEGV）：
  * 先做 native 补丁 A/B 的重签包 A/B 实验（这是最直接验证）。
  * 若仍退出：在 Java 层找 System.exit(0)/muo() 的实际触发（例如对比原版 vs 候选在退出前的 thread dump：adb shell kill -3 <pid> 会在 /data/anr 捕到主线程栈）。
- 未能静态定位：e96c 的调用者（无 bl/b/adrp+add/reloc 直接引用；可能经 Hikari 控制流间接跳转），以及 0x1465c 失败块里两次函数指针调用（w0=0x65/0x5e）的真实函数。
