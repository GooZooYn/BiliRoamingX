# 无限试用会员画质静态集成补丁（TrialQuality）

本目录保存把该功能重新接回闭源 `BiliRoamingX 1.28.7` 的 smali/构建工具源码；产物与完整证据在 `dist/`、`evidence/`，叙述见 `docs/trial-integration-report.md`。

## 文件

- `helper-smali/kofua/TrialQuality.smali`：新增 helper 类的完整 smali（`isEnabled`、`markNeedTrialUnite`、`makeVipFreeUnite`、`makeVipFreeOld`、`forceWifiIfTrial`），独立编到 `classes41.dex`，避免 `classes35.dex` 的 method_ids 越界。
- `apply_trial_patches.py <work/trial-integration>`：从 `orig-smali/` 原始反编译快照恢复，再对 `smali35/` 应用 6 个文件补丁；幂等可重放。
- `SmaliTool.java`：使用 apktool.jar 内 dexlib2 对指定 dex 反编译/汇编（`decode <apk> classes35.dex <outDir>`；`assemble <smaliDir> <out.dex> 24`）。
- `frida_integration_entry.js` / `run_integration_test.py`：真实进程内对 helper 做合成 protobuf 自测的源码与启动附加运行器；已编译 bundle 为 `dist/frida-trial-integration-selftest.bundle.js`。
- 打包脚本在 `scripts/build_apk_trial.py`。

## 重建步骤（工作目录为仓库根）

```powershell
# 1) 解出原包 classes35.dex 并用 SmaliTool 反编译到 work/trial-integration/smali35（已有原始快照则跳过）
& javac -encoding UTF-8 -cp "D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar" -d work/trial-integration patches/trial/SmaliTool.java
& java -Xmx3g -cp "work/trial-integration;D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar" SmaliTool decode samples/Bili-v9.22.0-x1.28.7@bb_show.apk classes35.dex work/trial-integration/smali35
# 2) 首次需保存原始 smali 到 work/trial-integration/orig-smali/<相对路径>；之后补丁脚本自动恢复并重放
& D:/Tools/python/python.exe patches/trial/apply_trial_patches.py work/trial-integration
# 3) 以 API24 汇编，产出 DEX 037
& java -Xmx3g -cp "work/trial-integration;D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar" SmaliTool assemble work/trial-integration/helper-smali work/trial-integration/build/classes41.dex 24
& java -Xmx3g -cp "work/trial-integration;D:/OpenCode Workspace/reverse-lab/toolchain/apktool.jar" SmaliTool assemble work/trial-integration/smali35 work/trial-integration/build/classes35.dex 24
# 4) 重写 zip、zipalign、本地测试证书签名（口令由环境变量 KEYSTORE_PASSWORD 提供，alias localtest）
& D:/Tools/python/python.exe scripts/build_apk_trial.py samples/Bili-v9.22.0-x1.28.7@bb_show.apk work/trial-integration/build/classes35.dex work/trial-integration/build/classes41.dex work/trial-integration/build/app-raw.apk
& "D:/Tools/Android/build-tools/35.0.0/zipalign.exe" -f -p 4 work/trial-integration/build/app-raw.apk work/trial-integration/build/app-aligned.apk
& "D:/Tools/Android/build-tools/35.0.0/apksigner.bat" sign --ks work/signing/local-test.keystore --ks-pass env:KEYSTORE_PASSWORD --key-pass env:KEYSTORE_PASSWORD --ks-key-alias localtest --out "dist/Bili-v9.22.0-x1.28.7@bb_show-gateoff-trial.apk" work/trial-integration/build/app-aligned.apk
```

注意：apktool 的 `Opcodes(35)` 在本环境产出 header 与 build-tools 不兼容的 DEX 041；以 `api=24` 产出与原包一致的 DEX 037。`apply_trial_patches.py` 要求工作根已有 `orig-smali` 原始快照；若从头重建，把反编译后的目标文件按原相对路径备份到该目录。

## 自测

```powershell
& D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe patches/trial/run_integration_test.py dist/frida-trial-integration-selftest.bundle.js evidence/trial-integration-selftest.json
```

运行前确认测试包已安装、`frida-server` 在线、设备序列号为 `127.0.0.1:16384`。脚本在启动窗口中附加并检查 helper 类加载、开关 OFF/ON、请求/回复字段、WIFI 类型与 gateoff 读值。它只验证本地客户端语义，不能证明线上一定下发试用流或高画质。