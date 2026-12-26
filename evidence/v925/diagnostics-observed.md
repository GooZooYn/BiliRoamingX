# v9.25.0 / x1.28.8 运行时诊断摘录

设备：MuMu 127.0.0.1:16384，Android 15 x86_64。以下为 adb logcat -v threadtime -s BiliRoamingX-Unlock:I 的实际输出摘录；不同pid对应多次重新安装/诊断构建，不合并为同一进程。

## 最终候选(F1F6…)原始启动
设备已安装base.apk sha256 f1f674c0673eb5717d3e9a99cc6cb9266612cf6cab57dabaa7df65cd876caa81，与dist一致。
pid42927 存活；日志：
12-27 06:16:56.869 42927 43238 I BiliRoamingX-Unlock: ENTER_NETWORK
12-27 06:16:56.869 42927 43238 I BiliRoamingX-Unlock: WIFI_NULL_GUARD

## 分支诊断构建(AA1A5178…)在真实视频播放时
pid13074 存活，点击第二条推荐视频后：
12-27 06:07:01.181 13074 13170 I BiliRoamingX-Unlock: ENTER_MARK
12-27 06:07:01.181 13074 13170 I BiliRoamingX-Unlock: MARK_REQ_NULL
12-27 06:07:01.323 13074 16184 I BiliRoamingX-Unlock: ENTER_UNITE_REPLY
12-27 06:07:01.323 13074 16184 I BiliRoamingX-Unlock: REPLY_REQ_NULL
另开视频复测：
12-27 06:07:48.592 13074 13162 I BiliRoamingX-Unlock: ENTER_MARK
12-27 06:07:48.592 13074 13162 I BiliRoamingX-Unlock: MARK_REQ_NULL
12-27 06:07:48.757 13074 16699 I BiliRoamingX-Unlock: ENTER_UNITE_REPLY
12-27 06:07:48.757 13074 16699 I BiliRoamingX-Unlock: REPLY_REQ_NULL
未出现LIVE_UNITE_REQUEST_PATCHED / LIVE_UNITE_DASH_FLIPPED / LIVE_UNITE_REPLY_DONE。

## 路由诊断构建(3E81B983…) 
pid40922，匿名首页与详情实际播放均正常；播放点击后 tags仅有ENTER_MARK/MARK_REQ_NULL、ENTER_UNITE_REPLY/REPLY_REQ_NULL。mcO.XEv的traceHook未打印非空Hook类名；网络仅启动时ENTER_NETWORK/WIFI_NULL_GUARD。

## 阴性/限制
上述说明所接入助手收到空参数，不能宣称请求isNeedTrial、fnval、fourk、vipFree或WIFI已改写。最终APK保留入口诊断和LIVE_*完成日志用于后续定位。
