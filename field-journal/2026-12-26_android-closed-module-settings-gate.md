# 2026-12-26 闭源安卓模块的设置总闸定位与DEX最小补丁

- 场景分类：APK 逆向 / 闭源模块行为恢复 / 动态插桩
- 目标概述：某闭源 Android 模块后续版本加入账号等级+会员资格限制，使全部模块设置失效；目标为定位限制层、做最小本地补丁并验证，同时评估旧实验功能是否仍存在。
- 状态：资格门禁补丁已验证；另一实验功能仅完成源码对照、残留审计与合成自检原型。

## 执行链路
1. 资源反查：从设置标题/摘要/使用提示的明文资源 ID 定位混淆类 clinit 中偏好定义，再查字段 xref（反编译 grep + dexdump 双证）；发现定义和 UI 过滤两处引用但无任何 getter 消费者，判断功能实现已删而非仅隐藏。
2. 找设置总闸：查看所有混淆设置对象的抽象偏好包装器 getter 是否叠加账号资格。若所有设置都经过 parent允许 && accountEligible ? 实际值 : 默认值，则改任意持久化开关都无效，根因是总闸。
3. 定位判断函数：本地账号模型反序列化，检查等级阈值与会员 type/status 组合；缓存布尔在登录广播/刷新重算。
4. DEX 原位补丁：选总闸 getter 的资格条件分支，保留 parent 开关语义，替换为无条件跳到返回实际值分支。记录方法 code_item、insns 文件偏移、原/新字节与反汇编。
5. 重算 DEX 头：signature=SHA1(file[32:])，再 checksum=adler32(file[12:])；zip 重写只替换目标 dex，核对条目顺序/CRC 只一项变化；zipalign + 新测试密钥重签；若原包有自身 native 检查，动态确认重签后仍能启动与注册。
6. 动态对照：root 写同一应用私有偏好为 true（属主、SELinux context、冷启动），Frida Java 枚举全部偏好实例，比较原签包与补丁包的 actual/default/getter；同时确认资格判断仍 false，排除伪造账号数据。
7. 旧功能重做边界：旧公开源码解释请求/响应字段语义；新版实现已删只能重写 hook。合成 protobuf 回复并断言字段翻转只是变异逻辑合成自测，不能宣称真实接口下发高画质流或无限次播放。

## 踩坑记录
- 只修改实际偏好值：原包 getter 仍返回默认；必须改资格条件。
- 直接 hook 资格函数可过总闸但会附带触发捐赠提醒等调用；改偏好 getter 的资格分支更外科手术。
- Android 私有偏好文件需 root 写入并匹配 app UID/GID、660、restorecon；属主 root:root 时应用读空缓存，修复后需冷启动重测。
- Frida 17 不再内建 Java bridge：用 frida-java-bridge 编 bundle，挂 globalThis.Java = bridge.default || bridge。
- Frida JS 对 protobuf 生成类部分方法会报 not a function；反射 Method.invoke(obj, []) 可读；primitive boolean 的反射 setter 易类型不匹配，直接写私有布尔字段更稳。反射返回值可能是包装对象，布尔判断需比较 true 或字符串。
- 反射 getMethod 对新版生成类可用；合成自检必须真的触发被 hook 的入口并查看计数，否则可能只测重复代码。

## 工具链发现
- dexdump -d 的地址等于 dex 文件偏移，可辅以字节模式断言原位 patch；改后重算 DEX 签名与校验，apksigner 不负责。
- Frida Java 枚举 heap 实例可同时读实际字段与 getter；用 actual=true 但 getter=false 做运行时反证很直观。
- Android 模拟器多虚拟显示：uiautomator 可 dump 当前 app，但 adb input/screencap 的 display id 动态变化；先查 dumpsys window displays 的 mFocusedApp 所在 display，或用可指定 display 的 scrcpy。

## 可复用模式
- 设置包装器总 getter 等于功能总闸：优先改资格分支，不逐功能 patch。
- 闭源新增门槛验证三件套：静态条件字节码 + 实际值/getter 运行时对照 + 资格字段保持 false。
- 旧功能已删判定：定义有、文案有、xref 只有定义/UI过滤无消费者；native 明文再扫关键词作交叉。
- 原型分级：源码原理 → 可加载脚本 → 合成消息自测 → 真实入口命中 → 真实账号线上播放；报告只按已到级别命名。

## 证据链引用
- 本项目最终报告 F-02/F-03（静态门禁+运行时对照）与 F-05/F-06（残留审计+合成原型自测）；未把合成自测表述为端到端成功。
