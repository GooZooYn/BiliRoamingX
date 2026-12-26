# BiliRoamingX 闭源模块 DEX 静态分析（classes35/36/40）

> 角色：static-dex（只读静态分析；未修改样本、未安装/运行 APK）。  
> 样本：samples/Bili-v9.22.0-x1.28.7@bb_show.apk（SHA256 23F8D5CAC3EBEF163FCEAF0F9B1D1773255A1A8288C10265C34BB892E30E0D78）  
> 工具：Python DEX/ARSC/AXML 解析脚本 + jadx 1.5.6（CLI 单类/分区导出）+ jadx-headless MCP（smali）。

## 0. 一句话结论

- 模块自带的大会员/等级门槛在 **kofua.xEab.BN()**：**账号等级 >= 4 且 vipType(vip.type) ∈ {1,2} 且 vipStatus(vip.status) ∈ {1,2}**，结果缓存到 `xEab.FWH`，由 `kofua.xEab.Xxo()` 对外暴露。它是**模块本地的客户端授权门槛**（读宿主已缓存的 B 站账号资料后本地判断），不是 B 站 API 返回的鉴权失败。
- 这个布尔量被 **kofua.nNob.BN()（所有设置项读取的总 getter）** 消费：未通过时，所有继承 nNob 的设置项（dnab/kCI/Yuub/UXF/hvgb/FlR，jnjb 共约 272 个）都返回默认值而不是用户保存值，等价于模块功能开关全部回落默认/关闭。DEX 中未发现 `xEab.Xxo()` 的其它强制退出/拦截调用，只有 4 个直接调用点：nNob.BN、QjK.aDu、YFdb.run、vJB.eZX。
- **无限试用会员画质**在 DEX 中只剩残留：设置对象 `jnjb.VDkb = new dnab("trial_vip_quality", false, ...)`、res/nIU.xml 里的 SwitchPreferenceCompat、以及被设置搜索过滤器 OIi 排除的引用；**DEX 中没有任何读取 `jnjb.VDkb.BN()` 的功能实现**。classes36/40 亦无重复实现。旧宿主 `TheseusPlayerVipQualityTrialService` / `mVipFree` 属宿主播放器，不是本模块的钩子。
- 资源表另有黑名单/封禁文案（biliroaming_blocked_*、biliroaming_blacklist_check_error 等），但所有 dex 字符串与 kofua 源码均未引用；可能由 native 层或动态拼名处理，DEX 内未定位到实现。

---

## 1. DEX 范围与模块入口

### E-001 dex 分布
- title: kofua/revanced 类只出现在 classes35、classes36、classes40
- location: classes35.dex / classes36.dex / classes40.dex class_defs
- repro_command: `python work/static-dex/dexlib.py work/dex/classes35.dex summary 30`（36/40 同理）
- raw_excerpt:
```
=== classes35 classes 12347 strings 54808 methods 65492
 1112 kofua
  405 com/bilibili/campus
   53 app/revanced/bilibili
=== classes36 classes 1170 ...  11 kofua, 3 app/revanced/bilibili
=== classes40 classes 333 ...    2 kofua, 1 app/revanced/bilibili
所有 41 个 dex 的原始字节中，仅 classes35/36/40 出现 kofua 类。
```
- sha256:
  - work/dex/classes35.dex = fe36854c7f7e8aab9e8979c3257e385b7651510d07480b7158a44e79fa3ac8b1（与 APK 内条目一致）
  - work/dex/classes36.dex = a15fcf14c57c132a753ef09cb97e370a9d9f8fd2ab327d6290a534680eb206aa
  - work/dex/classes40.dex = 9cc22773b04ca315269a87b4268823a019ab9ab963b2d25bbfa4d857e427cf21

