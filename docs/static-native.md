# libbiliroamingx.so 静态/仿真逆向（native 层）

负责人：native-re；范围：仅样本 APK 内的 `lib/arm64-v8a/libbiliroamingx.so`（已解出到 `work/apk/lib/arm64-v8a/libbiliroamingx.so`）。
方法：rabin2 6.2.0 侦察 + radare2 6.2.0 局部反汇编 + Unicorn 2.1.4 对 Hikari 字符串解密块做仿真执行（未使用真机、未执行样本函数逻辑、未修改样本）。IDA 无头打开后自动分析 >5 分钟仍 `analysis_running=true`（Hikari 平坦化大函数），已 `close_idb`，之后全部用 r2+Unicorn 完成。

## 0. 样本指纹

- APK：`samples/Bili-v9.22.0-x1.28.7@bb_show.apk`，SHA256 `23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78`（与 lead 给的一致，E-021）。
- 解出的 so：大小 193416 字节，SHA256 `2ED1263F038450B53B1A5750C540DA84860F59BA269598F5C4F51F99A639E89C`（注意：这是 so 文件自身的 hash，与 APK hash 不同）。

工具路径：`D:\OpenCode Workspace\reverse-lab\toolchain\radare2\radare2-6.2.0-w64\bin\{rabin2,radare2}.exe`；Python 3.12.10 + capstone 5.0.9 + pyelftools 0.33 + unicorn 2.1.4（`pip install unicorn` 本机安装）。

## 1. 证据（E）

### E-001 ELF 头/编译器
- location: `libbiliroamingx.so` ELF header / `.comment`
- repro_command: `rabin2.exe -I work/apk/lib/arm64-v8a/libbiliroamingx.so`；`.comment` 用 Python 读 paddr 0x2eb18
- raw_excerpt:
```
arch arm / bits 64 / bintype elf / machine ARM aarch64 / os android / stripped true
canary false / nx true / pic true / relro full
compiler clang version 17.0.6 (https://github.com/61bcdefg/Hikari-LLVM15.git 91ca319fddc7291cbf2e02e3c2be62d8f0f2fc60)
.comment: ... Android (11349228, +pgo, +bolt, +lto, -mlgo, based on r487747e) clang 17.0.2 ... Linker: LLD 17.0.6
.note.android.ident: Android / r26d / 11579264 (NDK r26d)
```

### E-002 节/导入/导出
- location: dynsym/dynstr/rela；`rabin2 -S/-i/-E`
- repro_command: `rabin2.exe -S ...`; `rabin2.exe -i ...`; `rabin2.exe -E ...`（结果在 `work/static-native/02-sections.txt`、`03-imports.txt`、`04-exports.txt`）
- raw_excerpt:
```
.text  paddr 0x2080  vaddr 0x2080 size 0x27610  r-x
.rodata 0x1d60 size 0x70 ; .data.rel.ro paddr 0x29a80 vaddr 0x2da80 size 0x4b8 ; .data paddr 0x2a350 vaddr 0x32350 size 0x47c8 ; .bss vaddr 0x36b20 size 0x408
exports: nth 63 paddr 0x7774 vaddr 0x7774 GLOBAL FUNC size 17324 JNI_OnLoad   (唯一导出)
imports(62): __android_log_print, dlopen, dlsym, dlclose, dl_iterate_phdr, syscall, mmap, mprotect, getauxval,
  __system_property_get, sysconf, pthread_create, pthread_once, pthread_mutex_*, malloc/calloc/realloc, memcpy/memmove/memset/memcmp,
  vfprintf/vasprintf/syslog/openlog/android_set_abort_message, abort, time, clock_gettime, usleep, strtol, atoi, strlen, strcmp ...
```

### E-003 上游开源版 native 对照
- location: `reference/open-upstream/integrations/app/src/main/jni/biliroamingx.cc`、`CMakeLists.txt`、`ApplicationDelegate.java:77`
- repro_command: `Get-Content reference/open-upstream/integrations/app/src/main/jni/biliroamingx.cc -Raw`
- raw_excerpt:
```cpp
JNIEXPORT JNICALL extern "C" jint JNI_OnLoad(JavaVM *vm, void *) {
  ... vm->GetEnv((void **)&env, JNI_VERSION_1_6) ...
  if (DobbyHook((void *)exit, (dobby_dummy_func_t)fake_exit, nullptr) == RS_SUCCESS) LOGD(...);
  return JNI_VERSION_1_6; }
```
开源版（HEAD ae58109，2024-09-24）该 so 只做一件事：DobbyHook(exit → fake_exit，pthread_exit)。样本中的 so 已不是这个结构。

### E-004 .init_array / .fini_array 构造器
- location: `paddr 0x29f48`（`.init_array`，vaddr 0x2df48）经 `.rela.dyn` 的 R_AARCH64_RELATIVE(1027) 重定位填充
- repro_command: 见 `work/static-native` 下的 python 解析（`python -c` 读 0xd08 处 0xa98 字节 rela.dyn 输出 re_addend）
- raw_excerpt:
```
fini_array: 0x2098, 0x2080
init_array: 0x2114, 0x25e4, 0xbb20, 0xd2a0, 0xd510
```

