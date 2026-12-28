# Field Journal 索引

- 统计：6 条经验；最近更新：2026-12-28
- 查询入口：先按场景、再按成功技术、最后按实体倒排定位。

## 按场景分类
- APK / 安卓逆向：[闭源安卓模块的设置总闸定位与DEX最小补丁](2026-12-26_android-closed-module-settings-gate.md) — 偏好总 getter 的资格分支、DEX原位补丁、重签包动态 actual/getter 对照、Frida17 Java桥与合成 protobuf 自测边界。
- APK / 安卓逆向：[整 dex 重汇编与多 dex helper 的静态功能集成](2026-12-26_smali-helper-dex-integration.md) — apktool/dexlib2 全 dex 重汇编、API→DEX版本映射、method_ids 上限规避、已有hook接入、隐藏开关恢复与进程内合成读回。
- APK / 安卓逆向：[独立 LSPosed 模块化替代重签宿主 APK 的实践](2026-12-26_standalone-lsposed-hook-module.md) — 外置 legacy Xposed 模块、stub 排除、LSPosed 启停与活动计数、Frida17 反射装箱/直调绕过陷阱与最终实机证据。

- APK / 安卓逆向：[独立LSPosed模块的原生自校验崩溃与父链语义](2026-12-26_lsposed-native-selftest-boundaries.md) — 迭代父链回代、无探针崩溃窗口、Houdini/ART符号扫描SEGV、窄Java规避和客户端改写证据边界。

- APK / 安卓逆向：[重汇编 DEX 的原型调用异常与反射桥接](2026-12-28_reassembled-protobuf-reflection-bridge.md) — 入口纯日志逐阶段、反射读写回、媒体载体白名单与匿名占位反证。
- APK / 安卓逆向：[模拟器深测的证据边界、补采与独立复核纠错](2026-12-28_emulator-deep-evidence-review-correction.md) — 事后同 PID 日志窗口、实例与事件采样上限、截图/UI 边界、原始字段注解纠错及报告哈希双检。

## 高频成功模式
- 设置总闸定位：所有偏好继承同一包装器，getter = parent && eligibility ? actual : default；优先改该项。
- DEX原位patch：记录 code_item/偏移/原字节，改后重算 signature 与 adler32；重新签名并动态确认 native/启动。
- 全 dex 重汇编：用 `Opcodes(api)` 对齐原 dex 版本；核对 checks/method_ids 余量；本机 apktool 3.0.3 的 api=24→DEX037、api=35→DEX041 header 异常。
- 独立 helper dex：新逻辑放接在最高编号之后的新 `classesN.dex`，主 dex 只加少量调用引用；动态 `Java.use` 验证真实加载。
- 运行时反证：原包写 actual=true，getter仍false；补丁包同状态 getter=true；资格 BN/Xxo 仍 false。
- Frida17 Java桥：frida-compile + 外部 frida-java-bridge，取 .default 或 module；protobuf 消息实例用反射读回，返回容器用反射迭代器遍历，避免假定 JS `.length/get`。
- 重汇编后的原型调用异常：窄反射桥接替代整块直调，保留独立 helper 源码；产出写后读回并以纯日志验证。
- 原型证据分级：合成消息自测不等于真实网络/账号端到端，报告明确标注 candidate。
- 独立模块替代重签：legacy Xposed 入口+stub只编译不打包；活动计数与 changed分开；Frida helper+真实计数交叉验证，不直接拿Frida直调被hook方法值下结论。
- 启动窗口动态自测：若应用在模拟器正常冷启动后短暂 clean exit，先回装旧基线对照，再在存活窗口附加做类加载与合成字段断言。
- 门控父链：迭代收集、根向self回代、else赋jAJ继续；用深度矩阵而非只看根正例。
- 原生崩溃规避：按PID/TID截流式logcat，用PC相对偏移及寄存器定位；窄Java入口返回等价结果优先于改native代码，并重做真实播放长稳。

- 本地静态改造的 protobuf RPC 回调桥接：入口真实改写、匿名无载体反证与合成受限流幂等自测。

## 实体倒排
- 安卓闭源增强模块（混淆设置类 + 账号资格总闸 + native签名辅助库）：总闸定位、残留xref审计、重签对照与 Frida 字段级变异。
- 安卓 protobuf 视频播放增强（Unite/旧 playurl 双路径 + trial 文案开关 + 多 dex method_ids 近上限）：helper 独立 dex 静态集成、受开关/下载/DASH/needVip 四重门控、字段级读回自测。
- 安卓独立 LSPosed 解锁模块（目标视频App + 闭源增强插件）：总闸替换、请求响应协议改写、网络类型强制、stub排除构建、实机活动计数与合成 protobuf 自测。
- 安卓视频播放协议与运行时取证（匿名播放真实回调 + Kotlin protobuf 模型探针 + 研究包证据报告）：同 PID 日志补采、事件计数上限、公开镜像/本地原始 DEX 字段注解校验、独立复核闭环。