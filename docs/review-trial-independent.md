# 无限试用画质静态集成独立审查报告

> 审查者：reviewer-trial（独立审查，未参与实现）　日期：2026-12-26
> 对象：`dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk` 及其 smali/DEX/自测证据
> 范围：只读核验构建产物、补丁、现有动态证据与文档；仅写入本报告。未修改实现或产物，未重装、未重跑 Frida。

## 1. 结论（verdict）

**有条件可交付。**

- 未发现 APK/DEX 结构、签名对齐、补丁寄存器/类型/分支或 helper 语义方面的代码 blocker。
- 已有证据足以证明：最终 APK 可验签/对齐，补丁范围仅为 6 个现有 smali 文件 + 新增 helper；最终包已安装到模拟器，helper 类在真实应用进程加载并执行，18 项合成 protobuf 断言全部通过。
- **唯一必须在交付收尾前修复的文档/清单问题**：`dist/SHA256SUMS.txt` 仍是 05:48 的旧清单，未包含新 trial APK、新自测 bundle、新自测 JSON 与新报告，却在 `docs/trial-integration-report.md` §8 声称已更新。请更新清单（或改掉该句），并把 §8 的“待审查返回后更新”替换为本审查结论。
- 真实账号/在线播放/服务端下发次数、真实请求是否命中 `UuI/Aob/HG`、设置 UI 实际显示/点击、`clearAb()` 字段级读回、网络头字节级 roundtrip 均未被动态证明；这些属于已披露的 candidate/未验证边界，不是本地静态集成失败。本报告不作“线上已无限试用高画质”的外推。

## 2. 证据（E）

### E-001 产物哈希、签名、对齐与设备安装一致性
- title: 最终 APK 验签/对齐通过，设备已安装的 base.apk 与交付文件 SHA-256 一致
- location: `dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk`; `/data/app/~~FSQCSeh7UhI0Hy3F4vhUew==/tv.danmaku.bili-c68f8NC1Y1w_dUWQtfK8Rg==/base.apk`
- repro_command:
```powershell
Get-FileHash -Algorithm SHA256 'dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk'
& 'D:/Tools/Android/build-tools/35.0.0/apksigner.bat' verify --verbose --print-certs 'dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk'
& 'D:/Tools/Android/build-tools/35.0.0/zipalign.exe' -c -p 4 'dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk'
& 'D:/Tools/Android/platform-tools/adb.exe' -s 127.0.0.1:16384 shell sha256sum '/data/app/~~FSQCSeh7UhI0Hy3F4vhUew==/tv.danmaku.bili-c68f8NC1Y1w_dUWQtfK8Rg==/base.apk'
```
- raw_excerpt:
```text
SHA256 trial APK = cf2c8b92aa7ff6912d08c91a2f6e6e9e3fda7fa4348ba4a9dd9b24a3bcdcdccc; size = 263756206
Verified using v2 scheme: true; Verified using v3 scheme: true; Number of signers: 1
certificate DN: CN=BiliRoamingX-LocalPatch, O=LocalTest, C=CN
certificate SHA-256: c18e2629056613af358a52df20ff279860e089f8a1cce3aebfbeb1e52ee61f5d
zipalign_exit=0
device base.apk sha256 = cf2c8b92aa7ff6912d08c91a2f6e6e9e3fda7fa4348ba4a9dd9b24a3bcdcdccc
device package: versionName=9.22.0 versionCode=9220300 minSdk=24 targetSdk=35 lastUpdateTime=2026-12-26 06:24:21
```
- 备注：原包 SHA-256 `23f8d5ca...0e0d78`，旧 gateoff 基线 `a8e474ca...e512eb`；均与旧记录一致。设备安装的 APK 字节哈希等于最终交付包，自测 JSON mtime 06:28:46 晚于安装时间 06:24:21，安装来源与自测对象一致。