### E-002 模块 Application 入口：System.loadLibrary("biliroamingx")
- title: kofua.DBu 是加载原生库并初始化 BiliRoamingX 的 Application 子类
- location: classes35.dex → kofua.DBu.<clinit> / attachBaseContext / onCreate
- repro_command: `& 'D:\OpenCode Workspace\reverse-lab\toolchain\jadx\bin\jadx.bat' --single-class kofua.DBu --single-class-output work/static-dex/jadx-DBu.java -r work/dex/classes35.dex`
- raw_excerpt（work/static-dex/jadx-DBu.java）:
```
38: static {
41:     System.loadLibrary("biliroamingx");
43:     StringBuilder sbUckb = KqH.uckb("Failed to load biliroamingx library", '\n');
...
158: public void attachBaseContext(Context context) {
160:     Utils.BN = this;
168/172: registerReceiver(... "biliroamingx.action.preferences.update" / "...sync")
...
300: KqH.trK("Initializing BiliRoamingX on process " + Utils.eZX() + ...)
```
说明：libbiliroamingx.so 仅 193,416 字节，明文可打印字符串只有 2,831 条，未含 blacklist/blocked/trial/account 等关键词（见 E-013）；具体 native 逻辑由 native 分析线确认。

---

## 2. 账号等级/大会员门槛（核心）

### E-003 kofua.xEab.BN() 的门禁公式 + 原始字节码
- title: 等级>=4 且 vipType/vipStatus 均为 1 或 2 才返回 true
- location: classes35.dex → kofua.xEab.BN，method_idx=50710，code_item file offset **0x7a3f70**，insns@**0x7a3f80**，insns_size=35
- repro_command:
  - `jadx --single-class kofua.xEab --single-class-output work/static-dex/jadx-kofua.xEab.java -r work/dex/classes35.dex`（或读 work/static-dex/jadx35/sources/kofua/xEab.java:104-113）
  - smali：`work/static-dex/smali/kofua.xEab.BN.smali`（jadx-headless MCP get_method_smali）
  - 原始 units：`python work/static-dex/rawhex.py`
- raw_excerpt（Java，work/static-dex/jadx35/sources/kofua/xEab.java:104-113）:
```java
public static final boolean BN() {
    IQS iqsFWH = FWH();
    if (iqsFWH == null || iqsFWH.Zed < 4) {
        return false;
    }
    Jxnb jxnb = iqsFWH.VDkb;
    int i = jxnb.Xxo;
    int i2 = jxnb.uckb;
    return ((i == 1 || i == 2) && i2 == 1) || ((i == 1 || i == 2) && i2 == 2);
}
```
- raw_excerpt（smali，`work/static-dex/smali/kofua.xEab.BN.smali`）:
```
invoke-static {}, Lkofua/xEab;->FWH()Lkofua/IQS;
move-result-object v0
if-eqz v0, :cond_21
iget v1, v0, Lkofua/IQS;->Zed:I
const/4 v2, 0x4
if-lt v1, v2, :cond_21
iget-object v0, v0, Lkofua/IQS;->VDkb:Lkofua/Jxnb;
iget v1, v0, Lkofua/Jxnb;->Xxo:I
iget v0, v0, Lkofua/Jxnb;->uckb:I
const/4 v2, 0x2
const/4 v3, 0x1
if-eq v1, v3, :cond_17
if-ne v1, v2, :cond_1a
:cond_17
if-ne v0, v3, :cond_1a
goto :goto_20
:cond_1a
if-eq v1, v3, :cond_1e
if-ne v1, v2, :cond_21
:cond_1e
if-ne v0, v2, :cond_21
:goto_20
return v3
:cond_21
const/4 v0, 0x0
return v0
```
- raw units（code_item 0x7a3f70）:
```
0071 c617 0000 000c 0038 001d 0152 67a2 4212 2134 0018 0054 67a0 0152 6802
0052 6806 2212 1312 3132 0004 2133 0005 3033 0003 0728 3132 0004 2133 0005
2033 0003 030f 0012 000f
```

### E-004 混淆字段语义：IQS.Zed=level，Jxnb.Xxo=type，Jxnb.uckb=status
- title: kotlinx.serialization 描述符把混淆字段映射到 app.revanced.bilibili.account.model.{AccountInfo,VipUserInfo}
- location:
  - work/static-dex/jadx35/sources/kofua/oNQ.java:11,25,59,114-115
  - work/static-dex/jadx35/sources/kofua/Gcy.java:11,19-20,27-28,59-63