### E-005 Hikari 字符串解密（JNI_OnLoad 入口）
- location: `vaddr 0x7774..0xb69c`（JNI_OnLoad 前半）
- repro_command: `radare2.exe -e scr.color=0 -q -c "aaa; s 0x7774; pd 90" <so>`（完整输出 `work/static-native/11-JNI_OnLoad.asm`，共 4391 行）
- raw_excerpt:
```
0x00007774  fd7bbaa9   stp x29, x30, [sp, #-0x60]!
0x00007778  a2850094   bl fcn.00028e00            ; save x19-x28 trampoline
0x00007784  c9a41710   adr x9, 0x36c1c            ; guard flag in .bss
0x00007788  28fddf88   ldar w8, [x9]
0x0000778c  a8f80135   cbnz w8, 0xb6a0           ; already decrypted -> jump to logic
0x00007794  8bfa1510   adr x11, 0x336e4           ; ciphertext in .data
0x00007798  8d1c8052   mov w13, 0xe4
0x000077a0  8afa1510   adr x10, 0x336f0           ; plaintext buffer in .data
0x000077a8  6c014039   ldrb w12, [x11]
0x000077c0  8c010d4a   eor w12, w12, w13           ; byte ^ 0xe4
0x000077dc  4c010039   strb w12, [x10]             ; store 'e' of "entrySet"
```
规律：每个函数把自己的字符串密文放在 `.data` 尾部（约 0x32350–0x36b20），入口处用一大段直线代码把每字节与编译期常量 XOR 后写回另一段 `.data`/`.bss` 缓冲区（`ldrb`→`mov`+`eor`→`strb`，也有先 `ldp w10,w11` 再 eor 的 32-bit 形式），并用 `ldar/stlr` 的 `.bss` guard 做一次性初始化；随后所有 `adr` 指向的是解密后的明文缓冲区。控制流被平坦化（如 `cbnz w8,0xb6a0` 统一汇聚），无显式 `br` 表，属 Hikari-LLVM15 的字符串加密 + 控制流平坦化（E-001 的编译器标识佐证）。

### E-006 Unicorn 仿真解密 JNI_OnLoad
- location: `work/static-native/emu_so.py`、`emu_data_dump.bin`
- repro_command: `python work/static-native/emu_so.py` （从 0x7774 仿真执行到 0xb6dc：ELF PT_LOAD 映射、应用 R_AARCH64_RELATIVE 重定位、导入 GOT 填 0x50000000 占位、栈 0x70000000、x0=fake JavaVM）
- raw_excerpt:
```
mapped 0x0 memsz 0x29a80 filesz 0x29a80
mapped 0x2da80 memsz 0x8d0 filesz 0x8d0
mapped 0x32350 memsz 0x4bd8 filesz 0x47c8
relocs applied, imported stubs 63
emu stopped at pc 0xb6dc
dump work/static-native/emu_data_dump.bin 0x32350 19416
```
在 0xb6dc（`ldr x8,[x0]` 首次解引用 JavaVM 前）停下；dump 的 .data/.bss 里已经是明文（下文示例）。

### E-007 动态注册方法表（JNINativeMethod[4/4/7]）
- location: `.data.rel.ro` vaddr 0x2da88 / 0x2dae8 / 0x2db48；每项 24 字节 `{name,signature,fnPtr}`，由 `.rela.dyn` 的 RELATIVE addend 填充（文件里为 0）
- repro_command: `python work/static-native/dump_strings.py`（读 paddr 0x2a88+0x4000 的 RELA addend，再用 E-006 dump 解 C 字符串）
- raw_excerpt:
```
table1 @0x2da88 (FindClass "kofua/rr")   count=4
  a  (I)Ljava/lang/String;                                  fn=0x2b50
  b  (Ljava/lang/String;)Ljava/lang/String;                 fn=0x372c
  c  ()V                                                    fn=0x3888
  d  ()V                                                    fn=0x3810
table2 @0x2dae8 (FindClass "com/bilibili/nativelibrary/LibBili")   count=4
  getCpuId   ()I                                            fn=0x41e0
  getCpuCount ()I                                           fn=0x41e4
  dp         (Z)[B                                          fn=0x51f8
  d          (JLcom/bilibili/nativelibrary/Rt;)V           fn=0x7730
table3 @0x2db48 (FindClass "kofua/lb")   count=7
  a  (Ljava/lang/String;)Ljava/lang/String;                 fn=0x41f8
  ao (Ljava/lang/String;II)Ljava/lang/String;               fn=0x4204
  s  (Ljava/util/SortedMap;)Lcom/bilibili/nativelibrary/SignedQuery;       fn=0x4210
  so (Ljava/util/SortedMap;II)Lcom/bilibili/nativelibrary/SignedQuery;     fn=0x4214
  so (Ljava/util/SortedMap;[B)Lcom/bilibili/nativelibrary/SignedQuery;     fn=0x4218
  b  (Ljava/lang/String;)Ljavax/crypto/spec/IvParameterSpec; fn=0x421c
  st ([BLjava/util/SortedMap;Ljava/lang/String;)[B           fn=0x4978
```
（table1/table3 的 name 字符串有复用：0x33540='a'、0x334ac='b'、0x332d8='d'、0x3308c='ao'、0x33278='s'、0x32e28='so'、0x33558='st'；表项地址核对：0x2da88/0x2da98/0x2daa0/0x2daa8... 见 `dump_strings.py` 输出。）