### E-002 ZIP 条目差异与顺序
- title: 相对旧 gateoff 基线，除 classes35.dex 外无共享条目元数据变化；新增 classes41.dex 与 3 个签名文件
- location: 三个 APK 的 ZIP central directory / entry payload
- repro_command:
```powershell
@'
import zipfile, os
apks={'orig':'samples/Bili-v9.22.0-x1.28.7@bb_show.apk','base':'dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff.apk','new':'dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk'}
zs={k:zipfile.ZipFile(v) for k,v in apks.items()}
# 逐条比较 CRC/file_size/compress_size/type/flags/date/attrs；并比较共享条目解压后 bytes
'@ | python -
```
- raw_excerpt:
```text
orig entries=24803; gateoff entries=24803; trial entries=24807; duplicates=0; trial ZipFile.testzip()=None
orig->trial added: META-INF/LOCALTES.RSA, META-INF/LOCALTES.SF, META-INF/MANIFEST.MF, classes41.dex; removed: []
gateoff->trial added: 同上; removed: []; shared entries changed: only classes35.dex (CRC, file_size, compress_size)
shared payload byte diffs excluding classes35.dex: []
classes41.dex index=3915, immediately after classes40.dex index=3914; shared entry order preserved
trial stored (uncompressed) entries with data offset % 4 != 0: 0
classes35.dex: size 9669820 -> 8983916, CRC 477891873 -> 117736974; trial compress_size 3919231
classes41.dex: compress_type=0, flag_bits=0, file_size=compress_size=2752, CRC=0xb0f45f87, external_attr=0x81a40000
```
- 补充：相对**原始包**比较时，除 classes35.dex 外所有共享条目 CRC 与 file_size 相同，但 6552 个条目（含非 dex 资源）的 compress_size 与原包不同、20853 个条目 external_attr 被归一化。这是旧 gateoff 基线构建时 Python 重写 ZIP 造成的既有差异；相对旧 gateoff 基线，本轮 trial 构建没有新增这类变化。

### E-003 DEX 头/校验/计数与解析器验收
- title: 两个新 DEX 均为 DEX 037，adler32/SHA-1 自洽，新 classes35 未越 method_ids 上限
- location: `work/trial-integration/build/classes35.dex`, `work/trial-integration/build/classes41.dex`, 最终 APK 内同路径
- repro_command:
```powershell
& 'D:/Tools/Android/build-tools/35.0.0/dexdump.exe' -f 'work/trial-integration/build/classes35.dex' > $null; $LASTEXITCODE
& 'D:/Tools/Android/build-tools/35.0.0/dexdump.exe' -f 'work/trial-integration/build/classes41.dex' > $null; $LASTEXITCODE
Get-FileHash -Algorithm SHA256 'work/trial-integration/build/classes35.dex','work/trial-integration/build/classes41.dex'
```
- raw_excerpt:
```text
classes35.dex: size 8983916; sha256 99233777bd069005b00fc4f92374a210801e51f56843d2a5863bbd35db370be7
  magic dex\n037\0; checksum 0xc9641347 adler_ok=True; sha1_ok=True; header_size=112; file_size==len
  string_ids=54813; type_ids=23465; proto_ids=15818; field_ids=38886; method_ids=65496; class_defs=12347
  zip payload == build file == evidence/classes35.trial.dex; dexdump35_exit=0
classes41.dex: size 2752; sha256 d6486b43e1e6b677a824bfffb6aeb4aab14a3a6500775065ce1507fbee7bfc2e
  magic dex\n037\0; checksum 0x7a02e6ac adler_ok=True; sha1_ok=True; header_size=112; file_size==len
  string_ids=54; type_ids=23; proto_ids=17; field_ids=2; method_ids=31; class_defs=1
  zip payload == build file == evidence/classes41.trial.dex; dexdump41_exit=0
```
- 备注：原包与旧基线中 classes6.dex、classes14.dex 的 method_ids 本来就是 65,536；本轮 classes35 从 65,492 增至 65,496，未越 65,536，classes41 为 31。新 classes35/classes41 比原包小得多但 dexdump 解析正常且类数不变。