- repro_command: `Select-String -Path work/static-dex/jadx35/sources/kofua/oNQ.java,work/static-dex/jadx35/sources/kofua/Gcy.java -Pattern 'vxp|zHq\("(level|status|type)"|iqs.Zed|jxnb.Xxo|jxnb.uckb|vOX\((7|8|13),'`
- raw_excerpt:
```
oNQ.java:11   vxp("app.revanced.bilibili.account.model.AccountInfo", onq, 23)
oNQ.java:25  vxpVar.zHq("level", true);         // 第 13 号字段（0 起）
oNQ.java:59  int i6 = iqs.Zed;
oNQ.java:114 if (qOsBN.epI() || i6 != 0) {
oNQ.java:115     qOsBN.vOX(13, i6, dea);
Gcy.java:11   vxp("app.revanced.bilibili.account.model.VipUserInfo", gcy, 9)
Gcy.java:19-20 vxpVar.zHq("status", true); vxpVar.zHq("type", true);
Gcy.java:27-28 int i = jxnb.Xxo; int i2 = jxnb.uckb;
Gcy.java:60     qOsBN.vOX(7, i2, dea);   // status
Gcy.java:63     qOsBN.vOX(8, i, dea);    // type
```
（序列化字段按 zHq 顺序 0..8 / 0..22 排列；已与 oNQ.BN/Gcy.BN 写回序号核对。）

### E-005 总闸：kofua.nNob.BN() 未通过资格就返回默认值 jAJ
- title: 所有 Setting 包装类的 BN() 继承自 nNob，返回 (dependency==null || dependency.BN()) && xEab.Xxo() ? NNp(实际值) : jAJ(默认值)
- location: work/static-dex/jadx35/sources/kofua/nNob.java:15-20,78-81；代码偏移 classes35.dex 0x78b208（insns@0x78b218，method_idx=49852）
- repro_command: `Select-String -Path work/static-dex/jadx35/sources/kofua/nNob.java -Pattern 'BN\(\)|return \(' ; Get-Content work/static-dex/smali/kofua.nNob.BN.smali`
- raw_excerpt（Java）:
```java
public final String BN;         // 设置的 key（给 OIi 比较用）
public Object NNp;              // 当前实际值
public final Object jAJ;        // 默认值
...
public final Object BN() {
    dnab dnabVar = this.vuD;
    return ((dnabVar == null || ((Boolean) dnabVar.BN()).booleanValue()) && xEab.Xxo()) ? this.NNp : this.jAJ;
}
```
- raw_excerpt（smali）:
```
iget-object v0, p0, Lkofua/nNob;->vuD:Lkofua/dnab;
if-eqz v0, :cond_11
invoke-virtual {v0}, Lkofua/nNob;->BN()Ljava/lang/Object;
... booleanValue; if-nez v0, :cond_11 -> goto :goto_17
:cond_11
invoke-static {}, Lkofua/xEab;->Xxo()Z
move-result v0
if-nez v0, :cond_1a
:goto_17
iget-object p0, p0, Lkofua/nNob;->jAJ:Ljava/lang/Object;
return-object p0
:cond_1a
iget-object p0, p0, Lkofua/nNob;->NNp:Ljava/lang/Object;
return-object p0
```
- 子类关系（都 extends nNob，且只实现 jAJ/vuD 的加载/写回，不重写 BN）：dnab.java:4、kCI.java:4、Yuub.java:4、UXF.java:4、hvgb.java:7、FlR.java:4。jnjb.java:274-554 的 static 区用这些类声明了所有设置（如 jnjb.uckb="allow_download"、jnjb.VDkb="trial_vip_quality" 等）。
- 注意：默认值 jAJ 本身可以是 false/0/空串/null，也可以是某些默认 true 的开关；所以“关掉”是回到该功能声明的默认状态，并非一律 false。jnjb 中约 272 个设置对象都走此 getter。

### E-006 资格缓存 FWH 的计算/更新/读取
- location:
  - work/static-dex/jadx35/sources/kofua/xEab.java:29（`public static boolean FWH = BN();`）
  - xEab.java:115-128（FWH() 取账号模型，懒加载并缓存到 NNp）
  - xEab.java:252-254（Xxo(){ return FWH; }）
  - kofua/YFdb.java:47-49（case 1 刷新：xEab.FWH(); xEab.FWH = xEab.BN();）
  - kofua/Vrub.java:278-293（收到 com.bilibili.passport.ACTION_MSG：what==2 时 FWH=false；what==5 时 post YFdb(1)）
