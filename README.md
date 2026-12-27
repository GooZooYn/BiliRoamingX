# 哔哩漫游X 本地改造研究

## 最新研究交付（v9.25.0 / x1.28.8 直改，2026-12-28）

- APK：[dist/Bili-v9.25.0-x1.28.8-unlock-research.apk](dist/Bili-v9.25.0-x1.28.8-unlock-research.apk)，260,924,914 bytes，SHA-256 `47EBDEFC4C7B1D0222C72B2D13D3AD6F7E6CD2A3C1E56B14F243CF3B6E81341A`；本地测试证书 CN=BiliRoamingX-LocalPatch。大体积 APK 与测试私钥不进 Git。
- 报告：[docs/v925-report.md](docs/v925-report.md)；独立复核：[docs/review-v925-final.md](docs/review-v925-final.md)。源码：[patches/v925](patches/v925)；构建说明：[patches/v925/README.md](patches/v925/README.md)。
- 已实证：资格谓词 `kofua.kCN.vYab()` 运行时为 true；干净安装、冷启动、浏览、真实点击播放，进程稳定；实际 `PlayViewUnite` 请求对象被写为 trial=true、fnval=85972、fourk=true；生产回复桥接在合成受限消息上清除 QnTrial 并把 DASH/MULTI_DASH/SEGMENT 三类会员流改为 vipFree，重复调用幂等。
- 证据边界：测试环境未登录账号。匿名真实响应没有任何付费画质视频负载（q112 只是无内容占位），所以真实会员 HDR/4K/高码率播放、无限试看次数及弹窗消除并未端到端验收。**这是带完整自测与反证的研究构建，不是宣称全链路可用的成品解锁包。**
- 取证索引：[真实点击日志](evidence/v925/final-clean-runtime.txt)、[首页截图](evidence/v925/final-clean-home.png)、[播放截图](evidence/v925/final-clean-playing.png)、[生产桥接合成自测](evidence/v925/synth-selftest.json)、[运行时谓词结果](evidence/v925/check-methods-final.json)、[匿名七组参数实测](evidence/v925/matrix-C.json)。

## 历史交付（不用于最新 v9.25 / x1.28.8）

- v9.22.0 / x1.28.7 独立 LSPosed 模块：[dist/BiliUnlock-LSPosed-1.0.0.apk](dist/BiliUnlock-LSPosed-1.0.0.apk)，源码 [lsp-module](lsp-module/README.md)，报告 [docs/lsp-module-report.md](docs/lsp-module-report.md)，独立审查 [docs/review-lsp-module.md](docs/review-lsp-module.md)。
- 旧内置重签实验、Frida 原型、过时报告和旧 APK 只保留为历史背景；最终请以本轮报告和 `evidence/v925/final-clean-*` 为准。

## 仓库

- GitHub fork：https://github.com/GooZooYn/BiliRoamingX 。研究变更发布在独立 `research/v925-unlock-final` 分支；上游 main 未改写。
- 校验清单：[dist/SHA256SUMS.txt](dist/SHA256SUMS.txt)。`samples/`、`work/`、`reference/`、`_scratch/`、APK/DEX/SO/keystore 均被忽略，仅保留可审查的补丁源码、报告和动态证据。
- 构建/刷机产物仅用于本地自有样本研究。重签包与原官方包签名不同，不能覆盖官方安装；测试证书私钥不进入版本库。
