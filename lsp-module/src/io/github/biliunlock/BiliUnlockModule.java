package io.github.biliunlock;

import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.callbacks.XC_LoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.XposedHelpers;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Standalone LSPosed/Xposed legacy-API module for the unmodified closed-source
 * BiliRoamingX 1.28.7 build on Bilibili 9.22.0 (tv.danmaku.bili).
 * It lives in its own APK and never modifies or bundles the host application.
 */
public final class BiliUnlockModule implements IXposedHookLoadPackage {
    private static final String TAG = "BiliUnlock";
    private static final String PKG = "tv.danmaku.bili";
    private static final String CLS_NNOB = "kofua.nNob";
    private static final String CLS_UUI = "kofua.UuI";
    private static final String CLS_AOB = "kofua.Aob";
    private static final String CLS_GML = "com.google.protobuf.GeneratedMessageLite";
    private static final String CLS_MOSS_EX = "com.bilibili.lib.moss.api.MossException";
    private static final String CLS_RUNTIME_HELPER = "com.bilibili.lib.moss.utils.RuntimeHelper";
    private static final String CLS_NETWORK_TYPE = "com.bapis.bilibili.metadata.network.NetworkType";
    private static final String CLS_UNITE_REQ = "com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq";
    private static final String CLS_UNITE_REPLY = "com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply";
    private static final String CLS_OLD_REPLY = "com.bapis.bilibili.app.playurl.v1.PlayViewReply";
    private static final String CLS_NETWORK = "com.bapis.bilibili.metadata.network.Network";

    private static final AtomicBoolean GATE_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean REQUEST_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean REPLY_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean OLD_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean NET_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean REQ_NET_ACTIVE = new AtomicBoolean(false);
    private static final AtomicBoolean GATE_ERR = new AtomicBoolean(false);
    private static final AtomicBoolean REQUEST_ERR = new AtomicBoolean(false);
    private static final AtomicBoolean REPLY_ERR = new AtomicBoolean(false);
    private static final AtomicBoolean OLD_ERR = new AtomicBoolean(false);
    private static final AtomicBoolean OLD_AB_ERR = new AtomicBoolean(false);
    private static final AtomicBoolean NET_ERR = new AtomicBoolean(false);
    private static final AtomicInteger GATE_TOTAL = new AtomicInteger(0);
    private static final AtomicInteger GATE_ACTUAL_TRUE = new AtomicInteger(0);
    private static final AtomicBoolean INTEGRITY_SHORTCUT_ACTIVE = new AtomicBoolean(false);