- repro_command: `python work/static-dex/xref_gate.py`
- raw_excerpt（xref_gate.py）:
```
xEab.Xxo method id {50714: 'Xxo'} FWH field id 29110
INVOKE Xxo <- Lkofua/nNob; . BN code 0x78b208 unit 17
INVOKE Xxo <- Lkofua/QjK; . aDu code 0x7408f0 unit 12
FIELD PUT access Lkofua/Vrub; . onReceive code 0x7562c8 unit 319
INVOKE Xxo <- Lkofua/YFdb; . run code 0x75a710 unit 177
FIELD PUT access Lkofua/YFdb; . run code 0x75a710 unit 1180
INVOKE Xxo <- Lkofua/vJB; . eZX code 0x7a0080 unit 31
FIELD PUT access Lkofua/xEab; . <clinit> code 0x7a3c40 unit 50
FIELD GET access Lkofua/xEab; . Xxo code 0x7a4438 unit 0
```
- Xxo() 的完整 smali（`work/static-dex/smali/kofua.xEab.Xxo.smali`）:
```
.method public static final Xxo()Z
    .registers 1
    sget-boolean v0, Lkofua/xEab;->FWH:Z
    if-eqz v0, :cond_6
    const/4 v0, 0x1
    return v0
    :cond_6
    const/4 v0, 0x0
    return v0
.end method
```
  对应 code_item 0x7a4438，insns@0x7a4448，原始 8 个 unit = `0063 71b6 0038 0004 1012 000f 0012 000f`（原始字节 `6300b6713800040012100f0012000f00`）。
- 账号模型来源（xEab.java:31-128,322-329）：FWH() 用 uckb() 取 uid；AFdb(uid) 优先从 content://<pkg>.provider.auth 查询 "info"+uid，再退回 SharedPreferences "bili.passport.auth" 的 "info"+uid，反序列化为 IQS；无 uid/无缓存返回 null→BN()=false。也就是说判定输入是宿主本地已缓存的账号资料，不是本方法内发起的网络鉴权。
- 其它直接使用 Xxo() 的点：QjK.aDu()（QjK.java:326-329，赞赏弹窗资格）；vJB.eZX()（vJB.java:53-62，仅当有资格时才持久化 SponsorBlock 的 UUID）；YFdb.java:195-202（赞赏弹窗显示条件）。均不是另一道强制退出。

### E-007 使用说明资源明文写出门槛（登录 + 等级>=4 + 大会员）
- title: biliroaming_usage_hint_message 文本
- location: resources.arsc global string index 33133 → res id **0x7f11533f** key `biliroaming_usage_hint_message`；标题 0x7f115340 `biliroaming_usage_hint_title`
- repro_command: `python work/static-dex/arsc_dump.py "biliroaming_usage_hint"`（完整文本亦可从 work/static-dex/arsc-map.json 取）
- raw_excerpt:
```
0x7f115340 string biliroaming_usage_hint_title '使用说明'
0x7f11533f string biliroaming_usage_hint_message '欢迎使用哔哩漫游X...5. 需要<b>登录</b>并且账号等级不低于<b>4级</b>且是<b>大会员</b>才能使用。6. 设置入口：我的 -> 设置 -> 哔哩漫游X。'
```
- 触发位置：kofua/LXtb.java:53-59（run() case 3）当 `!jnjb.jAJ.BN()`（jnjb.java:276 `show_hint_new`，默认 false）时在 MainActivityV2 弹窗；按钮“知道了”由 kofua/epI.java:38 将 jnjb.jAJ 写为 TRUE。它只是首次使用提示，不负责后续每次校验；后续校验由 E-003/E-005 的 Xxo()/nNob.BN() 承担。

---

## 3. classes36/classes40 的复核

