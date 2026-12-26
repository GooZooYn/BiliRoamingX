# 2026-12-26 整 dex 重汇编与多 dex helper 的静态功能集成

- 场景分类：APK / 安卓逆向
- 目标概述：把原本只存在于 Frida 原型的 protobuf 字段改写逻辑，静态集成进闭源安卓增强模块的重签测试包；保留上一轮偏好总闸去除补丁，并恢复被隐藏的实验开关。
- 状态：已验证（合成 protobuf 读回通过；线上播放与服务端效果未验证）

## 执行链路
1. 从原始包解出目标 `classesN.dex`，用 apktool 内嵌 dexlib2 的 SmaliDecoder 整 dex 反编译；保留原始 smali 快照，补丁脚本每次从快照恢复再重放。
2. 新 helper 放到独立的新编号 dex（接在最高编号 dex 之后），封装旧版语义：请求标志 `isNeedTrial=true`；响应清除 trial 提示；仅对 `hasDashVideo` 且 `needVip` 的流把 `needVip` 置 false、`vipFree` 置 true；旧响应同样处理；构造网络 metadata 时把 `Network.type` 设 WIFI。所有路径先读持久化开关。
3. 只在已有且已证明有效的 hook 方法里插入静态调用：请求预处理 hook、响应后处理 hook 的既有 `download==0` 分支、网络头序列化前。用 `invoke-static/range` 传高编号寄存器；条件门控沿用原方法的 `if-nez` 分支语义。
4. 解除 UI 隐藏：原设置 XML 仍有项，仅被设置页分类 `setVisible(false)` 与搜索过滤器排除；分别改可见参数为 true、将比较结果强制 false。
5. 重汇编目标 dex，打包时只替换目标 dex 并在最高 dex 后插入新 dex；重算 zip、zipalign、测试证书重签。
6. 设备启动新包后在存活窗口附加 Frida，先 `Java.use(helper)` 验证新 dex 被加载，再直接调用 helper，对真实 protobuf builder 构造的消息做 ON/OFF 前后读回断言。

## 踩坑记录
- apktool 3.0.3 内嵌 dexlib2 的 `Opcodes(api)` 直接决定输出 DEX 版本：`api=35` 产出 DEX 041 且 header size 112 与 build-tools dexdump 期望 120 不符；改为 `api=24` 产出与原包一致的 DEX 037，反汇编/汇编均通过。原 dex magic 是选 api 的硬依据。
- 大 dex 的 method_ids 已用到 65,492/65,536：新 helper 的大量 protobuf 引用不能塞回该 dex。独立新编号 dex 自身上下文中引用其他 dex 的类可正常加载；主 dex 只增 4 个 helper 方法引用，仍低于上限。
- 整 dex 重汇编后体积可明显变小（writer 重排/重编码），不是逐字节等价；需同时核对 DEX 校验、class_defs 数量、method_ids 余量、实机加载与关键类执行。
- Frida 17 单独脚本默认无全局 `Java`；用 frida-compile 把 frida-java-bridge 打进 bundle，入口内 `globalThis.Java = bridge.default || bridge`。
- 生成 protobuf 消息的实例方法在桥上直接调用常报 `TypeError: not a function`；用 Java 反射 `getClass().getMethods()` 找同名同参数个数再 `Method.invoke(obj, [])` 可读回。反射返回的容器/节点是通用包装，不能假定 `.get/.size` 或 JS `.length`；用反射调用 `iterator()/hasNext()/next()` 逐个取出。带 int 参数的反射 invoke 易出现参数类型不匹配，尽量绕开或用包装类型。
- Frida 自测设置顺序必须显式：测旧路径 OFF 前忘记把开关从 ON 切回 OFF，会误报 helper 不门控；把开关切换写进断言前置步骤，最终失败检查逐项核对。
- 测试进程冷启动后约 9 秒 `exited cleanly (0)`，回装旧基线同样如此；应先做基线对照再判断新包崩溃。启动后 <0.5s 附加可在退出窗口内完成类加载与全部字段断言。
- 文档中不写签名口令；重签命令用 `--ks-pass env:KEYSTORE_PASSWORD`/`--key-pass env:KEYSTORE_PASSWORD`。

## 工具链发现
- apktool.jar 内嵌的 dexlib2 无 public `DexFileFactory` 可便利调用；直接 `SmaliDecoder` 解出指定 dex 为 smali，`DexBuilder(new Opcodes(api)) + SmaliBuilder(api)` 遍历 smali 文件 buildFile 后 `writeTo(new FileDataStore(out))` 可重汇编整个 dex。
- `dexdump -f <dex>` 适合核对魔法/版本/校验；对多 MB 大 dex 做 `-d` 全量反汇编极慢且输出可达数百 MB，优先按 smali 源 diff、method_ids 计数与 dex 原始字符串检查做静态证据。
- Frida 动态自测可绕过 UI/账号依赖：类加载 + 直接调用新 dex 静态 helper + builder 构造真实生成类消息 + 反射读回；但只能证明本地客户端语义，真实播放链与服务端权益须另证。

## 可复用模式
- 给 no-root/重打包 Xposed 模块新增逻辑：优先挂已有 hook 的输入/输出点，插入静态 helper 调用，不重写原大方法；helper 独立 dex 避开 method_ids 上限。
- 按下载标志门控时，`if-nez reg, label` 表示 reg!=0 跳 label：跟在 `move-result p0` 后“不跳即调用 helper”等价于仅 p0==0 执行。
- 高编号局部寄存器（v17）调用无参静态方法用 `invoke-static/range {v17 .. v17}`；低编号/参数寄存器可直接 35c。
- 回归门：开关 OFF 全部不变、ON 正确变异、边界输入（download!=0、非 DASH 流）不变、质量字段保留、原型后态读回、新类真实加载。

## 证据链引用
- E-T01 smali unified diff；E-T02 APK/DEX 结构校验 JSON；E-T03 最终进程内 18 项断言自测 JSON；E-T04 helper smali 与新 dex 快照；E-T05 重汇编 dex 与打包脚本；E-T06 独立审查报告。
- 结论分级：静态接入+helper 合成读回为已验证；真实请求链端到端、UI 实际显示、服务端试用下发为 candidate/未验证。
