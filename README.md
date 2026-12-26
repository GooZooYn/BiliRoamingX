# 哔哩漫游X 本地研究：独立 LSPosed 解锁模块

对象：哔哩哔哩 `tv.danmaku.bili` 9.22.0（versionCode 9220300）与闭源哔哩漫游X 1.28.7。最终交付是独立 LSPosed 模块，不改、不重签、不打包宿主 APK。

## 当前交付

- **安装包**：[dist/BiliUnlock-LSPosed-1.0.0.apk](dist/BiliUnlock-LSPosed-1.0.0.apk)，20,896 bytes，SHA-256 `0AB93583428F32B3501100DD04CD27BCA74A5AEB247DD3FD54805BEE271ED93B`。包名 `io.github.biliunlock` v1.0.0，minSdk24/targetSdk35；apksigner v2/v3 通过，zipalign exit0。本地测试证书签名，keystore 不入库。
- **源码与构建**：[lsp-module/README.md](lsp-module/README.md)、[BiliUnlockModule.java](lsp-module/src/io/github/biliunlock/BiliUnlockModule.java)、[build.ps1](lsp-module/build.ps1)、[测试源码](lsp-module/tests/module_selftest_entry.js)。
- **最终润色报告**：[docs/lsp-module-report.md](docs/lsp-module-report.md)。
- **独立审查**：[docs/review-lsp-module.md](docs/review-lsp-module.md)，由未参与实现的 reviewer-lsp 编写。
- **最终动态证据**：[lsp-module-selftest.json](docs/evidence/lsp-module-selftest.json)、[门控父链探针](docs/evidence/lsp-module-gate-chain.json)、[parent探针](docs/evidence/lsp-module-gate-parent.json)；最终实机[首页](docs/evidence/lsp-module-home-0AB.png)、[真实UGC详情播放](docs/evidence/lsp-module-playing-0AB.png)、[运行日志](docs/evidence/lsp-module-runtime-log.txt)、[APK/签名/DEX清单](docs/evidence/lsp-module-apk-info.txt)。

## 已验证

最终0AB在 MuMu Android15 x86_64、LSPosed 2.0.0(7316) Irena、原始未改样本上验证：

1. 门控：最终包真实进程 pid64190 上迭代 computeGateValue 对真实偏好/父链对象探针通过（深层11/11、parent全过），真实调用 gateTotal=12209、gateActualTrue=134；没有硬编码true或账号数据库改动。
2. 试用协议：最终进程中合成 protobuf 的请求、Unite回复、旧 playurl回复、真实 RuntimeHelper网络返回及合成 Network改写全部只读回/幂等通过；仅改受限 DASH 的 needVip/vipFree及试用标记，质量80保持。下载请求不改、非DASH不改、本来免费不改。
3. 稳定性：历史无规避构建（含257B）曾出现宿主 native SIGSEGV。最终加入 Utils.c()Z 原装校验结果捷径，最终进程首页自动播放、实际打开普通推荐视频详情连续播放，至17:15:58存活>3分30秒且无FATAL/ANR/SIGSEGV；日志 integrity shortcut active。

## 未验证与限制

- 没有等级4大会员账号；不证实 B站服务端实际下发4K/HDR/1080P+或无限试看次数。最终真实匿名播放 flags.request/reply/old=false，真实流没有需要改写的VIP受限项；这些分支由合成消息验证，不能写成线上高画质已成功。
- 仅覆盖主粉版 playershared Unite 与旧 playurl；未覆盖PGC网关、直播、下载、缓存及其它客户端。旧Aob真实触发未观测。
- WIFI语义由全局 RuntimeHelper钩子实现，会影响模块作用域内其它moss请求；未观察到连接故障但应知悉。安装启用后始终生效，停用并冷启动恢复，无界面偏好开关。
- 原生崩溃规避依赖对宿主 Utils.c 的Java hook，针对本机MuMu Houdini动态段解析缺陷；不等于修复第三方native所有设备兼容性。测试签名仅用于本机，不用于覆盖官方安装包。

## 历史归档

早期重签/内置门控改包过程保留为历史对照：[final-report.md](docs/final-report.md)、[trial-integration-report.md](docs/trial-integration-report.md)、[独立审查](docs/review-independent.md)等。旧 dist APK不在最终推荐交付。中间0AB前候选（419C、257B等）及Frida自测不能追认为最终0AB证据。

## 仓库与复验

- GitHub fork：`https://github.com/GooZooYn/BiliRoamingX`；本机根仓提交、分支与校验说明见提交记录。
- 安装/复建/复跑前先读 [lsp-module/README.md](lsp-module/README.md)、[最终报告](docs/lsp-module-report.md)及独立审查；校验和见 [dist/SHA256SUMS.txt](dist/SHA256SUMS.txt)。
- `samples/`, `work/`, `reference/`, 密钥与APK被 .gitignore 排除，脱敏后的源码、报告、证据与校验清单一并入库。