### E-009 导入导出与 grep 结果
- title: jadx36/jadx40 不存在 xEab.Xxo/FWH/BN、jnjb.VDkb、trial_vip_quality 的重复实现
- repro_command:
  - 导出：`jadx -d work/static-dex/jadx36 --no-res --show-bad-code -j 4 work/dex/classes36.dex`（40 同理）
  - `Get-ChildItem work/static-dex/jadx36/sources,work/static-dex/jadx40/sources -Recurse -Include *.java | Select-String -Pattern 'Lkofua/xEab|xEab\.(Xxo|FWH|BN)\(|jnjb\.VDkb|trial_vip_quality|biliroaming_trial_vip'`
- raw_excerpt:
```
jadx36.log: ERROR - finished with errors, count: 10 ; sources 1131 files
jadx40.log: ERROR - finished with errors, count: 1  ; sources 327 files
命中数 hits=0
```
- classes36 的 kofua 类仅 10 个顶层文件：cHo、Fjfb、hxT、itt$BN、JpV、juQ、KCn、LBpb、YTX、zkB；其中只有 cHo/JpV/zkB 等读取 jnjb 的普通设置（如 jnjb.Jae、jnjb.Ahkb、jnjb.xBcb、jnjb.SEA、jnjb.pnd、jnjb.Cuc），没有资格判定复本。
- classes40 的 kofua 类仅 HXsb（读 jnjb.rgob/CVm/GMY/vOX 等普通设置）与 qVvb。无 xEab / jnjb.VDkb。
- 备注：jadx36/40 的 exit=1 是少量类反编译错误（同 jadx35 的 31 个）；但 kofua 包目标类均已产出（36: 10 文件覆盖 11 class_defs 含内部类 itt$BN；40: 2 文件覆盖 2 class_defs），未导出类中未发现额外 kofua 门禁类。

---

## 4. “无限试用会员画质”残留入口

### E-010 设置对象仍声明，但字节码中只被“排除搜索”与初始化引用
- location:
  - work/static-dex/jadx35/sources/kofua/jnjb.java:303
  - work/static-dex/jadx35/sources/kofua/OIi.java:263-269
  - work/static-dex/jadx35/sources/kofua/dfA.java:192-196（kycb(Object,Object) = equals）
  - work/static-dex/jadx35/sources/kofua/XLS.java:9-23（XLS.BN 是设置 key 字符串）
- repro_command: `python work/static-dex/xref_trial.py`
- raw_excerpt:
```
jnjb.VDkb field id 28202 type Lkofua/dnab;
FIELD GET Lkofua/OIi; . run code 0x738b00 unit 1353   # getstatic jnjb.VDkb
FIELD PUT Lkofua/jnjb; . <clinit> code 0x77bd48 unit 383 # sput 初始化
```
- Java 摘录:
```java
// jnjb.java:303
VDkb = new dnab("trial_vip_quality", false, false, null, null, 30);
// OIi.java:263-269（设置搜索结果过滤）
for (Object obj2 : listTFv) {
    XLS xls4 = (XLS) obj2;
    if (xls4.uckb != 0 && !dfA.kycb(xls4.BN, jnjb.VDkb.BN) && (!dfA.kycb(xls4.BN, "support") || QjK.aDu())) {
        arrayList4.add(obj2);
    }
}
```
- 这里 `jnjb.VDkb.BN` 是字段访问（nNob.java:15 `public final String BN` = key "trial_vip_quality"），不是调用 `BN()`；OIi 只是把该 key 从设置搜索结果中剔除。全 classes35 中对 field jnjb.VDkb 的引用只有上述两处；源码中检索 `jnjb.VDkb.BN()` 得 0 条。classes36/40 的 trial_vip_quality 命中 0。
- 结论（candidate，高置信静态）：DEX 内**没有读取该开关并执行试用次数绕过的逻辑**；若 native 层也未读取则功能已停用/待移除。未验证 native 是否通过其它桥接读取该 SharedPreferences 值。

