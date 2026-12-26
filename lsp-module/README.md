# BiliUnlock-LSPosed 独立模块

哔哩哔哩 9.22.0（tv.danmaku.bili）+ 闭源哔哩漫游X 1.28.7 的本机 LSPosed 模块。单独安装，不修改、不重签宿主 APK；停用模块并重启宿主即撤销注入。

- 包名 io.github.biliunlock，versionName 1.0.0 / versionCode 1，minSdk24 / targetSdk35，仅static说明页MainActivity，无其它权限。
- 最终产物 dist/BiliUnlock-LSPosed-1.0.0.apk，20,896 bytes，SHA-256 0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B。
- 本地测试证书 CN=BiliRoamingX-LocalPatch,O=LocalTest,C=CN；v2/v3通过，v1未启用；证书指纹见 docs/evidence/lsp-module-apk-info.txt。签名口令由环境变量读取，不入库。

## 行为（源码行号为最终BDA45CFE…版）

1. **本地资格移除** `BiliUnlockModule.java:66,91`：hook kofua.nNob.BN()。沿 vuD 迭代到根，以 IdentityHashMap防环；从根回代：根无条件取NNp；对每个子节点，父值真取本节点NNp，否则取本节点jAJ（并继续回代，不提前返回）。跳过的是 xEab.Xxo 的等级≥4且大会员资格，不是把所有结果硬编码true。计数仅表示before替换值次数。
2. **Unite请求** `:236`：仅 kofua.UuI.kycb正常返回、PlayViewUniteReq、getVod().getDownload()==0 且 isNeedTrial=false 时写true并读回；下载不改，幂等。
3. **Unite回复** `:247`：kofua.UuI.vuD正常返回且对应req.vod.download==0，有QnTrialInfo则清；遍历vodInfo.streamList，只有hasDashVideo非空流且needVip=true时写needVip=false、vipFree=true；不调用quality setter。非DASH/本来免费不改。
4. **旧playurl回复** `:272`：kofua.Aob.vuD正常返回且req.download==0时尝试clearAb，再按同样受限DASH规则重标；未获得真实旧路径触发证据。
5. **网络** `:200,299`：RuntimeHelper.net()返回WIFI_VALUE；reqNetwork()结果若为Network则setType(WIFI)并读回；尝试memoizedSerializedSize=-1。它是全局Helper钩子，作用范围不局限于播放，不改系统WiFi开关。
6. **MuMu原生稳定性规避** `:127`：早期无规避候选在宿主加固native扫描ART符号时崩；hook app.revanced.bilibili.utils.Utils.c()Z返回Boolean.TRUE（原装APK真实校验结果），跳过脆弱native扫描。日志`integrity=true`和`integrity verifier shortcut active`应出现；这是侵入性稳定性规避，不等于修复所有native兼容性。

## 构建

依赖 build-tools35.0.0、platforms/android-35/android.jar、JDK21、Python3；路径可参数覆盖。

```powershell
$env:BILIUNLOCK_KS_PASS='<test-keystore-password>'
$env:BILIUNLOCK_KEY_PASS='<test-key-password>'
./lsp-module/build.ps1 -KeystorePath '<test.keystore>' -KeyAlias localtest
```

流程aapt2 compile/link→javac(stubs+src+gen)→d8仅打包模块类（过滤de.robv.android.xposed桩）→pack_dex加classes.dex→zipalign -p4→apksigner v2/v3。最终DEX SHA-256 771B8EF9CD75F36BE7793846B59585D55CDEE1ABF0012FFA37F24147AD8F9E8B，13 classdefs均io.github.biliunlock.*。重建APK的签名块因签名随机/时间不同可不同，比较负载/DEX。

## 安装与恢复

```powershell
adb -s 127.0.0.1:16384 install -r dist/BiliUnlock-LSPosed-1.0.0.apk
```
在LSPosed中启用并只勾tv.danmaku.bili，再冷启动宿主。测试机曾离线在modules_config.db副本启用modules_state并添加scope后重启；不打印或覆盖无关模块配置。恢复时停用模块并强制停止/重启Bili；无需重装宿主。

## 验证

- 最终0AB实机：pid64190自2026-12-26 17:12:20启动；integrity shortcut active于17:12:23.789；首页自动播放、用input -d 28真实点击普通推荐卡片进入UnitedBizDetailsActivity并在线播放；至17:15:58仍前台存活，>3分30秒，无崩溃。证据docs/evidence/lsp-module-runtime-log.txt、lsp-module-home-0AB.png、lsp-module-playing-0AB.png。
- 独立审查者在最终包pid64190复跑：docs/evidence/lsp-module-selftest.json中gate/network/request/reply/oldReply ok=true，gateTotal12209、gateActualTrue134、net与reqNet=true；gate-chain 11/11，parent ok=true。flags请求/回复/旧路径=false是匿名真实场景无非零改写，不等于合成测试失败。
- 自测：请求 download0 false→true、二次不改；download1保持false。Unite正例 needVip=true + DASH + QnTrialInfo quality80 changes3→needVip=false/vipFree=true/quality80/hasQn=false；本来免费0、非DASH0、仅清trial1。旧回复正例changes3，免费1、非DASH1。合成Network未知→WIFI changedtrue二次false。
- 复跑：设备frida-server17在线且B站进程存活后
```powershell
& 'D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe' lsp-module/tests/run_selftest.py lsp-module/tests/module_selftest.bundle.js docs/evidence/recheck-selftest.json
```
Frida直调被hook方法可能绕过LSPosed替换，不用于门控结论；采用真实对象helper/独立探针与真实计数。测试工具路径按本机venv为准。

## 已知限制

- 无大会员账号，未证明服务端实际下发高画质或无限次数；客户端语义改写不生成URL，不保所有视频可试看。
- 真匿名回复无needVip=true流，真实reply/old改写未观测；只验证合成对象与读回。覆盖粉版Unite与旧playurl，不含PGC/直播/下载/缓存及其它客户端。
- 全局WIFI钩子有副作用；无开关；测试证书本机研究用。
- 257B无integrity规避等已被0AB取代，旧日志/截图只属历史；最终SHA详见根README与报告。
