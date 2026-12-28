# 本轮虚拟机运行期观测（2026-12-28）

## 环境与完整性

- 设备：MuMu，adb serial `127.0.0.1:16384`，Android 15，`ro.product.cpu.abilist=x86_64,arm64-v8a,x86`（x86_64 宿主与 Houdini 转译），720×1280。宿主显示布局可能变化；本轮应用位于 WindowManager 虚拟屏 41，触摸命令必须使用 `input -d 41`。补取的进程/属性/ABI/Activity 快照见 [设备快照](device-check-20261228.txt)。
- 安装包：`/data/app/~~W79F91gzaX3p1MxPgD6JYQ==/tv.danmaku.bili-U9JKQV2-iS0f1U4X_hQsRg==/base.apk`；设备内 `sha256sum` = `47ebdefc4c7b1d0222c72b2d13d3ad6f7e6cd2a3c1e56b14f243cf3b6e81341a`，与发布研究 APK 一致。PID 53026，未登录游客；frida-server-17 为 root 调试服务。
- 以下 Frida 是附加在宿主桥日志之外的第二观察者，不应当成完全无注入的纯净测量；纯净最终包的既有证据仍是 `evidence/v925/final-clean-runtime.txt`。本轮没有生成或安装新的 APK，也没有改写最终交付包。

## E-DT-001 真实 UGC 播放的桥接日志

从 `adb logcat -d --pid=53026 -v time` 过滤 `BRIDGE_|Fatal signal|VerifyError`，原始进程输出摘录：

归档的完整过滤输出是 [logcat-deep-filtered-20261228.txt](logcat-deep-filtered-20261228.txt)（35 行，SHA-256 `df0c779d07339f8d9602450e2f0610c55c14e6e29fc588ce5fbd9dc4e883e070`），下面是其中三组目标播放的逐字摘录。该输出来自 12:09:40 对同一 PID 仍存活的环形缓冲区的事后快照（1411 行未过滤原文保留于忽略目录 `work/v925/deep-test/logs/logcat-deep-pid53026-unfiltered.txt`，SHA-256 `2fa885ed751f268e4c4bedb4d6d16fd6b4be4a859b5b917cf133db023676e25f`），没有历史过滤命令的 stdout 文件。完整过滤输出还包括 11:30:19–11:30:28 的四组同格式往返；全窗口无 `Fatal signal`/`VerifyError` 文本，不能据此断言全设备或全时段无崩溃。

```text
12-28 11:46:41.220 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ vod=true
12-28 11:46:41.228 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_OK trial=true fnval=85972 fourk=true
12-28 11:46:41.234 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_COMPAT extraSet=true download=0
12-28 11:46:41.366 E/BiliRoamingX-Unlock(53026): BRIDGE_RXI_ENTRY
12-28 11:46:41.381 E/BiliRoamingX-Unlock(53026): BRIDGE_REPLY_OK hasQn=false cleared=false total=5 media=2 changed=0
12-28 11:47:43.177 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ vod=true
12-28 11:47:43.196 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_OK trial=true fnval=85972 fourk=true
12-28 11:47:43.202 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_COMPAT extraSet=true download=0
12-28 11:47:43.310 E/BiliRoamingX-Unlock(53026): BRIDGE_RXI_ENTRY
12-28 11:47:43.338 E/BiliRoamingX-Unlock(53026): BRIDGE_REPLY_OK hasQn=false cleared=false total=5 media=2 changed=0
12-28 11:51:53.621 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ vod=true
12-28 11:51:53.630 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_OK trial=true fnval=85972 fourk=true
12-28 11:51:53.635 E/BiliRoamingX-Unlock(53026): BRIDGE_REQ_COMPAT extraSet=true download=0
12-28 11:51:53.730 E/BiliRoamingX-Unlock(53026): BRIDGE_RXI_ENTRY
12-28 11:51:53.755 E/BiliRoamingX-Unlock(53026): BRIDGE_REPLY_OK hasQn=false cleared=false total=6 media=3 changed=0
```

解释：11:46 的点击对应三体 IF 线互动视频；11:47 点击推荐卡进入《解剖坚果墙后，我们才知道它为什么流泪...》视频详情，后续到 11:51 的点击进入其他 UGC 页面（Activity 为 StoryTransparentActivity）。请求在真实业务路径被写入 trial/fnval/fourk，宿主随后实际收到回复；三次回复均没有 QnTrialInfo、没有满足条件的受限 DASH 流，因此 changed=0，不应当把 changed=0 说成“跳过桥接”或“已经解锁真实付费流”。

## E-DT-002 截图与 UI 树的可见性边界