### E-011 设置 UI 条目仍在 res/nIU.xml（“不稳定”分类下）
- title: SwitchPreferenceCompat key=trial_vip_quality，标题/摘要资源 id 0x7f115331/0x7f115330
- repro_command: `python work/static-dex/axml_scan.py`（脚本解码 APK 内 res/nIU.xml）；`python work/static-dex/arsc_dump.py "biliroaming_trial_vip_quality"`
- raw_excerpt（AXML 解码）:
```
34 ('androidx.preference.PreferenceCategory', [('layout','ref@0x7f0c05eb'), ('title','ref@0x7f11533b'), ('key','category_unstable')])
35 ('androidx.preference.SwitchPreferenceCompat', [('title','ref@0x7f115331'), ('key','trial_vip_quality'), ('summary','ref@0x7f115330')])
```
- 资源名映射:
```
0x7f115330 string biliroaming_trial_vip_quality_summary '只解决试用次数问题，能否试用取决于官方接口，如不生效，尝试将播放器版本切换为旧版。'
0x7f115331 string biliroaming_trial_vip_quality_title '无限试用会员画质'
```
- 说明：条目标题为“无限试用会员画质”，摘要写“只解决试用次数问题，能否试用取决于官方接口…”。该摘要本身指向：旧实现目标是减少/重置试用次数问题；但当前 DEX 没有找到对应实现。

### E-012 新版 DEX 中未见旧试用钩子；宿主 trial 类要区分
- title: 模块 kofua 源码中与 trial 相关的只有残留声明与 host ViewInfo 清弹窗调用
- repro_command: `Get-ChildItem work/static-dex/jadx35/sources/kofua -Filter *.java | Select-String -Pattern 'trial|TheseusPlayerVipQualityTrialService|VDkb\.BN\(\)|clearHighDefinitionTrialInfo'`
- raw_excerpt:
```
jnjb.java:303: VDkb = new dnab("trial_vip_quality", false, false, null, null, 30);
UuI.java:982:  viewInfo4.clearHighDefinitionTrialInfo();
UuI.java:1111: viewInfo4.clearHighDefinitionTrialInfo();
UuI.java:1167: viewInfo4.clearHighDefinitionTrialInfo();
```
- kofua/UuI.java 中 `clearHighDefinitionTrialInfo()` 是在处理 PlayViewReply 的 viewInfo 时清掉试用/付费提示字段（连同 clearAnimation/clearCouponInfo/clearEndPage/clearPayTip 一起），不是给非会员增加试用资格；没有引用 TheseusPlayerVipQualityTrialService。
- classes36 的 `TheseusPlayerVipQualityTrialService` 位于宿主 `com.bilibili.ship.theseus.united.page.videoquality` 包（TheseusPlayerQualityService.java:105,757,765,786-788），`mVipFree` 的读取在宿主 defpackage/gg62.java:178（playIndex.mVipFree && zIsLogin）；classes35 的 `com.bilibili.ship.theseus2...TheseusPlayerVipQualityTrialService` 字符串只是宿主类型描述符，模块 kofua 未引用该类型。classes40 的 QnTrialInfo 也是宿主 protobuf。
- 结论（candidate，高置信静态）：新版 DEX 中不存在对旧版“无限试用”播放器试用服务的模块钩子；仅保留 pref 声明、UI XML 项、资源文案和搜索过滤排除。若产品仍要实现等价效果，需要另做宿主播放器/接口侧分析，本文不臆测 native。

---

## 5. 黑名单/封禁资源（未在 DEX 找到实现，仅记录线索）

### E-013 资源表有封禁文案；dex/so 原始字节与 kofua 源码均无引用
- repro_command:
  - `python work/static-dex/arsc_dump.py "biliroaming_(blocked|unblocked_title|unblocked_description|blacklist_check_error)"`
  - `python work/static-dex/scan_gate_resources.py`（扫描 APK 内全部 .dex 与 .so 的 ASCII/UTF-16LE）
  - `python work/static-dex/so_scan.py`
  - `Get-ChildItem work/static-dex/jadx35/sources/kofua -Filter *.java | Select-String -Pattern 'blacklist|blocked|unblocked'`
