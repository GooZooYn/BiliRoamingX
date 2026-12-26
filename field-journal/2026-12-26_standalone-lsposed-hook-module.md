# 2026-12-26 独立 LSPosed 模块化替代重签宿主 APK 的实践

- 场景分类：APK / 安卓逆向 / Xposed 模块
- 目标概述：将闭源增强模块的“本地资格总闸去除 + protobuf 播放语义改写”从修改重签宿主 APK，迁移为单独安装的 LSPosed legacy API 模块；宿主保持原签名原字节。
- 状态：已验证（目标设备 Android 15 实机注入、真实 UGC 请求钩子激活、合成回复/网络断言通过；服务端真实高画质与未覆盖网关未验证）

## 执行链路
1. 先回装原始宿主样本做基线，确认其首页/真实播放稳定；把前一轮重签内置包标记为历史，不再往宿主 APK 内塞修改。
2. 独立模块只放 `io.github.biliunlock` 模块类、清单、图标、`assets/xposed_init` 与 scope；Java 入口实现 legacy `IXposedHookLoadPackage`，仅 `tv.danmaku.bili` 包安装 hooks。
3. hooks：偏好总 getter before 替换保留 parent 分支并返回真实值；播放请求/回复/旧路径 after 做下载门控与字段改写；moss/gRPC 运行时网络 getter before 返回 WIFI，并修改网络 protobuf 类型。所有回调内部 catch Throwable，错误只记录一次。
4. 编译：aapt2 资源/清单 → javac 把 stub 与源码一起编译 → d8 只接收过滤掉 stub 路径后的模块 class → zip 插入 classes.dex → zipalign → apksigner v2/v3。
5. 设备先 `adb install -r`，确认 LSPosed 配置库通过管理器/WAL 里登记新包；若 UI 不能可靠操作，停 daemon 后离线仅更新 modules/modules_state(enabled=1)/scope(仅目标包)，保留备份并重启 lsposed 配置。
6. 冷启动目标应用看 LSPosed-Bridge 日志是否四组安装且 gate/network/request 标志激活；Frida 对最终进程做合成 protobuf 单测并读取活动计数，独立审查者复核 APK 与证据。

## 踩坑记录
- 自写 Xposed 编译桩放错包名（把 `XC_LoadPackage` 写在根包而不是 `callbacks` 子包），并且未按真实接口可见性写方法 → 运行时 `AbstractMethodError`；编译桩必须与真实 API 包名、继承、参数泛型擦除和 public/protected 可见性一致。
- 把全部 javac 输出交给 d8，将编译桩一起打进 DEX → LSPosed 直接拒载并提示 “Xposed API classes are compiled into module’s APK”；d8 输入必须排除 `de/robv/android/xposed/**`。最终用 dexdump class_defs 核对只有模块类。
- `PlayViewUniteReq` 没有 `getDownload()`，下载标记在 `req.getVod().getDownload()`；旧 `PlayViewReq` 才直接有。共享 `isDownloadZero(req)` 对 Unite 会抛 `NoSuchMethodError`，需分路径。
- reqNetwork 的真实运行环境已经是 WIFI 时，若活动布尔只在“发生修改”分支置位，日志/断言会误以为 hook 未触发；活动标志与 changed 分支应分离，并记录 already/rewritten。
- Frida `frida-java-bridge` 直接调用被 LSPosed 替换的方法，可能命中它缓存的原始 ArtMethod 而看不到 hook 结果；不要据此判门控失败。用模块 helper 纯函数输出 + 真实应用调用累计计数 + 实机日志交叉验证。
- Frida 17 需将 `frida-java-bridge` 编译进 bundle；反射调用 `Method.invoke` 调 `List.get(int)` 时 JS number 会按 Double 装箱导致参数类型不匹配，显式 `$new(i)` 包成 java.lang.Integer 才通过；Boolean 返回是 jobject 包装时按 String/booleanValue 解码。
- 高频逐调用日志（尤其总 getter 每设置加载一次）会产生兆级 logcat 并干扰时序；最终构建必须移除 trace，静态数字 counter 足够证明。
- MuMu 多虚拟显示：不同次启动/ scrcpy 会话会改变应用所在 displayId 与截图 token；用 dumpsys activity 的 Display# 与 SurfaceFlinger --display-id 加 dumpsys display 名字映射，不要假设固定 0 号屏。

## 工具链发现
- LSPosed legacy 模块加载日志 tag 为 `LSPosed-Bridge`；独立模块 APK 用 v2/v3 本地测试签名即可，但自签证书不同于官方。
- aapt2/link 可同时把模块 assets 打包；apksigner 对 v2/v3 显式开启，zipalign -p 4 在签名前执行、签名后 -c 校验。
- Frida 17.17 Python + frida-server-17 + frida-compile/frida-java-bridge 可对实机进程读取模块活动状态；Frida server 重启后需重新拉起。

## 可复用模式
- 能不重签宿主就不重签：把逻辑整体外置为独立模块，宿主原始安装是更强基线。
- 编译期 API stub 与运行期加载隔离：stubs 只参与 javac，绝不能进 DEX；构建脚本写明过滤并 dexdump 验类表。
- 模块自测三层：a) 合成生成类 protobuf 的直接 helper 语义矩阵（正例/负例/幂等/保留字段）；b) 真实应用路径活动标志/计数与播放日志；c) 静态产物/签名/独立复审。每层只声明它实际覆盖的结论。
- 没有登录大账号时，只真实验证请求标志与通用网络；含会员字段的响应分支标为合成验证，不外推到服务端已发放高画质。

## 证据链引用
- 项目本地 `docs/evidence/lsp-module-selftest.json`、`lsp-module-runtime-log.txt`、`lsp-module-apk-info.txt`、`final-home.png`、`final-playing.png`；独立审查 `docs/review-lsp-module.md`。
