# KStreamInfo 原始静态摘录（2026-12-28）

## 来源

- 原始样本 `samples/Bili-v9.25.0-x1.28.8@bb_show.apk`，SHA-256 `e7d97e846194166b6f93d30695a7aba895aa6b44fcc4c3bb2f9ca9d0f6fd7f40`。
- 用 Python `zipfile.ZipFile(...).read('classes22.dex')` 读取归档成员：9,068,780 字节，SHA-256 `eb5c7794306838bc154dd17bbec9368f1d908aaf195a9ff0b6e5a15841201dc1`，与忽略工作副本 `work/v925/deep-test/orig-dex/classes22.dex` 一致。
- JADX 只反编译该原始 DEX 的 `com.bapis.bilibili.playershared.KStreamInfo`，输出位于忽略目录 `work/v925/deep-test/jadx-models/KStreamInfo/sources/com/bapis/bilibili/playershared/KStreamInfo.java`。以下是原文定位摘录。

## 类与序列化器

```java
// KStreamInfo.java:32-38
import kotlinx.serialization.protobuf.ProtoNumber;
// ...
@Serializable
public final class KStreamInfo {
```

```java
// KStreamInfo.java:144-147（生成的 pluginGeneratedSerialDescriptor 字段声明）
ovq.a(pluginGeneratedSerialDescriptor, "vipFree", true, 14);
// ...
ovq.a(pluginGeneratedSerialDescriptor, "supportDrm", true, 17);
```

## 字段编号与 getter

| 字段注解位置 | `@SerialName` | `@ProtoNumber(number=…)` | 实际 getter 行 |
|---|---|---:|---|
| `KStreamInfo.java:846-849` | `needLogin` | 7 | `getNeedLogin()` :990 |
| `KStreamInfo.java:851-854` | `needVip` | 6 | `getNeedVip()` :994 |
| `KStreamInfo.java:866-869` | `quality` | 1 | `getQuality()` :1007 |
| `KStreamInfo.java:901-904` | `vipFree` | **14** | `getVipFree()` :1040 |
| `KStreamInfo.java:891-893` | `supportDrm` | **17** | 不是 vipFree |

```java
// KStreamInfo.java:846-854
@SerialName("needLogin")
@ProtoNumber(number = 7)
public static /* synthetic */ void getNeedLogin$annotations() {
}

@SerialName("needVip")
@ProtoNumber(number = 6)
public static /* synthetic */ void getNeedVip$annotations() {
}

// KStreamInfo.java:891-893 与 901-904
@SerialName("supportDrm")
@ProtoNumber(number = 17)
public static /* synthetic */ void getSupportDrm$annotations() {
}

@SerialName("vipFree")
@ProtoNumber(number = 14)
public static /* synthetic */ void getVipFree$annotations() {
}
```

## 与镜像的核对结论

镜像 [playershared.proto](https://github.com/SocialSisterYi/bilibili-API-collect/blob/4645c1ef9a98cb7b87875164f83d94f3ecbbc92b/grpc_api/bilibili/app/playerunite/v1/playershared.proto) 快照 `work/v925/deep-test/web/playershared.proto:825,831` 分别为 `bool vip_free = 14;` 与 `bool support_drm = 17;`，与本地原始 DEX 的 KStreamInfo 以及生成描述符一致。**不存在 vipFree 的 14 对 17 字段编号冲突。**

该静态证据只证明原始样本中的类/方法/编号；它不证明匿名播放路径实例化该类，也不证明服务端行为。运行期范围限定见 [运行期观测](runtime-observations-20261228.md) 与 [实例对照](model-instance-scan-20261228.json)。