本轮 adb `screencap` 的 `ctrl.png`/`current.png` 均为 720×1280、6358 B、仅 1 种颜色、像素最大值 0（PIL `getbbox()=None`），无法用画面证明清晰度或试看提示是否消失。`ui-home.xml`、`ui-controls*.xml`、`ui-normal.xml`、`ui-quality-attempt.xml`、`ui.xml`、`ui2..5.xml` 共 10 份 UI 树均没有“清晰度/画质/4K/HDR/高帧率/杜比”等文本；它们能确认部分页面标题/合集文本，不能证明存在或成功点击画质按钮。完整逐文件指标见 [截图与 UI 指标](screenshot-ui-metrics-20261228.txt)；原始 PNG/XML 保存在忽略目录 `work/v925/deep-test/`。补采时的前台 Activity 另见 [设备快照](device-check-20261228.txt)（仅作活动存在佐证，不重建 11:51 的完整任务栈）。

## E-DT-003 K 协议模型的静态存在与运行期缺失

原始样本全部 41 个 DEX 的扫描及反编译（未改 DEX）确认：

- `classes22.dex`：`com.bapis.bilibili.playershared.KStreamInfo`，`@Serializable`，通过 `kotlinx.serialization.protobuf` 序列化；`getNeedVip()`、`getVipFree()`、`getNeedLogin()`、`getQuality()` 真实存在。字段 f、n、g 分别保存 needVip/vipFree/needLogin。
- 类中还保留旧 `com.bapis.bilibili.app.playurl.v1.KStreamInfo` 与 `QnGroup` 等同类，因此不能把全 DEX 中某个字符串命中当成真实执行路径。
- 跨引用显示 Kotlin 模型并非纯配置：`com.bilibili.ship.theseus2.united.page.videoquality.QualityStrategyService`、`TheseusPlayerQualityService`、`StoryQualityService` 等候选消费者引用这些 getter。这只证明潜在可达性，不证明匿名当前播放路径实例化或调用了它。

运行期观测（被动探针，仅替换 getter/构造入口为记录代理后调用原实现）：

1. [getter 探针](kstreaminfo-getter-probe-20261228.json)：在 PID 53026 成功解析并挂接 `getNeedVip/getVipFree/getNeedLogin/getQuality`，`HOOK_OK=4` 表示四个 getter 各一个有 overload 的目标；`CTORS count=1` 是元数据记录，`CTORS detail=3` 表示挂接了 KStreamInfo 的 3 个构造器。`SCAN_TOTAL` 的计数为 19（19 轮 Java.choose），每次记录的 detail 为 0；记录器对每种事件最多保存 10 条 samples，因此 JSON 只列前 10 次扫描，完整轮数由 counts.SCAN_TOTAL 给出。counts 中不存在 getter 名称、`CTOR_0/1/2` 或 `INSTANCE` 键，即没有对应的回调命中；探针结束时宿主仍存活。
2. [实例对照](model-instance-scan-20261228.json)：同一进程内解析并挂接 KStreamInfo（3 个构造器）与 KVideoVod（4 个构造器）；这次的事件表只保存解析/挂接记录，未出现任何 `CTOR ...` 命中行。Java.choose 的一次快照显示旧 `PlayViewUniteReply` 有 2 个活实例，而 KStreamInfo、KVodInfo、KVideoVod、KQnGroup、QnGroup 均为 0。该脚本没有为 KVodInfo、KQnGroup、QnGroup 挂构造器；它们的结果仅是实例计数。

边界：Java.choose 只按精确运行时类统计当前可达实例，不覆盖已被回收的对象、其他类加载器或未触发功能；触摸坐标测试未成功稳定打开独立清晰度菜单。因此结论是“在已测匿名 UGC/互动/故事路由未观察到 K 模型实例或 getter 调用”，不是“K 系列代码在登录会员/其他播放器/清晰度弹窗永不执行”。因此没有把未经验证的 K 类改写塞进交付 APK。

## 复现入口

```powershell
adb -s 127.0.0.1:16384 shell sha256sum /data/app/~~W79F91gzaX3p1MxPgD6JYQ==/tv.danmaku.bili-U9JKQV2-iS0f1U4X_hQsRg==/base.apk
adb -s 127.0.0.1:16384 logcat -d --pid=53026 -v time | Select-String 'BRIDGE_|Fatal signal|VerifyError'
# 指标脚本（Pillow；原始截图和 UI XML 在忽略目录 work/v925/deep-test）
& 'D:/Tools/python/python.exe' work/v925/deep-test/summarize_evidence_png_xml.py
# 探针在本地忽略目录 work/v925/deep-test，需 frida-java-bridge + frida-compile；仅作观察
& 'D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe' work/v925/deep-test/run_kprobe.py 53026 40
& 'D:/OpenCode Workspace/reverse-lab/toolchain/venv/Scripts/python.exe' work/v925/deep-test/run_kscan.py 53026 45
```

Houdini/模拟器转译和重签环境不等于真实 ARM64 设备；动态结论只适用于本机这一轮。
