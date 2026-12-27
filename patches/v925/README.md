# v9.25.0 / x1.28.8 补丁源码与重建

发布产物是 `dist/Bili-v9.25.0-x1.28.8-unlock-research.apk`。本目录仅含自编帮助类、补丁生成器和打包脚本，不把闭源宿主 DEX 或重签 APK 纳入 Git。

## 文件

- `bridge-src/kofua/TrialBridge.java`：可读的运行时桥接源码。仅反射调用宿主 protobuf，不联网、不读取账号凭据。
- `bridge/kofua/TrialBridge.smali`：上面 Java 编译、d8 生成、再反汇编得到的输入，由生成器复制进最终 classes36。
- `apply_inline_patch.py`：从原始宿主反汇编恢复六个类，生成最小补丁与桥接类。旧 playurl 类 `nyy` 最终保持原版。
- `pack_inline.py`：按原始 APK 重建测试签名前包；需显式传最终 classes36 DEX 路径。
- `make_native_lib.py`：从原始样本读取 arm64-v8a/libbiliroamingx.so，校验原始文件 SHA-256、偏移 0x14550 的原四字节，再把 `mov w20, wzr` 改为 `mov w20, #1`；校验修改后库 SHA-256 后写入 work/v925/native-investigation/。

## 前置样本

使用本人提供的原版样本，SHA-256 `e7d97e846194166b6f93d30695a7aba895aa6b44fcc4c3bb2f9ca9d0f6fd7f40`（见主报告；以报告为准）。原样本及派生物均在忽略目录。需要原始 `work/v925/orig-smali36` 中六个未改类的反汇编（来自原样本 `classes36.dex`，切勿从已打过补丁的 work smali 取原始类）。

## 重建命令（PowerShell 7，仓库根）

```powershell
$p = (Get-Location).Path
& 'D:/Tools/python/python.exe' patches/v925/make_native_lib.py $p
& 'D:/Tools/python/python.exe' patches/v925/apply_inline_patch.py work/v925
$java = 'C:/Program Files/Eclipse Adoptium/jdk-21.0.12.101-hotspot/bin/java.exe'
& $java -cp 'D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar;work/trial-integration' SmaliTool assemble work/v925/smali36 work/v925/variants/final-clean-classes36.dex 28
& 'D:/Tools/python/python.exe' patches/v925/pack_inline.py . work/v925/build/rebuild-unsigned.apk work/v925/variants/final-clean-classes36.dex
& 'D:/Tools/Android/build-tools/35.0.0/zipalign.exe' -f -p 4 work/v925/build/rebuild-unsigned.apk work/v925/build/rebuild-aligned.apk
$env:BILIUNLOCK_KS_PASS = Read-Host '本地测试 keystore 密码' -AsSecureString | ConvertFrom-SecureString -AsPlainText
$env:BILIUNLOCK_KEY_PASS = Read-Host '本地测试 key 密码' -AsSecureString | ConvertFrom-SecureString -AsPlainText
& 'D:/Tools/Android/build-tools/35.0.0/apksigner.bat' sign --ks work/signing/local-test.keystore --ks-key-alias localtest --ks-pass env:BILIUNLOCK_KS_PASS --key-pass env:BILIUNLOCK_KEY_PASS --out work/v925/build/rebuild-signed.apk work/v925/build/rebuild-aligned.apk
& 'D:/Tools/Android/build-tools/35.0.0/apksigner.bat' verify --verbose --print-certs work/v925/build/rebuild-signed.apk
```

`SmaliTool` 是本机用于生成/反汇编 DEX 的桥接器；重汇编必须用 DEX 039 / API 28，别用 API 35 输出。签名密码不要写入脚本或日志。原始样本、私有测试密钥、补丁包均被 `.gitignore` 排除。

修订最终构建的 classes36 是 8,987,924 B，SHA-256 `2b46d88311f89b32bad3c136b2a9e265139ff84f49c1322ea012e5df93f0bd52`；重建到不同文件名是正常的，若源码、编译器和工具链相同应得到同一 DEX 哈希。ZIP 归档顺序、签名时间等可能改变最终 APK 哈希，以实际重建后 apksigner verify 及 dist 记录为准。

## 行为边界

最终包修改两项本地资格/完整性谓词、一个原生证书绑定偏移、一个 RPC Network 序列化字段、实时播放 Unite 请求与回复处理。请求桥修订版已补回原始 extraContentMap(view info) 和 getDownload 副作用，但未完整复制原方法的所有分支。具体语义、动态证据和未验证条件见 [主报告](../../docs/v925-report.md)。合成受限消息测试不等于登录态真实解锁，只有匿名真实响应，报告不得写成已恢复真实 HDR/4K 播放。