### E-008 JNI_OnLoad 尾部真实逻辑：GetEnv/FindClass/GetMethodID/RegisterNatives
- location: `0xb6a0..0xbb20`（反汇编 `work/static-native/12-JNI_tail.asm`）
- repro_command: `radare2.exe -e scr.color=0 -q -c "aaa; s 0xb6a0; pd 330" <so>`
- raw_excerpt:
```
0xb6c8 mov w2,6 ; movk w2,1,lsl16          ; JNI_VERSION_1_6 = 0x10006
0xb6d0 mov x1, x19                          ; &env on stack
0xb6d8 str x0,[x8,0xd48]                    ; save JavaVM* at 0x36d48
0xb6dc ldr x8,[x0] ; bl fcn.00029688        ; [vtable+0x30] = GetEnv(JavaVM,&env,1.6)
0xb6e4 cbz w0, 0xb6fc ; ... mov w0,-1        ; !=JNI_OK -> return JNI_ERR
0xb704 adr x1, 0x33650                      ; "java/util/SortedMap"
0xb70c bl FindClass ... GetMethodID("entrySet","()Ljava/util/Set;") -> [0x36ce0]
0xb740 FindClass("java/util/Map")           ; GetMethodID("get","(Ljava/lang/Object;)Ljava/lang/Object;") -> [0x36ce8]
0xb77c FindClass("java/util/Set")  → iterator()Ljava/util/Iterator; -> [0x36cf0]
0xb7b0 FindClass("java/util/Iterator") → hasNext()Z -> [0x36cf8], next()Ljava/lang/Object; -> [0x36d00]
0xb810 FindClass("java/util/Map$Entry") → getKey()/getValue() -> [0x36d08]/[0x36d10]
0xb854 FindClass("com/bilibili/nativelibrary/SignedQuery") → NewGlobalRef(cls) -> [0x36d18]；GetMethodID("<init>","(Ljava/lang/String;Ljava/lang/String;)V") -> [0x36d20]
0xb8a0 FindClass("javax/crypto/spec/IvParameterSpec") → NewGlobalRef(cls) -> [0x36d28]；GetMethodID("<init>","([B)V") -> [0x36d30]
0xb8ec FindClass("kofua/rr") → NewGlobalRef(cls) -> [0x36d38]；GetStaticMethodID("r","(Ljava/util/Map;)Ljava/lang/String;") -> [0x36d40]
0xb9a4 FindClass("kofua/rr") (local ref)
0xb9bc FindClass("java/lang/Class") → getClassLoader() → CallObjectMethod → NewGlobalRef -> [0x36cd0]
0xba20 FindClass("java/lang/ClassLoader") → loadClass(String) -> [0x36cd8]
0xba60 memcpy(stack,0x2da88,0x60) ; bl fcn.00029258  ; [env->vtable + 0x6b8]=RegisterNatives, w3=4
0xbaac memcpy(stack,0x2dae8,0x60) ; w3=4
0xbaf0 memcpy(stack,0x2db48,0xa8) ; w3=7
0xbb0c mov w8,6; movk w8,1,lsl16; cmp w0,0; csinv w0,w8,wzr,ge   ; 成功->0x10006 失败->-1
```
JNI vtable 偏移核对：`[env+0x30]=FindClass`、`[env+0x108]=GetMethodID`、`[env+0xa8]=NewGlobalRef`、`[env+0xb8]=DeleteLocalRef`、`[env+0x388]=GetStaticMethodID`、`[env+0x6b8]=RegisterNatives`、`[env+0x118]=CallObjectMethodV`。字符串相关（由 fcn.00016210 的用法确证）：`[env+0x548]=GetStringUTFChars`（返回值直接 strlen）、`[env+0x550]=ReleaseStringUTFChars`（env,jstring,chars 三参）、`[env+0x538]=NewStringUTF`。堆布局：`0x36ce0+i*8` 共 13 个槽（前半为 GetMethodID 结果，含 0x36d18/0x36d28/0x36d38 的 NewGlobalRef 类引用，0x36d20/0x36d30/0x36d40 为构造器/静态方法 MethodID），`0x36d48` 存 JavaVM*，`0x36cd0` 存 ClassLoader 全局引用、`0x36cd8` 存 loadClass 的 MethodID。

### E-009 注册目标类与顺序
- location: `0xb9a4-0xb9b4`（FindClass("kofua/rr") → x20）；`0xba88-0xba9c`（FindClass("com/bilibili/nativelibrary/LibBili")）；`0xbacc-0xbae0`（FindClass("kofua/lb")）；字符串地址 0x33344 / 0x330d0 / 0x33100
- repro_command: `python work/static-native/dump_strings.py` 的 C-string 表 + E-008 汇编
- raw_excerpt: `0x33344 'kofua/rr'`、`0x330d0 'com/bilibili/nativelibrary/LibBili'`、`0x33100 'kofua/lb'`；每个类 FindClass 返回值非空才继续，否则 `0xb6e8 mov w0,-1` 返回 JNI_ERR。

### E-010 注册 stub 反汇编
- location: `0x41e0..0x421c`、`0x4978`、`0x51f8`、`0x7730`、`0x2b50`、`0x372c`、`0x3810`、`0x3888`
- repro_command: `radare2.exe -e scr.color=0 -q -c "aaa; s 0x41e0; pd 3; ..." <so>`（输出 `work/static-native/14-stubs.asm`、`15-key-funcs-a.asm`、`16-key-funcs-b.asm`）
- raw_excerpt:
```
0x41e0 b fcn.000291c8        ; getCpuId: fcn.000291c8 = 'mov w0,wzr; ret'   → 恒返回 0
0x41e4 str x30,[sp,-0x10]! ; mov w0,0x61 ; bl sysconf ; ...   ; getCpuCount = sysconf(_SC_NPROCESSORS_ONLN)
0x41f8 mov x1,x2 ; mov w2,wzr ; b fcn.00016210   ; lb.a(String) -> mode 0
0x4204 mov x1,x2 ; mov w2,w3 ; b fcn.00016210    ; lb.ao(String,II) -> mode=w3
0x4210/0x4214/0x4218  b 0x2959c                  ; lb.s / lb.so(Map,int,int) / lb.so(Map,byte[]) →
0x2959c mov x1,x2 ; b fcn.0000dde8               ;   统一跳到 dde8(env, arg2, arg3)（签名主入口）
0x421c (1604 bytes) fcn.0000421c                 ; lb.b(String) 独立内联平坦化体
0x4978 st([B,Map,String)[B → 0x4994 (2148 bytes) ; 0x51f8 dp(Z)[B → 0x5214 (9500 bytes) ; 0x7730 d(J,Rt)V (68 bytes)
0x2b50 kofua/rr.a(I)String (3036 bytes) ; 0x372c kofua/rr.b(String)String (176 bytes) ;
0x3810 kofua/rr.d()V (120 bytes) ; 0x3888 kofua/rr.c()V (平坦化大函数)
```