### E-004 全量 smali 树 diff 与补丁静态核验
- title: 独立重新解码原始 classes35.dex，12347 个 smali 中恰好 6 个现有文件有改动；无遗漏/增删/误改
- location: `work/trial-integration/smali35` vs 临时新鲜 decode；`work/trial-integration/orig-smali`
- repro_command:
```powershell
$tmp = Join-Path $env:TEMP ('review-trial-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $tmp | Out-Null
& java -Xmx2g -cp 'work/trial-integration;D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar' SmaliTool decode 'samples/Bili-v9.22.0-x1.28.7@bb_show.apk' classes35.dex $tmp
# Python：比较 $tmp 与 work/trial-integration/smali35 下全部 *.smali 的文件名集合与逐字节内容；随后删除 $tmp
```
- raw_excerpt:
```text
decode_exit=0; decoded_count=12347; patched_tree_count=12347; only_decoded=[]; only_patched=[]
byte_diff_count=6; text_diff_count=6
DIFF app/revanced/bilibili/settings/fragments/CustomizePlayerFragment.smali
DIFF kofua/Aob.smali
DIFF kofua/HG.smali
DIFF kofua/OIi.smali
DIFF kofua/UuI.smali
DIFF kofua/nNob.smali
jnjb_identical=True; orig-smali 的 7 个原始备份均逐字节等于新鲜 decode
```
- 补丁静态复核：
  1. `nNob.BN()` `.locals 1`：父 `vuD` getter 为 false 时仍 `goto :goto_0` 返回实际值；否则经 `goto :cond_1` 直接返回默认值，跳过 `xEab.Xxo()` 资格分支。父开关判断保留。
  2. `UuI.kycb` `.locals 2`：`p1` 方法开头已 `check-cast` 为 `PlayViewUniteReq`，在返回 null 前调用 `markNeedTrialUnite(p1)` 类型合法。`UuI.vuD` `.locals 24`：`v17` 在 `if-eqz v17, :cond_72` 保护下为非空 `PlayViewUniteReply`，`if-nez v0, :cond_72` 的 fallthrough 即 `download==0`；`invoke-static/range {v17..v17}` 单寄存器 range 调用合法，位置在 `getPlayArc` 前。
  3. `Aob.vuD` `.locals 3`：`p3` 已 cast 为 `PlayViewReply` 且前有非空判断；`if-nez p0, :tq_old_skip` 在 `download!=0` 时跳过 helper，`download==0` 时执行 `makeVipFreeOld(p3)`；随后原有 `if-nez p0, :cond_0` 行为未变。分支方向正确。
  4. `HG.BN()` `.locals 15`：调用点 `v0` 为 `RuntimeHelper.reqNetwork()` 返回值或新 `Network()`，类型与非空来源正确；helper 自身也判空；随后原 `toByteArray()` 仍从 `v0` 调用。
  5. `CustomizePlayerFragment.onCreatePreferences` `.locals 2`、实例方法参数 `p0..p2`：`const/4 p2, 1` 合法，紧接着作为 `setVisible(Z)` 的 boolean 参数；后续 `p2` 在再次使用前被 `sget-object p2, Lkofua/XSo;->jAJ` 重新定义，无活跃值问题。
  6. `OIi.run()` `.locals 23`：把 `kycb` 比较后的 `move-result v6` 改为 `const/4 v6, 0`，丢弃比较结果；随后 `if-nez v6, :cond_33` 恒不跳转，因此不再把 `trial_vip_quality` 从候选列表剔除；后续重新装载 key 并保留 `support` 特判。忽略非 void invoke 返回值合法。
  7. `kofua/jnjb.smali` 未修改；`VDkb` 初始化（约 932–946 行）确为 `trial_vip_quality`、默认值位为 0。`TrialQuality.isEnabled()` 通过 `jnjb.VDkb.BN()`→Boolean 读取。
  8. 补丁脚本/归档与任务描述中的“7 个文件修改”差异：实际是 **6 个现有文件修改 + 1 个新 helper 类**；`jnjb.smali` 只在备份清单中，逐字节未改。现有实现报告与 `patches/trial/README.md` 均写“六个文件”，与实物一致。