- raw_excerpt:
```
0x7f11504f string biliroaming_blacklist_check_error '黑名单检查失败，即将退出哔哩哔哩'
0x7f115078 string biliroaming_blocked_description '你因违反哔哩漫游X使用规则已被拉入黑名单，模块所有功能将不可用。\n\n解封时间：%1$s'
0x7f115079 string biliroaming_blocked_description_with_reason '...解封时间：%1$s\n理由：%2$s'
0x7f11507a string biliroaming_blocked_title '封禁说明'
0x7f115333 string biliroaming_unblocked_description '你的哔哩漫游X使用资格已恢复，重启生效。'
0x7f115334 string biliroaming_unblocked_title '解禁说明'

scan_gate_resources.py → scanned-dex-so hits 0
so_scan.py → size 193416; strs 2831; hits 1 (仅字符串 "libbiliroamingx.so"); 所有关键词 ascii/utf16 计数 0

kofua 源码 grep：仅 jnjb.java:443 ignore_blacklist（SponsorBlock 无关设置）、mBB.java:108 biliroaming_comment_invalid_normal_blocked 评论状态、jnjb custom...，没有黑名单检查/弹窗/exit 调用（epI.java:41 System.exit 属使用说明弹窗“退出”按钮）。
```
- 判断（candidate）：存在服务端黑名单/远程查封的可能设计，但实现不在这些 DEX 的明文/可解析代码中；native 明文串也无命中（可能被字符串加密/控制流混淆）。建议 native 线查 libbiliroamingx.so 是否校验服务器响应后通过 JNI 调资源/退出；仅凭 DEX 不能断定已启用或可绕过。

---

## 6. F 结论清单

### F-001 模块的等级/大会员门槛在 kofua.xEab.BN()
- status: candidate（仅静态证据；无安装/动态验证，按证据链门禁不升 validated）
- evidence_ids: [E-003, E-004, E-005, E-007]
- confidence: high
- 复现步骤：读 xEab.java:104-113；核对 smali 与十六进制；用描述符映射字段含义；说明文本第 5 条一致。

### F-002 该门槛是模块本地授权判定，不是 B 站 API 鉴权
- status: candidate（静态强）
- evidence_ids: [E-003, E-004, E-006]
- confidence: high
- 依据：BN() 仅调用 FWH() 读取本地账号模型（provider.auth / SharedPreferences bili.passport.auth），无网络请求；不满足时返回 false 并在 nNob.BN() 本地回落默认值。官方服务器对具体会员接口仍有独立鉴权，与此本地门禁不同层。
- 备注：登录要求通过“无本地账号 uid/模型→FWH() null→false”间接实现；欢迎文案第 5 条直接写明“需要登录”。

### F-003 nNob.BN() 是功能开关总闸，未通过时全部设置回默认
- status: candidate（静态强）
- evidence_ids: [E-005, E-006, E-007]
- confidence: high
- 复现：nNob.java:78-81 + 子类继承关系 + smali 分支；jnjb 全部设置对象继承这些包装类。只保证经 BN() 的开关回落默认；不推定所有 hook/原生路径都立即停止（部分逻辑直接读 SharedPreferences 或其他缓存，未逐一动态验证）。

### F-004 “无限试用画质”只剩 UI/设置残留，DEX 无实际实现
- status: candidate（静态强）
- evidence_ids: [E-009, E-010, E-011, E-012]
- confidence: high（仅限所分析的三个 dex + jadx 可导出代码；native 未做反向验证）
- 复现：jnjb.java:303 声明 trial 开关；xref_trial 仅初始化 sput 与 OIi getstatic 用于排除搜索；res/nIU.xml 仍有 SwitchPreferenceCompat；kofua 源码无读取 jnjb.VDkb.BN()；classes36/40 无相关实现；宿主 TheseusPlayerVipQualityTrialService/mVipFree 属宿主代码。

### F-005 黑名单实现未在 DEX 定位
- status: candidate（未验证）
- evidence_ids: [E-013]
- confidence: medium（只能确认 DEX 无引用；native 逻辑未知）
- 建议 native 线优先查 libbiliroamingx.so 是否包含远程 blacklist 校验及 JNI 调用。

---

## 7. 最小 patch 建议（未应用，仅 offsets/字节）

目标：让 `xEab.Xxo()` 恒为 true，从而 nNob.BN() 的授权条件恒通过（保留用户设置实际值）。这是单点最小改动；改动后应仅用于本地测试副本，并重新计算 DEX 校验。