### E-011 全函数批量仿真解密：337 条 distinct 明文字符串
- location: `work/static-native/decrypt_all.py`、`decrypted_all.json`、`decrypted_all.txt`、`strings_by_function.txt`
- repro_command: `python work/static-native/decrypt_all.py`（对 r2 `afl` 的 199 个 ≥24 字节函数逐个：重置 .data/.bss→设 x0..x7=安全指针→`uc.emu_start(start, sentinel, count=3_000_000)`→dump 0x32350..0x36f28 与 .data.rel.ro 的明文串；遇到外部调用/异常即停并记录）
- raw_excerpt:
```
functions to emulate 199
=== distinct decrypted strings (addr, string, count) ===   (337 lines)
0x3279c 'XgwSnGZ1p'  0x327b4 'Ezlc3tgtl'
0x33a90 'android_i'   0x33b40 'android_b'   0x33b9c 'appkey'
0x330d0 'com/bilibili/nativelibrary/LibBili'  0x33310 'com/bilibili/nativelibrary/SignedQuery'
0x33100 'kofua/lb'  0x33344 'kofua/rr'  0x331cc 'dp'  0x33558 'st'
0x332b0 'javax/crypto/spec/IvParameterSpec'  0x33650 'java/util/SortedMap'
```
注：`0x32500` 与 `0x3279c/0x327b4` 处是同样的 33/10 字符高熵常量，被本会话平台显示替换为 `{{SECRET_*}}` 占位；原始字节已落盘 `work/static-native/emu_data_dump.bin` 与 `decrypted_all.json`。`decrypt_all.py` 中多数函数因假参数提前触发异常（`UC_ERR_EXCEPTION`/unmapped），但入口解密块在触参前已完成，明文仍被收进 dump；故 337 条为**已还原明文的下界**（全部 199 个函数的入口块均已跑过）。

### E-012 会员/等级/画质/trial 关键词扫描
- location: `decrypted_all.json` 全部 (addr,string) 汇总（E-011）
- repro_command: `python` 读 `decrypted_all.json`，对 `vip|member|level|trial|qual|premium|auth|licen|pay|grade|privilege|大会员|画质|授权|试用|等级` 大小写不敏感扫描（输出 `work/static-native/keyword_hits.txt`）
- raw_excerpt:
```
hits 2
0x32400 fcn.00002b50 'alipays://platformapi/startapp?saId=10000007&qrcode=https%3A%2F%2Fqr.alipay.com%2Ftsx13789nzgo45tztk9bse0'
0x32490 fcn.00002b50 'com.eg.android.AlipayGphone'
```
两条均为 `alipay` 中 `pay` 的子串误命中。没有 `member/level/quality/trial/privilege/authorize/premium` 或任何中文授权/画质字样。

### E-013 内嵌容器魔数扫描
- repro_command: `python` 对原始 so 全文 `re.finditer`：`dex\n`、`PK\x03\x04`、`\x1f\x8b\x08`、`\x78\x9c`、`\x78\xda`、`\x7fELF`、`CAFEBABE`
- raw_excerpt: `dex magic 0 []` / `zip 0 []` / `gzip 0 []` / `zlib9c 0 []` / `zlibda 0 []` / `elf 1 ['0x0']` / `java class 0 []`。整个 193 KB 只有 offset 0 的自身 ELF 头，没有任何 DEX/ZIP/GZIP/zlib 流。

### E-014 签名素材（解密后）
- location: 见 E-011；重点：`fcn.0000bb20`（.init_array 第 3 个构造器）解出全部密钥常量；`fcn.0000421c`（lb.b）解出 3 个 16 位 hex；`fcn.00004994`（st）解出 `ec01` 等
- raw_excerpt:
```
fcn.0000bb20: android_i | android_b | appkey | 07da50c9a0bf829f | 1d8b6e7d45233436 | bb3101000e232e27 | 1673b15a09ef5e4427627f47b03a0578 |
  36efcfed79309338ced0380abd824ac1 | 191c3b6b975af184 | 25bdede4e1581c836cab73a48790ca6e | 2653583c8873dea268ab9386918b1d65 |
  560c52ccd288fed045859ed18bffd973 | 783bbb7264451d82 | 7d089525d3611b1c | acd495b248ec528c2eed1e862d393126 | ae57252b0c09105d |
  c75875c596a69eb55bd119e74b07cfe3   (以及 0x33d00 处 112 字符 base64url 形状常量、0x34650 'd6cd98a96eee91706e8689ddffb9bf68')
fcn.0000421c (kofua/lb.b → IvParameterSpec): 07da50c9a0bf829f, 1d8b6e7d45233436, bb3101000e232e27
fcn.00004994 (kofua/lb.st): ec01 …
```
这些是 B 站 `libbili.so` 同源的签名常量（appkey→secret 表 + 固定 IV/盐）。开源仓库不包含它们；它们属于闭源 BiliRoamingX 的签名复刻层。