### E-005 现有动态自测证据（只读复核，未重跑）
- title: 最终进程内自测 JSON 为 ok=true、18/18 checks=true、0 errors；产物副本与入口/bundle 一致
- location: `work/trial-integration/build/integration-selftest.json`, `evidence/trial-integration-selftest.json`, `work/trial-integration/frida_integration_entry.js`, `dist/frida-trial-integration-selftest.bundle.js`
- repro_command:
```powershell
# 复核 JSON 与副本（reviewer 实际执行）
@'
from pathlib import Path; import json, hashlib
x=json.loads(Path('work/trial-integration/build/integration-selftest.json').read_text(encoding='utf-8'))
print(x['ok'], len([k for k in x['checks'] if not k.endswith('_detail')]), x['errors'], x['pid'], x['attempt'])
print(Path('work/trial-integration/build/integration-selftest.json').read_bytes()==Path('evidence/trial-integration-selftest.json').read_bytes())
'@ | python -
# 实现方已运行过的自测入口（供复现；reviewer 本次未重跑）
& 'D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe' work/trial-integration/run_integration_test.py work/trial-integration/frida_integration_bundle.js work/trial-integration/build/integration-selftest.json
```
- raw_excerpt:
```text
json_ok=True; checks_count=18; all_true=True; errors=[]; warnings=None; frida_messages=[]; pid=27157; attempt=1
build JSON == evidence/trial-integration-selftest.json (sha256 prefix e3a8a4d81d4ad0a7)
work bundle == dist/frida-trial-integration-selftest.bundle.js (sha256 prefix 6c320bc5ec69ce4c); bundle 含 trial-integration-selftest-1 / TrialQuality / 4 个 helper 调用名
loaded_class=kofua.TrialQuality; original_pref=false; xEab_Xxo=false
OFF: isEnabled=false; req isNeedTrial=false; unite 前后 hasQnTrialInfo=true, needVip=true, vipFree=false, quality=80
ON: request download=0 -> isNeedTrial=true; download=1 -> false
ON: unite hasQnTrialInfo=true->false; dash0 needVip true->false; vipFree false->true; quality 80 保持; nonDash false/false 保持; streamCount=2
ON: old playurl needVip true->false; vipFree false->true; quality 64 保持；OFF old unchanged
network: NT_UNKNOWN ->(ON) WIFI; OFF 保持 NT_UNKNOWN; gateoff pref true readback=true; restored_original_pref=false
unite_on_serialized_bytes='object' (仅调用成功，无长度/无字节断言)
```
- 评价：该证据**足够**证明最终安装包进程内 `kofua.TrialQuality` 可由应用类加载器发现且四个核心 helper 的合成消息语义、开关 OFF/ON、download 门控、gateoff 读回确实执行成功（tests 直接 `Java.use` 并调用 helper，不是旧 Frida 原型 hook）。它**不足以**证明 patched 的 `UuI/Aob/HG/OIi/CustomizePlayerFragment` 调用点在真实业务流程被走到，也不足以证明服务端效果。

## 3. 结论分级（F）

### F-001　validated　构建/签名/对齐与 ZIP 完整性
- evidence_ids: [E-001, E-002, E-003]
- confidence: high
- repro_steps: E-001 验签/对齐/哈希；E-002 逐条比较 ZIP；E-003 dexdump 与 DEX 校验。
- 结论：最终 APK 可作为本地测试签名包交付；除目标 classes35 替换、classes41 插入及签名元数据外，没有额外载荷/条目改动；设备安装包与最终交付包哈希一致。

### F-002　validated　静态补丁范围、寄存器/类型/分支与 helper 语义
- evidence_ids: [E-003, E-004]
- confidence: high
- repro_steps: 新鲜解码原始 classes35 并全树比较；逐方法阅读 6 处 diff 与 helper smali；复核 `VDkb` 默认值与 `nNob.BN` 逻辑。
- 结论：六处修改与目标语义一致，未发现误改、越界 method_ids、非法寄存器类型或 `Aob` 分支反向；helper 在 OFF 时保持不变、仅在 ON 时生效，仅处理 flagged DashVideo，quality 保持不变，`clearAb()` 在 ON 路径被调用。

### F-003　validated（仅 helper 合成自测）　真实进程类加载与 helper 语义
- evidence_ids: [E-001, E-005]
- confidence: high
- repro_steps: 设备 base.apk 哈希等于最终包；审阅已执行 JSON 18 项断言与 runner/entry 源码；必要时用 E-005 命令重跑。
- 结论：最终安装包进程内 helper 可加载与执行；OFF/ON、请求 flag、download 门控、Unite/旧回复字段、Network WIFI、gateoff pref true 读回均通过。

### F-004　candidate　真实播放业务端到端未验证
- evidence_ids: [E-004, E-005]
- confidence: medium（静态接入位置成立，但未实际走链）
- 未覆盖：真实登录账号与大会员/试用资格；真实视频播放是否实际走到 `UuI.kycb/vuD`、`Aob.vuD`、`HG.BN`；实际出站 `x-bili-network-bin` 字节与抓包；服务端是否下发试用流、高画质流及次数是否“无限”；`UuI/Aob/HG` 的 patched 调用点是否会因运行时前置条件被绕过。

### F-005　candidate　设置 UI 未动态验收
- evidence_ids: [E-004]
- confidence: medium
- 静态上两处隐藏解除调用方向合理，但未做设置页进入、搜索“无限试用会员画质”、点击开关、杀进程重启后的可见/持久化截屏或 UI dump；不把静态补丁等同于实际显示验收。

### F-006　candidate　旧 PlayViewReply.clearAb 与网络字节级读回未验证
- evidence_ids: [E-005]
- confidence: medium
- 自测 `mkOld` 未构造非空 `Ab`，只验证 DASH 字段；`clearAb()` 执行不抛异常不等于具体 `ab_`/has bits 已读回清空。`toByteArray()` 仅返回 object，未解析字节断言 `network.type==WIFI`，也未做 OFF/ON 字节级 roundtrip。

