# 独立LSPosed模块：原生自校验崩溃与父链语义

- 日期：2026-12-26　场景：闭源安卓增强模块的独立LSPosed局部解锁
- 状态：最终候选修复原生启动后崩溃，实测稳定；无真实合资格账号时线上高画质仍标未证实。

## 可复用经验

1. 偏好包装器为 parent && eligibility ? actual : default 时，去掉资格项不等于把getter硬编码true。用迭代收集父链→自根回代；父false只赋当前节点default并继续，不可提前返回祖先值。用深度≥2的父子NNp/jAJ交错矩阵检验。
2. Frida自测全绿不能替代真实播放。若模拟器出现Frida附加后异常、系统还返回进程号，先看logcat里原PID线程寄存器和onCrash信号；Houdini重复转储可拖住崩溃线程，pidof存活是假象。
3. native SIGSEGV先区分探针干扰（Frida Interceptor改代码可致SEGV_ACCERR）与无探针自然复现；保存从启动前的流式logcat，按PID/TID精确解析。对本例，PC与LR相对library基址、目标符号地址与故障指令、寄存器NULL才能闭合证据。
4. 原生库在dl_iterate_phdr回调里查找DT_SYMTAB后直接解引用，Houdini视图下missing tag -> addr0x8 SEGV_MAPERR。若Java层可在进入该加固验证入口前提供真实语义等价结果，可用窄Java hook规避而不patch第三方native；记录其侵入性并验证真实首页/视频/长时稳定。
5. 真匿名试用场景没有needVip受限流，非零changed标志为false是正常；合成protobuf读回、真实helper调用、生命周期日志三种证据分开陈述，不声称服务端授权。

## 反例

- 直接递归调用protected方法可能绕过嵌套Xposed替换并引入不受控栈。
- 只看最终计数器全部true会把原本true当解锁；同时看false/true分布与真实行为。
- UI在MuMu虚拟display编号与截图token不同；input -d应用逻辑显示号、screencap -d SurfaceFlinger token、uiautomator可能自身崩溃，不与宿主崩溃混为一谈。
