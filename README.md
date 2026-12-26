# 哔哩漫游X 本地改造研究

## 最新实验交付（v9.25.0 / x1.28.8 直改）

- APK：[dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk](dist/Bili-v9.25.0-x1.28.8-gateoff-quality.apk)，260,929,069 bytes，SHA-256 `F1F674C0673EB5717D3E9A99CC6CB9266612CF6CAB57DABAA7DF65CD876CAA81`，本地测试证书。
- 润色报告：[docs/v925-report.md](docs/v925-report.md)；原生保护取证：[docs/v925-native-findings.md](docs/v925-native-findings.md)；运行时证据：[evidence/v925/final-runtime.txt](evidence/v925/final-runtime.txt)，[匿名首页](evidence/v925/home.png)，[真实视频播放](evidence/v925/playing.png)。
- 状态：**实验构建，部分验收**。已验证重签后绕过native证书MD5自校验，匿名全新安装可进入首页并播放真实视频且持续稳定；资格谓词恒真已静态进包。无限试用/画质改写助手已编译接入但实测命中空参数调用，未验证生效，不能当作成品解锁包。APK内保留 BiliRoamingX-Unlock 诊断日志。

## 历史已验收交付（v9.22.0 / x1.28.7）

- 独立LSPosed模块 [dist/BiliUnlock-LSPosed-1.0.0.apk](dist/BiliUnlock-LSPosed-1.0.0.apk)，包名io.github.biliunlock；源码[lsp-module](lsp-module/README.md)，报告[docs/lsp-module-report.md](docs/lsp-module-report.md)，独立审查[docs/review-lsp-module.md](docs/review-lsp-module.md)。适用于旧9.22宿主，不用于最新1.28.8。
- 更早内置重签试验和Frida原型为历史归档，不代表最新APK质量。

## 仓库

- GitHub fork：https://github.com/GooZooYn/BiliRoamingX 。
- 校验见 [dist/SHA256SUMS.txt](dist/SHA256SUMS.txt)；samples/work/reference/keystore/大体积APK不纳入Git。