### E-015 kofua/lb.a / ao 的实现 fcn.00016210
- location: `0x16210..0x162a4`
- repro_command: `radare2.exe -e scr.color=0 -q -c "aaa; s 0x16210; pd 60" <so>`（`15-key-funcs-a.asm`）
- raw_excerpt:
```
0x16220 ldr x8,[x0] ; mov w22,w2 ; mov x2,xzr ; bl fcn.00029350  ; [x8]=*env, offset 0x548
0x16230 ldr x8,[x8,0x548] ; blr x8        ; GetStringUTFChars(env, jstring, 0)
0x1623c cmp w22,1 ; b.ne 0x16258           ; w22 = mode (来自 lb.ao 的 w3 或 lb.a 的 0)
0x16244 bl sub.strlen_294a4 ; str x0,[var] ; adrp x0,0x36000 ; add x0,x0,0xe08   ; mode==1 选 0x36e08 的 std::map/string 表
0x16260 adrp x0,0x36000 ; add x0,x0,0xde0  ; mode!=1 选 0x36de0
0x1626c bl fcn.00015e08                    ; 表查找（std::string）
0x16280 bl fcn.00028e34(env, x20, x21)      ; ReleaseStringUTFChars? / NewStringUTF 准备
0x1629c ldr x2,[x8,0x538] ; br x2           ; NewStringUTF(env, result)
```
即：`kofua/lb.a(String)` / `ao(String,int,int)` 在原生 `0x36de0`/`0x36e08` 两张全局字符串映射表之间做转换（表由 E-014 的 appkey/secret/固定键值填充），返回新 Java String。

### E-016 LibBili.dp(Z)[B (0x5214) 构造设备指纹 JSON
- location: `0x5214..0x76a0`（9500 字节，平坦化）
- raw_excerpt（解密字符串，归属 `fcn.00005214`）:
```
com/bilibili/nativelibrary/Rt | android/os/Build$VERSION | app/revanced/bilibili/utils/Utils |
getPackageName | getVersionName | 3.2.43 |
"a0c6":"  "a769":0, "ada0":" "adf0":" "b00e":" "b59e":"", "b935":458243454, "c203":"", "c94e":" "cd5e":" "d7be":"",
"dd3b":0, "debc":" "e57c":" "e58c":"", "e701":" "ed96":" "f438":" "fd49":" "fd4c":""
```
dp(Z) = 生成 B 站 `dp` 设备指纹参数（JSON 片段）返回 byte[]；其中 3.2.43 等为填值。

### E-017 fcn.0000e948（29772 字节平坦化）含 ART/DEX/Xposed 相关字符串
- location: `0xe948..0x1628c`
- raw_excerpt（解密字符串，归属 `fcn.0000e948`；`strings_by_function.txt`）:
```
BiliRoamingXNative | BiliRoamingX classloader snapshot | 4NooVGcy…A9cAa2 | d6cd98a96eee91706e8689ddffb9bf68
dalvik/system/DexPathList | dalvik/system/DexPathList$Element | dalvik/system/BaseDexClassLoader | dalvik/system/DexFile | dalvik/system/InMemoryDexClassLoader
de.robv.android.xposed.XposedBridge | de.robv.android.xposed.DexposedBridge | io.github.libxposed.api.XposedModule | me.weishu.epic.art2.EpicBridge | me.weishu.epic.art2.EpicNative
app.revanced.bilibili.utils.Toasts | app.revanced.bilibili.utils.Utils | com.bilibili.app.in | show | (Ljava/lang/String;II)V
disableHooks | .XposedBridge | /data/app/ | .apk | /proc/self/fd
_ZN3art9JNIEnvExt11NewLocalRefEPNS_6mirror6ObjectE | _ZN3art16ScopedSuspendAllC1EPKcb | _ZN3art16ScopedSuspendAllD1Ev | _ZN3art9JavaVMExt10VisitRootsEPNS_11RootVisitorE
getDeclaredMethods | getParameterTypes | getReturnType | getModifiers | java/lang/reflect/Method | java/lang/reflect/Field | getDeclaredFields
```
同一块或相邻函数还解出 `app/revanced/bilibili/utils/Utils`、`Toasts.show(String,int,int)`（`0x1ba58` 一带解出 `getDeclaredFields/sHookedMethodCallbacks` 等 Xposed 内部字段名）。这是 BiliRoamingX 在 ART 层对自身/Xposed 环境做 ClassLoader 快照、hook 回调处理与 toast 提示的 helper（含 Dobby inline hook ART 符号的迹象），不是壳式自解密。用途归类为 candidate（未动态验证）。

### E-018 Dobby hook 引擎内嵌
- raw_excerpt（解密字符串归属 `fcn.0002459c`、`0x2512c`、`0x252f8`、`0x25830`、`0x26254`、`0x284cc`、`0x26714`）:
```
'[!] [%s:%d:%s]%p already been hooked.' | 'DobbyHook' | 'FunctionInlineHook.cc' | 'function address is 0x0'
'assembler-arm64.h' | 'unreachable code!!!' | 'InstructionRelocationARM64.cc' | 'InterceptRouting.cpp' | 'GenerateRelocatedCode'
'MemoryAllocator.cc' | 'allocateExecBlock' | 'allocateCodeMemoryArena' | 'relo_relocate' | 'platform-posix.cc' | 'SetPermission'
'OSMemory::SetPermission: %s' | 'Check failed: %s.'
```
Dobby 整包内嵌（因此导入 dlopen/dlsym/dl_iterate_phdr/mmap/mprotect/__system_property_get/getauxval 等；`.rodata` 仅 0x70 字节只放 `ro.arch`/`exynos9810` 两个 Dobby 探测串）。

