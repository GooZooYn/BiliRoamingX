# Frida 原型：无限试用画质 0.1

文件：
- `trial_vip_quality.js`：实际编译通过的源码；`require` 的 `frida-java-bridge` 路径指向本机既有工具链。
- `../dist/frida-trial-vip-quality.bundle.js`：自包含编译产物，可直接作为 Frida script 加载，无需目标机装 npm。

## 做什么

1. `kofua.xEab.Xxo()` 强制返回 true（运行时去除原包的资格总闸；已安装 gateoff APK 也可叠加）。
2. `PlayViewUniteReq.getVod()` hook：把 `VideoVod.isNeedTrial_` 写为 true。
3. `PlayViewUniteReply.getVodInfo()` 与 `parseFrom` hook：清空 `qnTrialInfo`；对 `hasDashVideo()` 的 `StreamInfo`，若 `needVip=true` 则写 `needVip_=false, vipFree_=true`。旧 `app.playurl.v1.PlayViewReply` 预留相似处理。
4. RPC：`ping()` 返回版本；`report()` 返回计数/样本/错误；`selftest()` 在进程内构造合成 protobuf 消息并触发 hook，返回 `ok/reply_ok/request_ok/counters/errors`。

## 用途与验证状态

- 已在 Android 15 MuMu x86_64、tv.danmaku.bili 9.22.0、BiliRoamingX 1.28.7 gateoff 重签包、PID 47376 上加载并执行 `selftest`，结果 `ok:true, errors:[]`：对含 `QnTrialInfo` 与一个 flagged DASH 流的合成回复、裸请求，触发 hook 后计数为 requestGetVod=1/requestFlagSet=1/uniteParsed=1/uniteTrialInfoCleared=1/uniteDashStreams=1/uniteFlagged=1/uniteChanged=1，即请求标志写入、清 trialInfo、反射写私有字段的调用路径执行且无异常。`ok` 只看计数；自检未在变异后 getter 读回复核，未调用 parseFrom，未测旧 UGC/PGC。证据 `../evidence/trial-selftest.json`。
- **合成自测不是线上验收**。未登录真实账号，未进入实际播放页面，未抓真实 PlayViewUnite 响应；因此不能保证高画质试用已生效。
- 当前未实现：`x-bili-network-bin` WIFI 头改写；请求 hook 对真实序列化路径的覆盖确认；有效 VIP/非下载/试用开关门控；PGC/番剧、多 PGS、旧播放器及旧 UGC 分支、UI 徽章改写；持久化集成到 APK。
- 安全/行为偏差：脚本无有效大会员、非下载门控，会对所有匹配 Unite（预留旧 UGC）回复执行变异，可能改到付费/下载展示语义；全局 hook `Xxo()=true` 比仅改 `nNob` 的 APK 补丁更宽，可能带到其它调用点。因此只是研究脚本，不能作为稳定成品或把合成自测归因于 APK 补丁。
- 原型仅附加到活的 app 进程，重启失效。不要把它描述成已经可用的“无限大会员画质”。

## 运行

主机 Python 需安装 `frida` 17.x；设备需 root 并运行匹配版本 `frida-server`。

```powershell
# 取得 PID 后，自检并写 JSON
python scripts/frida_rpc.py 47376 dist/frida-trial-vip-quality.bundle.js selftest evidence/trial-selftest.json
# 或加载后持续采样；最后一个参数可选，作为触发命令在加载后执行
python scripts/frida_trial_runner.py 47376 dist/frida-trial-vip-quality.bundle.js work/dynamic/trial-active-report.json 20
```

有真实账号时：加载后播放一个带会员清晰度试用的视频，查看 `report().counters` 的 `requestGetVod/requestFlagSet/uniteParsed/uniteFlagged/uniteChanged` 是否随播放增长；用 logcat/抓包核对请求的 `isNeedTrial`、响应 `qnTrialInfo`、DASH `StreamInfo` 及服务端实际返回的 stream。当前脚本没有 WIFI 头改写，服务端是否给流未知。

## 源码编译

本次使用 Node 版 `frida-compile` 19.1.0 + `frida-java-bridge` 7.0.13：

```powershell
node D:\DSH Workspace\chat\member-demo-vip\frida\agent\node_modules\frida-compile\dist\cli.js frida/trial_vip_quality.js -o dist/frida-trial-vip-quality.bundle.js
```

在其他机器重建源码时，把源码 `require(...)` 改为你本地 `frida-java-bridge` 模块路径或包名后同样编译。