    @Override
    public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lpparam) {
        if (lpparam == null || !PKG.equals(lpparam.packageName)) return;
        final ClassLoader cl = lpparam.classLoader;
        if (cl == null) return;
        boolean gate = false, unite = false, old = false, network = false;
        try { hookGate(cl); gate = true; } catch (Throwable t) { logErrorOnce(GATE_ERR, "install gate hook", t); }
        try { hookUnite(cl); unite = true; } catch (Throwable t) { logErrorOnce(REQUEST_ERR, "install Unite hooks", t); }
        try { hookOld(cl); old = true; } catch (Throwable t) { logErrorOnce(OLD_ERR, "install legacy response hook", t); }
        try { hookNetwork(cl); network = true; } catch (Throwable t) { logErrorOnce(NET_ERR, "install network hooks", t); }
        boolean integrity = false;
        try { hookIntegrityShortcut(cl); integrity = true; } catch (Throwable t) { logErrorOnce(GATE_ERR, "install integrity shortcut", t); }
        XposedBridge.log(TAG + ": loaded pkg=" + lpparam.packageName + " process=" + lpparam.processName
                + " gate=" + gate + " unite=" + unite + " legacy=" + old + " network=" + network + " integrity=" + integrity);
    }

    private static void hookGate(ClassLoader cl) throws Throwable {
        Class<?> nNob = XposedHelpers.findClass(CLS_NNOB, cl);
        XposedHelpers.findAndHookMethod(nNob, "BN", new XC_MethodHook() {
            @Override public void beforeHookedMethod(MethodHookParam param) {
                try {
                    Object value = computeGateValue(param.thisObject);
                    param.setResult(value);
                    GATE_TOTAL.incrementAndGet();
                    if (Boolean.TRUE.equals(value)) GATE_ACTUAL_TRUE.incrementAndGet();
                    if (GATE_ACTIVE.compareAndSet(false, true)) {
                        XposedBridge.log(TAG + ": gate hook active (nNob.BN skips local eligibility)");
                    }
                } catch (Throwable t) {
                    logErrorOnce(GATE_ERR, "gate callback; original method fallback", t);
                }
            }
        });
    }

    /**
     * Gate-off semantics without nested hook dispatch or Java recursion: walk the parent
     * chain iteratively to the root, then evaluate each node from root back to self.
     * Every ancestor must resolve true; a false parent selects its child default jAJ.
     * Identity-based cycle detection fails closed to self default if malformed data loops.
     */
    public static Object computeGateValue(Object self) {
        if (self == null) throw new IllegalArgumentException("self == null");
        ArrayList<Object> chain = new ArrayList<Object>();
        IdentityHashMap<Object, Boolean> seen = new IdentityHashMap<Object, Boolean>();
        Object current = self;
        while (current != null) {
            if (seen.put(current, Boolean.TRUE) != null) {
                return XposedHelpers.getObjectField(self, "jAJ");
            }
            chain.add(current);
            current = XposedHelpers.getObjectField(current, "vuD");
        }
        Object value = null;
        for (int i = chain.size() - 1; i >= 0; i--) {
            Object node = chain.get(i);
            if (i == chain.size() - 1 || toBoolean(value)) {
                value = XposedHelpers.getObjectField(node, "NNp");
            } else {
                value = XposedHelpers.getObjectField(node, "jAJ");
            }
        }
        return value;
    }

    private static boolean toBoolean(Object value) {
        if (value instanceof Boolean) return ((Boolean) value).booleanValue();
        return value != null && Boolean.parseBoolean(String.valueOf(value));
    }

    /**
     * The closed-source hardening code native-scans ART internals from Utils.c().
     * Under MuMu Houdini that native scan dereferences a missing DT_SYMTAB and
     * crashes a background thread. Utils.c() is the boolean "original APK"
     * verifier; the host APK is left untouched, so return its genuine-APK result
     * without entering the fragile native scan. No host DEX or native code is patched.
     */
    private static void hookIntegrityShortcut(ClassLoader cl) throws Throwable {
        Class<?> utils = XposedHelpers.findClass("app.revanced.bilibili.utils.Utils", cl);
        XposedHelpers.findAndHookMethod(utils, "c", new XC_MethodHook() {
            @Override public void beforeHookedMethod(MethodHookParam param) {
                param.setResult(Boolean.TRUE);
                if (INTEGRITY_SHORTCUT_ACTIVE.compareAndSet(false, true)) {
                    XposedBridge.log(TAG + ": integrity verifier shortcut active (genuine-APK result, native ART scan avoided)");
                }
            }
        });
    }

    public static boolean isIntegrityShortcutActive() {
        return INTEGRITY_SHORTCUT_ACTIVE.get();
    }

    private static void hookUnite(ClassLoader cl) throws Throwable {
        Class<?> uuI = XposedHelpers.findClass(CLS_UUI, cl);
        final Class<?> gml = XposedHelpers.findClass(CLS_GML, cl);
        final Class<?> moss = XposedHelpers.findClass(CLS_MOSS_EX, cl);
        XposedHelpers.findAndHookMethod(uuI, "kycb", gml, new XC_MethodHook() {
            @Override public void afterHookedMethod(MethodHookParam param) {
                try {
                    if (param.getThrowable() != null) return;
                    Object req = (param.args != null && param.args.length > 0) ? param.args[0] : null;
                    if (mutateUniteRequest(req) && REQUEST_ACTIVE.compareAndSet(false, true)) {
                        XposedBridge.log(TAG + ": Unite request hook active (isNeedTrial=true, download=0)");
                    }
                } catch (Throwable t) {
                    logErrorOnce(REQUEST_ERR, "Unite request callback", t);
                }
            }
        });
        XposedHelpers.findAndHookMethod(uuI, "vuD", String.class, gml, gml, moss, new XC_MethodHook() {
            @Override public void afterHookedMethod(MethodHookParam param) {
                try {
                    if (param.getThrowable() != null) return;
                    Object req = (param.args != null && param.args.length > 1) ? param.args[1] : null;
                    if (!isUniteDownloadZero(req)) return;
                    Object reply = param.getResult();
                    int changes = mutateUniteReply(reply);
                    if (changes != 0 && REPLY_ACTIVE.compareAndSet(false, true)) {
                        XposedBridge.log(TAG + ": Unite response hook active (changes=" + changes + ")");
                    }
                } catch (Throwable t) {
                    logErrorOnce(REPLY_ERR, "Unite response callback", t);
                }
            }
        });
    }

    private static void hookOld(ClassLoader cl) throws Throwable {
        Class<?> aob = XposedHelpers.findClass(CLS_AOB, cl);
        final Class<?> gml = XposedHelpers.findClass(CLS_GML, cl);
        final Class<?> moss = XposedHelpers.findClass(CLS_MOSS_EX, cl);
        XposedHelpers.findAndHookMethod(aob, "vuD", String.class, gml, gml, moss, new XC_MethodHook() {
            @Override public void afterHookedMethod(MethodHookParam param) {
                try {
                    if (param.getThrowable() != null) return;
                    Object req = (param.args != null && param.args.length > 1) ? param.args[1] : null;
                    if (!isDownloadZero(req)) return;
                    Object reply = param.getResult();
                    int changes = mutateOldReply(reply);
                    if (changes != 0 && OLD_ACTIVE.compareAndSet(false, true)) {
                        XposedBridge.log(TAG + ": legacy PlayViewReply hook active (changes=" + changes + ")");
                    }
                } catch (Throwable t) {
                    logErrorOnce(OLD_ERR, "legacy response callback", t);
                }
            }
        });
    }

    private static void hookNetwork(ClassLoader cl) throws Throwable {
        Class<?> runtime = XposedHelpers.findClass(CLS_RUNTIME_HELPER, cl);
        Class<?> networkType = XposedHelpers.findClass(CLS_NETWORK_TYPE, cl);
        final int wifiValue = XposedHelpers.getStaticIntField(networkType, "WIFI_VALUE");
        XposedHelpers.findAndHookMethod(runtime, "net", new XC_MethodHook() {
            @Override public void beforeHookedMethod(MethodHookParam param) {
                try {
                    param.setResult(Integer.valueOf(wifiValue));
                    if (NET_ACTIVE.compareAndSet(false, true)) {
                        XposedBridge.log(TAG + ": network hook active (RuntimeHelper.net -> WIFI)");
                    }
                } catch (Throwable t) {
                    logErrorOnce(NET_ERR, "RuntimeHelper.net callback", t);
                }
            }
        });
        XposedHelpers.findAndHookMethod(runtime, "reqNetwork", new XC_MethodHook() {
            @Override public void afterHookedMethod(MethodHookParam param) {
                try {
                    if (param.getThrowable() != null) return;
                    Object network = param.getResult();
                    if (network != null) {
                        boolean changed = forceWifiNetwork(network, network.getClass().getClassLoader());
                        if (REQ_NET_ACTIVE.compareAndSet(false, true)) {
                            XposedBridge.log(TAG + ": RuntimeHelper.reqNetwork hook active"
                                    + (changed ? " (result rewritten to WIFI)" : " (already WIFI)"));
                        }
                    }
                } catch (Throwable t) {
                    logErrorOnce(NET_ERR, "RuntimeHelper.reqNetwork callback", t);
                }
            }
        });
    }

    /** Sets PlayViewUniteReq.vod.isNeedTrial=true only for non-download requests. */
    public static boolean mutateUniteRequest(Object req) {
        if (req == null || !isInstanceOf(req, CLS_UNITE_REQ)) return false;
        Object vod = XposedHelpers.callMethod(req, "getVod");
        if (vod == null) return false;
        if (getInt(vod, "getDownload") != 0) return false;
        if (getBool(vod, "getIsNeedTrial")) return false;
        XposedHelpers.callMethod(vod, "setIsNeedTrial", Boolean.TRUE);
        return getBool(vod, "getIsNeedTrial");
    }

    /** Return bit 0: QnTrialInfo cleared; bit 1: at least one guarded DASH stream rewritten. */
    public static int mutateUniteReply(Object reply) {
        if (reply == null || !isInstanceOf(reply, CLS_UNITE_REPLY)) return 0;
        int changes = 0;
        if (getBool(reply, "hasQnTrialInfo")) {
            XposedHelpers.callMethod(reply, "clearQnTrialInfo");
            changes |= 1;
        }
        Object vodInfo = XposedHelpers.callMethod(reply, "getVodInfo");
        if (vodInfo == null) return changes;
        Object listObject = XposedHelpers.callMethod(vodInfo, "getStreamListList");
        if (!(listObject instanceof List)) return changes;
        List<?> streams = (List<?>) listObject;
        for (int i = 0; i < streams.size(); i++) {
            Object stream = streams.get(i);
            if (stream == null || !getBool(stream, "hasDashVideo")) continue;
            Object info = XposedHelpers.callMethod(stream, "getStreamInfo");
            if (info == null || !getBool(info, "getNeedVip")) continue;
            XposedHelpers.callMethod(info, "setNeedVip", Boolean.FALSE);
            XposedHelpers.callMethod(info, "setVipFree", Boolean.TRUE);
            changes |= 2;
        }
        return changes;
    }

    /** Return bit 0: clearAb invoked; bit 1: at least one guarded legacy DASH stream rewritten. */
    public static int mutateOldReply(Object reply) {
        if (reply == null || !isInstanceOf(reply, CLS_OLD_REPLY)) return 0;
        int changes = 0;
        try {
            XposedHelpers.callMethod(reply, "clearAb");
            changes |= 1;
        } catch (Throwable t) {
            logErrorOnce(OLD_AB_ERR, "clearAb", t);
        }
        Object videoInfo = XposedHelpers.callMethod(reply, "getVideoInfo");
        if (videoInfo == null) return changes;
        Object listObject = XposedHelpers.callMethod(videoInfo, "getStreamListList");
        if (!(listObject instanceof List)) return changes;
        List<?> streams = (List<?>) listObject;
        for (int i = 0; i < streams.size(); i++) {
            Object stream = streams.get(i);
            if (stream == null || !getBool(stream, "hasDashVideo")) continue;
            Object info = XposedHelpers.callMethod(stream, "getStreamInfo");
            if (info == null || !getBool(info, "getNeedVip")) continue;
            XposedHelpers.callMethod(info, "setNeedVip", Boolean.FALSE);
            XposedHelpers.callMethod(info, "setVipFree", Boolean.TRUE);
            changes |= 2;
        }
        return changes;
    }

    /** Public one-arg variant used by diagnostics; production hook passes the host classloader. */
    public static boolean forceWifiNetwork(Object network) {
        if (network == null || !isInstanceOf(network, CLS_NETWORK)) return false;
        return forceWifiNetwork(network, network.getClass().getClassLoader());
    }

    private static boolean forceWifiNetwork(Object network, ClassLoader cl) {
        if (network == null || !isInstanceOf(network, CLS_NETWORK)) return false;
        Class<?> nt = XposedHelpers.findClass(CLS_NETWORK_TYPE, cl);
        Object wifi = XposedHelpers.getStaticObjectField(nt, "WIFI");
        Object current = XposedHelpers.callMethod(network, "getType");
        if (current == wifi || (current != null && "WIFI".equals(String.valueOf(current)))) return false;
        XposedHelpers.callMethod(network, "setType", wifi);
        try { XposedHelpers.setIntField(network, "memoizedSerializedSize", -1); } catch (Throwable ignored) { }
        return true;
    }

    /** Unite requests carry download on req.vod; legacy PlayViewReq carries it directly. */
    private static boolean isUniteDownloadZero(Object req) {
        if (req == null || !isInstanceOf(req, CLS_UNITE_REQ)) return false;
        Object vod = XposedHelpers.callMethod(req, "getVod");
        return vod != null && getInt(vod, "getDownload") == 0;
    }

    private static boolean isDownloadZero(Object req) {
        if (req == null) return false;
        return getInt(req, "getDownload") == 0;
    }

    private static boolean isInstanceOf(Object obj, String className) {
        for (Class<?> c = obj.getClass(); c != null; c = c.getSuperclass()) {
            if (className.equals(c.getName())) return true;
        }
        return false;
    }

    private static int getInt(Object target, String method) {
        Object value = XposedHelpers.callMethod(target, method);
        if (value instanceof Number) return ((Number) value).intValue();
        return Integer.parseInt(String.valueOf(value));
    }

    private static boolean getBool(Object target, String method) {
        Object value = XposedHelpers.callMethod(target, method);
        if (value instanceof Boolean) return ((Boolean) value).booleanValue();
        if (value instanceof Number) return ((Number) value).intValue() != 0;
        return Boolean.parseBoolean(String.valueOf(value));
    }

    private static void logErrorOnce(AtomicBoolean marker, String where, Throwable t) {
        if (marker.compareAndSet(false, true)) {
            XposedBridge.log(TAG + ": " + where + " failed: " + t);
            try { XposedBridge.log(t); } catch (Throwable ignored) { }
        }
    }

    // Read-only diagnostics for VM verification (no app data is returned).
    public static boolean isGateHookActive() { return GATE_ACTIVE.get(); }
    public static boolean isRequestHookActive() { return REQUEST_ACTIVE.get(); }
    public static boolean isReplyHookActive() { return REPLY_ACTIVE.get(); }
    public static boolean isOldHookActive() { return OLD_ACTIVE.get(); }
    public static boolean isNetHookActive() { return NET_ACTIVE.get(); }
    public static boolean isReqNetHookActive() { return REQ_NET_ACTIVE.get(); }
    public static int getGateTotalCount() { return GATE_TOTAL.get(); }
    public static int getGateActualTrueCount() { return GATE_ACTUAL_TRUE.get(); }
}