### E-019 getCpuCount / getCpuId
- repro_command: `radare2 ... s 0x41e4; pd 6`、`s 0x291c8; pd 4`
- raw_excerpt: `0x41e8 mov w0,0x61 ; bl sym.imp.sysconf`；`0x291c8 mov w0,wzr ; ret`。

### E-020 反调试/检测类字符串扫描结果
- repro_command: 扫描 `frida|ptrace|debug|magisk|root|/proc|trace|maps|TracerPid|xposed|epic|hook|dex|art|inline|suspend|inject`（输出 `work/static-native/keyword_hits.txt`）
- raw_excerpt: 没有 `frida`/`ptrace`/`TracerPid`/`magisk`/`maps` 命中；命中 `/proc/self/fd`、`/proc/self/cmdline`、`ro.build.version.sdk`、`XposedBridge/XposedModule/EpicBridge/DexposedBridge/InMemoryDexClassLoader`、`sHookedMethodCallbacks`、`disableHooks` 等（均来自 E-017）。
- 另：`fcn.00018af8` 解出 `/proc/self/cmdline`，`fcn.00018e04` 解出 `ro.build.version.sdk`，`fcn.00018584` 解出 Base58 字母表 `123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz` + `fcn.00018264` 解出 `1.2.8`，`fcn.00016448` 解出 `Installed Bilinet TLS success-wait hook` / `Skipped Bilinet TLS hook: unsupported or modified engine` / `libijksdl.so` / `WaitAndReadWrite`，`fcn.00017abc` 解出 `libijkffext.so`/`libijkffext_v2.so`。

### E-021 哈希与身份
- repro_command: `Get-FileHash -Algorithm SHA256 work/apk/lib/arm64-v8a/libbiliroamingx.so`; `Get-FileHash -Algorithm SHA256 samples/...apk`; `(Get-Item ...).Length`
- raw_excerpt: so `2ED1263F038450B53B1A5750C540DA84860F59BA269598F5C4F51F99A639E89C` / 193416；APK `23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78`。

## 2. 结论（F）

### F-001 角色：闭源版 BiliRoamingX 的 native 扩展（签名复刻 + Dobby/ART hook + 设备信息），不是壳
- status: validated（静态双层证据：r2 反汇编 + Unicorn 仿真内存）
- evidence_ids: [E-001, E-002, E-003, E-006, E-007, E-008, E-011, E-014, E-016, E-017, E-018]
- confidence: high
- location: `JNI_OnLoad` 0x7774；native 表 0x2da88/0x2dae8/0x2db48
- 说明：与开源版（只 hook exit）不同，样本 so 在 JNI_OnLoad 中只做 GetEnv → 缓存 13 个 MethodID/global ref → 对 3 个类 RegisterNatives(4+4+7)，之后全部逻辑都是普通 native 方法。没有就地解密 DEX、没有 `android_dlopen`/`InMemoryDexClassLoader` 调用（`InMemoryDexClassLoader` 只是字符串反射探测，见 E-017）、没有加载器/壳的 stage-2 mapping。导入里的 dlopen/dlsym/dl_iterate_phdr/mmap/mprotect/syscall/getauxval 来自内嵌 Dobby hook 引擎（E-018）与 Hikari 运行支持。
- repro_steps: 1) `rabin2 -E` 只有 JNI_OnLoad；2) `python emu_so.py` + `dump_strings.py` 得完整 3 张注册表；3) `python decrypt_all.py` 得签名/ART/Dobby 字符串全集。

### F-002 动态注册表：3 类 15 个 native 方法（完整导出见 E-007）
- status: validated
- evidence_ids: [E-007, E-008, E-009, E-010]
- confidence: high
- location: `0x2da88`(kofua/rr, 4) / `0x2dae8`(com.bilibili.nativelibrary.LibBili, 4) / `0x2db48`(kofua/lb, 7)；stub 0x2b50/0x372c/0x3888/0x3810/0x41e0/0x41e4/0x51f8/0x7730/0x41f8/0x4204/0x4210/0x4214/0x4218/0x421c/0x4978
- repro_steps: `python work/static-native/dump_strings.py`；对每个 stub `radare2 -c "s 0x41f8; pd 4"`。

### F-003 字符串/常量保护 = Hikari-LLVM15 每函数 XOR 解密 + .bss guard，已仿真还原
- status: validated
- evidence_ids: [E-001, E-005, E-006, E-011]
- confidence: high
- 说明：每个函数入口对 `.data`(0x32350–0x36b20) 中自身密文逐字节 XOR（常见 `ldrb`→`eor wN,wN,#imm8`→`strb`；也有 `ldp w10,w11` 32-bit 形式）写到另一 `.data` 缓冲；每函数一个 `.bss`(0x36c04/0x36c08/…/0x36c24) guard 用 `ldar`/`stlr`。JNI_OnLoad 的 `0x7774..0xb69c` 全是这种展开代码（4130 条指令只解 82 条字符串），真正逻辑仅 `0xb6a0..0xbb20` 0x480 字节。控制流平坦化：`0xde04` 以 `cmp w8,<const>; b.eq case` 分发（`0xde78..`）。
- repro_steps: 见 E-005/E-006/E-011 命令；工件 `emu_data_dump.bin`、`decrypted_all.json`。