## 4. 多 dex 兼容性评估

- `classes41.dex` 是合法 DEX 037（adler/SHA-1 自洽、31 method_ids、1 class），紧跟 `classes40.dex`，命名符合 Android 多 dex 发现规则；`minSdkVersion=24`、原包已有 40 个 dex，ART 原生多 dex 已有基础。
- 动态上 `Java.use('kofua.TrialQuality')` 成功且 helper 方法调用到 classes35/其他 dex 的 `jnjb`、protobuf 类并读回，说明应用类加载器能看到并执行 classes41。
- 剩余风险：本轮自测没有实际驱动 classes35 内 patched 调用点去 `invoke-static ... Lkofua/TrialQuality;`，因此“classes35→classes41 的直接调用解析”只有静态/同 classloader 证据，无真实调用栈证据；风险低，但应保留为 F-004 的未覆盖项。未发现需要修改多 dex 结构的技术 blocker。

## 5. 文档与披露核对

- `README.md` 与 `docs/trial-integration-report.md` §6 已如实写明：仅合成 protobuf 自测；未做真实账号/播放/抓包、UI 未截屏、`clearAb` 字段未读回、网络头未抓包、整 dex 重汇编回归面有限、服务端不自证；报告把 UI/真实链路标为 candidate、线上效果标为 unverified，方向正确。
- `docs/trial-integration-report.md` §3.2/E-T 写“六个现有 smali 文件修改”与实物一致；§4.2 “原始非 dex 条目全部 CRC/大小一致”按 CRC/file_size 成立，但如需严格可补一句“6552 条目的压缩后大小因 ZIP 重写而变，相对旧 gateoff 基线仅 classes35 变更”。
- **待收尾**：`dist/SHA256SUMS.txt` 仍是旧 6 行（无 trial APK、无新 bundle、无新 JSON/报告）；`docs/trial-integration-report.md` §8 仍写“结论：待审查返回后更新”。这两项应在最终交付前同步。

## 6. 必须修复项（收尾前）

1. 更新 `dist/SHA256SUMS.txt`，至少加入新 trial APK（`cf2c8b92...3bcdcdccc`）、`frida-trial-integration-selftest.bundle.js`、`evidence/trial-integration-selftest.json`、`docs/trial-integration-report.md` 的 SHA-256；或删掉报告中“总索引已更新”的表述。
2. 把 `docs/trial-integration-report.md` §8 的审查占位行更新为本报告链接与 verdict；最终交付说明保留未验证边界，不外推线上有效。

## 7. 建议项（不阻塞本地静态集成交付）

1. 增加一次**调用点级**动态验证：在真实进程中对 `UuI.kycb`、`UuI.vuD`、`Aob.vuD`、`HG.BN` 注入合成消息/参数并调用原方法（或 hook 替换内部依赖后触发），确认新插入的静态调用确实执行、参数类型正确、结果字段读回；这能把 F-004 的静态接入提升到 validated。
2. 扩展 Frida 自测：构造带非空 `Ab` 的旧 `PlayViewReply`，读回 `hasAb()`/字段；构造非 DASH 但 `needVip=true`、DASH 但 `needVip=false`、null `streamInfo/vodInfo`、空 streamList 等边界；`Network.toByteArray()` 用生成 parser 或反射解析 `type` 做字节级断言。
3. 用 scrcpy/UI dump 做设置页冒烟：进入「哔哩漫游X → 自定义播放器 → 实验性」、搜索 `无限试用会员画质`、开关 OFF/ON 并重启验证持久化与默认 false；留存截图或 XML。
4. 若条件允许，用测试账号做一次真实在线播放 + Moss/gRPC 抓包核对请求 flag 与响应流；在缺少真实账号/抓包条件的环境保持 F-004/F-T05 为 candidate/unverified。
5. 归档完整可重放构建命令时给出 apktool.jar 版本/哈希与 JDK 版本，便于复现 DEX 037 重汇编差异（本审查已用同环境独立解码并全树比对，未发现静态误改）。

## 8. 自检声明

- 所有静态/哈希/ZIP/DEX/全树 diff 结论来自本审查实际执行的只读命令；E-005 的动态结果来自已存在的最终包自测记录及设备安装哈希交叉核对，本次未重跑动态测试。
- 未修改任何实现脚本、smali、DEX、APK、证据 JSON；只在用户指定位置写入本报告。
- 本报告不外推真实账号、服务端下发次数或线上高画质效果。