- 文件：解包后的 classes35.dex（9,669,820 字节，sha256 fe3685…ac8b1），**不要改 APK 内原条目**。
- 方法：kofua.xEab.Xxo，code_item 起始 **0x7a4438**，指令起点 **0x7a4448**。
- 原始前 8 字节（在 0x7a4448）：`63 00 b6 71 38 00 04 00` = `sget-boolean v0, Lkofua/xEab;->FWH:Z ; if-eqz v0,+4`。
- 补丁：把 0x7a4448..0x7a444b 的 4 字节 `63 00 b6 71` 改成 `12 10 00 00` =
  - `const/4 v0, 0x1`（unit 0x1012，字节 12 10）
  - `nop`（unit 0x0000，字节 00 00）
  - 后续 `if-eqz v0, :cond_6` 不跳转，`const/4 v0,1; return v0` 恒返回 true。
- 等价备选：patch `xEab.<clinit>` 里给 FWH 复制的常量，但会在 Vrub/YFdb 再次 sput 时被覆盖，不如直接改 Xxo() 稳；不建议改 BN() 里的单个条件（有多个分支）。
- 若只想去掉 nNob 这层而不影响其它 Xxo() 调用：在 nNob.BN 中让 `if-nez v0, :cond_1a` 无条件走 :cond_1a（返回 NNp），如把该 if 改为 goto :cond_1a；但 xEab.Xxo() 仍 false，QjK.aDu/vJB.eZX/YFdb 等仍受限，故首选改 Xxo()。
- 重算 DEX 头：修改完 DEX 字节后，先重算 signature：对 file 偏移 32..EOF 的 SHA-1 写入偏移 12..31；再重算 checksum：对 file 偏移 12..EOF 的 Adler-32 写入偏移 8..11（小端）。原始文件当前校验：checksum=0x8666d2ab（Adler32 与之一致），signature=8b1dfe2549479841173dd4e68106a45541a2f13e（SHA-1 与之一致）——说明偏移口径正确。
- 若打包成 APK，还需按项目既有签名/重打包流程处理；本次未改样本、未安装。

---

## 8. 产物与临时脚本

- work/static-dex/jadx35/（classes35 全量导出，约 31MB；ERROR count 31，主要是 synthetic lambda 未单独出文件）
- work/static-dex/jadx36/（classes36 导出，ERROR 10）与 work/static-dex/jadx40/（classes40 导出，ERROR 1）
- work/static-dex/smali/：kofua.xEab.BN/FWH/Xxo/AFdb/uckb、kofua.nNob.BN、kofua.dnab.jAJ、kofua.Gcy.BN、kofua.oNQ.BN、kofua.Ljd.BN 的原始 smali
- work/static-dex/dexlib.py（DEX 解析/搜索）、rawhex.py（code_item 原始字节）、xref_gate.py、xref_trial.py
- work/static-dex/arsc_dump.py → arsc-map.json（235,525 条资源）、arsc-strings.txt（196,236 条全局串）
- work/static-dex/axml_scan.py（解码 res/nIU.xml）、xml_scan.py、scan_gate_resources.py、so_scan.py、libbiliroamingx.so（仅提取副本）
- 单类反编译：work/static-dex/jadx-DBu.java、jadx-zmi.java、jadx-kofua.LXtb.java、jadx-kofua.Vrub.java、jadx-kofua.jnjb.java

## 9. 未决/下一步
1. native 线：libbiliroamingx.so（193KB，高度混淆/字符串不可读）是否实现远程黑名单检查、是否读取 trial_vip_quality；以及是否另有 native 授权门禁（DEX 只覆盖 Java 层）。
2. 动态线：在本地测试副本上验证 patch 后 xEab.Xxo() 恒 true 与设置 getter 返回实际值；注意本静态报告未执行动态验证，故所有 F 为 candidate。
3. 若要真正恢复“无限试用会员画质”，需另析宿主新版 TheseusPlayerQualityService/TheseusPlayerVipQualityTrialService 与官方接口 qnTrialInfo 逻辑；本 DEX 没有可移植的旧实现。
4. 黑名单资源名 biliroaming_blocked_* / biliroaming_blacklist_check_error 可能为未来开关或 native 使用；可查服务器/native。