### F-004 未嵌入 DEX/ZIP/压缩资源，无 stage-2 解密加载
- status: validated（静态）
- evidence_ids: [E-013, E-008, E-017]
- confidence: high
- 说明：无任何容器魔数；`.rodata` 只有 0x70 字节（Dobby 的 `ro.arch`/`exynos9810`）；JNI_OnLoad 的行为止于注册 native 方法并缓存 Java 引用。`InMemoryDexClassLoader` 仅作为字符串出现在 0xe948 的反射/快照 helper 中（用作查找/枚举目标类），并未发现其作为解密 payload 入口被调用。

### F-005 该 so 内没有等级4/大会员/画质/trial 授权的直接证据
- status: candidate（否证型结论，受限于仅静态+仿真、且 199 个函数中部分在触参处即中止，未能覆盖运行期动态拼接的全部值）
- evidence_ids: [E-011, E-012, E-014]
- confidence: medium-high
- 说明：337 条已还原明文中 0 条含 member/level/quality/trial/privilege/授权/画质/vip（仅 alipay 误命中）。so 的导出/注册接口全是签名（lb.st/s/so/dp、LibBili.dp/d/getCpu*）、设备信息与 hook 辅助（rr.a/b/c/d、Dobby、TLS）。会员/试用/画质限制的判断更可能在闭源版 Java 层（`kofua/*` 的 dex 代码，本 so 只经 `kofua/rr.r(Map)→String`、`kofua/lb.*` 被调用）。
- repro_steps: `python work/static-native/decrypt_all.py` → `decrypted_all.txt`；再按 E-012 正则扫描。

### F-006 ART/Dex/Xposed 探测与 Dobby inline hook 组件（用途待动态确认）
- status: candidate
- evidence_ids: [E-017, E-018, E-020]
- confidence: medium
- 说明：`fcn.0xe948`（29.7KB）带 `BiliRoamingXNative` 标签、`BiliRoamingX classloader snapshot`、`disableHooks`、`sHookedMethodCallbacks`、`InMemoryDexClassLoader`、`/proc/self/fd` 与 ART 内部符号（`JNIEnvExt::NewLocalRef`、`JavaVMExt::VisitRoots`、`ScopedSuspendAll`）；`fcn.0x16448` 带 `Installed Bilinet TLS success-wait hook` 与 `WaitAndReadWrite`/`libijksdl.so`；`fcn.0x18af8/0x18e04` 读 `/proc/self/cmdline` 与 `ro.build.version.sdk`。这些与“Xposed/LSPosed 模块在 host 内做兼容、hook ART/TLS”一致，但没有 `frida/ptrace/TracerPid/magisk/maps` 等典型反调试串。属于环境感知/自适配组件，是否兼作反调试需真机 hook 采样确认。

### F-007 签名接口与材料
- status: validated
- evidence_ids: [E-007, E-014, E-015, E-016, E-010]
- confidence: high
- 说明：`kofua/lb.s/so` → `b 0x2959c` → `b 0xdde8`（→`0xde04`，平坦化，`BiliRoamingXNative`/`appkey` 日志标签）为签名主入口，返回 `com.bilibili.nativelibrary.SignedQuery`；`st([B, SortedMap, String)[B`（0x4978→0x4994）与 `lb.b(String)IvParameterSpec`（0x421c，解出 IV/盐类 hex）参与签名；`LibBili.dp(Z)[B`（0x51f8→0x5214）生成 dp 设备指纹 JSON；`LibBili.d(long, Rt)`（0x7730）做初始化/回调；`kofua/lb.a/ao`（0x16210）是 appkey/secret 映射表查询。密钥/IV 常量在 `.init_array[0xbb20]` 的构造函数里解密进 `.data`。
- repro_steps: `python work/static-native/dump_strings.py`；`radare2 -c "s 0x4994; pd 130"`；`python decrypt_all.py`。

### F-008 两个 LibBili 小方法行为确定
- status: validated
- evidence_ids: [E-010, E-019]
- confidence: high
- 说明：`LibBili.getCpuCount()` 返回 `sysconf(_SC_NPROCESSORS_ONLN)`（w0=0x61）；`LibBili.getCpuId()` 恒返回 0（stub 跳到 `mov w0,wzr; ret`）。

## 3. 保护阻碍地址与可行动态路径（Frida）

高保护/未完全人工读通的地址：

| 地址(vaddr) | 函数/大小 | 阻碍 |
|---|---|---|
| 0x7774–0xb69c | JNI_OnLoad 前段 (~16KB) | Hikari 字符串 XOR 展开 + 控制流平坦化；静态读成本高（已用 Unicorn 绕过得到结果） |
| 0xdde8→0xde04 | 签名主入口 (`dde8` 28B 尾跳，`de04` 2836B) | 完全平坦化：`cmp w8,0x89ed7600` 等多路常量分发，`appkey` 日志 |
| 0xe948–0x1628c | 29772B | 平坦化巨型函数，ART/Xposed/DEX helper（F-006） |
| 0x26714–0x284a8 (7440B)、0x21c60 (8812B)、0x5214 (9500B)、0x23584、0x1ba58 | 平坦化大函数 | 未逐一人工翻译语义；语义靠字符串+接口签名确定 |
| 0x4994 / 0x5214 / 0x421c 入口 | 签名/指纹主体 | 入口先解密字符串后立即用 JNI 参数，仿真缺真实 jstring/Map 对象，`UC_ERR_EXCEPTION` 于第一次触参 |

