# 外部资料核证记录（检索于 2026-12-28）

> 下列是公开二手资料及社区自述，不是服务器授权、完整抓包或对当前 9.25.0 / x1.28.8 的独立复现。检索阶段的页面文本快照保存在忽略目录 `work/v925/deep-test/web/`；下表是来源、证据权重与本地交叉核对，不能代替原始页面。

| 来源 | 获得的事实/主张 | 对当前工程的证据权重 |
|---|---|---|
| [SocialSisterYi/bilibili-API-collect @4645c1e：playerunite.proto](https://github.com/SocialSisterYi/bilibili-API-collect/blob/4645c1ef9a98cb7b87875164f83d94f3ecbbc92b/grpc_api/bilibili/app/playerunite/v1/playerunite.proto) 与同仓库 playershared 定义（本地快照 `proto.txt`、`playershared.proto`） | 公共社区协议集合：旧 PlayViewUniteReq 的 vod/spmid/extra_content 字段；VideoVod 的 fnval/download/fourk；QnTrialInfo 的试验字段；StreamInfo.need_vip/need_login/vip_free 等编号。快照显示该仓库于 2026-01-30 被 owner 归档为只读。 | 中等且有过期风险：可解释旧 protobuf 消息布局，但并非 B 站官方契约，且早于本地新 Kotlin 模型。**编号交叉核对：镜像 `StreamInfo.need_vip=6`、`need_login=7`、`vip_free=14`、`support_drm=17` 与本地 `KStreamInfo @ProtoNumber(6)/(7)/(14)/(17)` 一致；这纠正了独立复核报告中把 `supportDrm` 的 17 误读为 `vipFree` 的说法。编号一致仍不能单独证明 9.25 新模型布局完全未变或服务端行为；以本地样本编译结果为准，禁止仅凭旧镜像推断字段语义。** |
| [原子/GitCode：BiliRoamingX 项目新版播放器会员画质试看功能分析](https://blog.gitcode.com/654929653d05c577c8be0231bc75b5d0.html)（本地快照 `gitcode.html`、`gitcode.txt`） | 页面日期 2025-06-28 13:04:15，页尾“本文由 AtomGit 博客平台 AIGC 生成并经审核发布”，正文需登录。可见摘要称普通 UGC 会员画质试看失效而番剧正常，限定在多个哔哩哔哩客户端版本 **7.77.0–8.0.0**。 | 低：AI 生成摘要，早于 9.25 多个大版本，无抓包、当前样本或可复现实验；仅用作检索方向，未当 9.25 实测证据。 |
| [吾爱破解 thread-2095178](https://www.52pojie.cn/thread-2095178-1-1.html)（本地快照 `pojie.txt`） | 2026-03 帖主展示 Frida 原型：先调用旧 PlayURLMoss.executePlayView 取流再回填 Unite 回复，旧请求示例 qn=125/fnval=4048/codec=CODE265 等。2026-03-10 其他用户问完全不带用户信息/不登录能否取流，楼主 xww2652008969 在 2026-03-11 00:31 回复“肯定带的啊 ，抓包一下就有了”。 | 低至中：有具体社区代码/参数线索，但为旧接口、手工原型且未提供完整抓包/当前版本验收；该答复只表明帖主认为其示例携带用户信息，不等于官方规范，也无法据此断言匿名 9.25 会获得会员流。 |
| [Linux.do 原主题 3193849](https://linux.do/t/topic/3193849)（[飞读镜像 211926](https://feedbbs.com/linuxdo/211926)，本地只读正文快照 `feedbbs.txt`） | 镜像正文中用户 xcgx 在 2026-11-18 01:15 自述 7.63.0 最后可直接用；另一回复称 7.64.0 增加额外校验；xcgx 的 5 楼列身份层/播放流层两套 hooks、称 7.64 旧法失效，并称 9.19.0 命中旧 StreamInfo getNeedVip 与 playershared.StreamInfo getVipFree 后 UI 显示已切换但实际取流未变，提出 9.x Kotlin KStreamInfo/KQnGroup/QnGroup 线索。其他回复（kechuan）称 8.14 仍可用 4K。 | 低至中：具体指向值得静态/动态核对，但无独立复现、版本/环境不完全相同、关于实现类短名的解释带推测性；不同回复的版本结论互相不同。只把能定位的镜像正文作为证据；本轮未留原站可达性/响应头，所以不以原站可访问性作证明。 |

## 与本地事实交叉核验

1. 本地原始样本独立证明 KStreamInfo、KQnGroup、QnGroup、KVideoVod 等 Kotlin `@Serializable` 类真实存在于 classes22 等 DEX，并且真实方法/调用点可由 dexdump/反编译/交叉引用读出。因此“9.x 有 K 系列模型”这条线索得到本地静态证实；没有证据证明该社区作者的混淆短名解释完全适用于本地 x1.28.8。
2. 本地运行期在同一 PID 对旧 PlayViewUniteReply 与新 K 系列做同帧对照：旧模型有活实例，K 系列均 0；本轮匿名播放没有观察到 K getter/构造器命中。因此该社区的 hook 不能未经适配就当成本地 9.25 的已完成真实解锁；同时因未打开登录态清晰度菜单，保留“其他播放路径可能使用 K 模型”的候选。
3. 社区帖与 GitCode 摘要均不能替代对真实登录态回复、实际选中清晰度和媒体字节的证据；最终研究 APK 的交付结论不升级为真实会员画质成品。
4. 本地可重复的静态读数来自 [K 模型摘录](kstreaminfo-static-20261228.md)；运行期只有已测匿名路径的负观测，见 [模型实例对照](model-instance-scan-20261228.json)。