动态路径（建议，全部为只读观测）：

1. `frida -U -f <bilibili包名> -l work/static-native/frida_probe.js`（骨架见该文件，未在本机真机执行）。
2. 在 `JNI_OnLoad` 返回处 dump `base+0x36000` 区域（`0x36cd0` global ClassLoader、`0x36cd8` loadClass Mid、`0x36ce0..0x36d48` 13 个 MethodID、`0x36d48` JavaVM）以及 `.data` 明文（`base+0x330d0` 等）。
3. 若 `libart` 导出 `RegisterNatives` 可直接 `Interceptor.attach(Module.findExportByName('libart.so','RegisterNatives'), ...)` 打印每次注册的 3 元组；或 `Java.use('kofua.rr'/'kofua.lb'/'com.bilibili.nativelibrary.LibBili')` 枚举 native 方法名对照 E-007。
4. 对签名链：`Interceptor.attach(base.add(0x2959c))`（lb.s/so 公共跳板，观察 args[2]/args[3] 的 jobject Map 与 byte[]）、`base.add(0x4978)`（st）、`base.add(0x51f8)`（dp）、`base.add(0x421c)`（lb.b）、`base.add(0x7730)`（d）；在 onLeave 打印 `retval` 并在 Java 侧 `Java.cast` 解出 `SignedQuery` 字段（`getKey` 等）。
5. 若要拿运行期明文常量：在 OnLoad 返回后读 `base+0x32350..0x36f28` 整块（`Memory.readByteArray` 存盘）与静态 `emu_data_dump.bin` diff；`kofua/rr.a(I)String`（0x2b50）的返回与 0x32400/0x32490 的 alipay 串关联，可确认其映射含义（candidate）。
6. 若要确认 `0xe948` 是反调试还是自适配：attach `base.add(0xe948)` 打印 onEnter 的 x0/x1，并与 `/proc/self/fd`、`XposedBridge` 字符串地址何时被引用做对照；或在 `DobbyHook` 日志走 `__android_log_print` 处接管（tag `BiliRoamingXNative`）。

## 4. 工件清单（work/static-native/）

- `01-info.txt` `02-sections.txt` `03-imports.txt` `04-exports.txt` `05-strings.txt` `06-header.txt`：rabin2 原始输出
- `10-r2-afl.txt`：r2 `aaa;afl`（414 函数条目，含 62 导入）
- `11-JNI_OnLoad.asm`（4391 行）/ `12-JNI_tail.asm`（真实逻辑 0xb6a0–0xbb20）/ `13-helpers.asm` / `14-stubs.asm` / `15-key-funcs-a.asm` / `16-key-funcs-b.asm`
- `emu_so.py` + `emu_data_dump.bin` + `emu_meta.json`：Unicorn 复现 JNI_OnLoad 解密（E-006）
- `dump_strings.py`：JNI_OnLoad adr 目标字符串 + 3 张注册表解析（E-007/E-009）
- `decrypt_all.py` + `decrypted_all.json` + `decrypted_all.txt`：199 函数批量仿真、337 条明文（E-011）
- `grouped_strings.py` + `strings_by_function.txt`：字符串按所属函数归类（E-014/E-016/E-017/E-018）
- `keyword_hits.txt`：会员/授权关键词=0（E-012）、及 hook/ART 关键词命中（E-020）
- `frida_probe.js`：动态验证骨架（未实机执行，地址均来自本报告）
- `libbiliroamingx.i64`：IDA 中途自动分析未完成即关闭留下的数据库（未用作结论）

## 5. 关键复现命令速查

```powershell
$r2 = 'D:\OpenCode Workspace\reverse-lab\toolchain\radare2\radare2-6.2.0-w64\bin'
$so = 'work/apk/lib/arm64-v8a/libbiliroamingx.so'
& "$r2\rabin2.exe" -I $so          # E-001/E-002
& "$r2\radare2.exe" -e scr.color=0 -q -c 'aaa; s 0x7774; pd 90' $so      # E-005
python work/static-native/emu_so.py                                         # E-006
python work/static-native/dump_strings.py                                   # E-007/E-009
python work/static-native/decrypt_all.py                                    # E-011/E-012
python work/static-native/grouped_strings.py                                # E-014..E-018
```

## 6. 经验条目（供 lead 合并进 field-journal，脱敏）

- 场景：stripped Android ARM64 so + Hikari-LLVM15 字符串加密/平坦化（无真机）。
- 有效方法：① r2 `aaa;afl` 得函数边界；② 用 Unicorn 从函数入口仿真（只到首次解引用外部指针/导入调用前），把 ELF PT_LOAD 映射 + 只应用 R_AARCH64_RELATIVE(1027) 重定位即可执行纯字符串解密块；③ dump `.data`/`.bss` 的差分明文；④ 对 `.data.rel.ro` 的 JNINativeMethod 表读 RELA addend 还原 {name,sig,fn}；⑤ 对每个函数独立 reset→emu(count=3M)→dump，得到按函数分组的明文全集（337 条）。
- 坑：同一 `.data` 地址被多个函数的字符串复用（`a/b/d/so/st`），单独仿真时需按函数重置内存再聚合；Rabbit/Hikari 函数常以 `ldar/stlr` guard 做懒解密；IDA 无头对这类 29KB 平坦化函数自动分析可能 >5 分钟不返回（及时 close 释放内存）。
- 判定：无 dex/zip 魔数 + 只有注册与 JNI 引用缓存 ⇒ 不是壳；关键词全量扫描可对“某能力是否在此 so”给出否证型 candidate。