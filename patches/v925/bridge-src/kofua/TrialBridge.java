package kofua;
import android.util.Log;
import java.lang.reflect.*;
import java.util.*;

/** Runtime bridge for the reassembled classes36 request/reply messages. All failures are contained. */
public final class TrialBridge {
  static final String TAG = "BiliRoamingX-Unlock";

  static Object call(Object target, String name, Object... args) throws Exception {
    Class<?> c = target.getClass();
    for (Method m : c.getMethods()) {
      if (!m.getName().equals(name) || m.getParameterCount() != args.length) continue;
      Class<?>[] pt = m.getParameterTypes();
      boolean ok = true;
      for (int i = 0; i < args.length; i++) {
        if (args[i] != null && !pt[i].isInstance(args[i])) {
          if (pt[i].isPrimitive() && (args[i] instanceof Number || args[i] instanceof Boolean)) continue;
          ok = false;
          break;
        }
      }
      if (ok) return m.invoke(target, args);
    }
    throw new NoSuchMethodException(c.getName() + "." + name + "/" + args.length);
  }

  public static void unlockRequest(Object req) {
    try {
      Object vod = call(req, "getVod");
      Log.e(TAG, "BRIDGE_REQ vod=" + (vod != null));
      if (vod == null) return;
      call(vod, "setIsNeedTrial", Boolean.TRUE);
      call(vod, "setFnval", Integer.valueOf(0x14fd4));
      call(vod, "setFourk", Boolean.TRUE);
      Object checked = call(req, "getVod");
      Log.e(TAG, "BRIDGE_REQ_OK trial=" + call(checked, "getIsNeedTrial") +
          " fnval=" + call(checked, "getFnval") + " fourk=" + call(checked, "getFourk"));
    } catch (Throwable t) {
      Log.e(TAG, "BRIDGE_REQ_ERR " + Log.getStackTraceString(t));
    }
    // Keep the original kbb side effects that do not require a direct generated call.
    try {
      Object extras = call(req, "getMutableExtraContentMap");
      boolean extraSet = false;
      if (extras instanceof Map) {
        ((Map) extras).put("is_need_view_info", "true");
        extraSet = true;
      }
      Object download = call(call(req, "getVod"), "getDownload");
      Log.e(TAG, "BRIDGE_REQ_COMPAT extraSet=" + extraSet + " download=" + download);
    } catch (Throwable t) {
      Log.e(TAG, "BRIDGE_REQ_COMPAT_ERR " + Log.getStackTraceString(t));
    }
  }

  static boolean hasVideoPayload(Object stream) {
    for (String name : new String[]{"hasDashVideo", "hasMultiDashVideo", "hasSegmentVideo"}) {
      try { if (Boolean.TRUE.equals(call(stream, name))) return true; } catch (Throwable ignored) {}
    }
    return false;
  }

  public static void unlockReply(Object reply) {
    try {
      if (reply == null) { Log.e(TAG, "BRIDGE_REPLY_NULL"); return; }
      if (!reply.getClass().getName().equals("com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply")) return;
      boolean hadTrial = Boolean.TRUE.equals(call(reply, "hasQnTrialInfo"));
      if (hadTrial) call(reply, "clearQnTrialInfo");
      int changed = 0, media = 0, total = 0;
      Object vodInfo = call(reply, "getVodInfo");
      if (vodInfo != null) {
        Object listObj = call(vodInfo, "getStreamListList");
        if (listObj instanceof List) {
          for (Object stream : (List<?>) listObj) {
            total++;
            if (!hasVideoPayload(stream)) continue;
            media++;
            Object info = call(stream, "getStreamInfo");
            if (info == null) continue;
            if (Boolean.TRUE.equals(call(info, "getNeedVip"))) {
              call(info, "setNeedVip", Boolean.FALSE);
              call(info, "setVipFree", Boolean.TRUE);
              changed++;
            }
          }
        }
      }
      Log.e(TAG, "BRIDGE_REPLY_OK hasQn=" + hadTrial + " cleared=" + hadTrial +
          " total=" + total + " media=" + media + " changed=" + changed);
    } catch (Throwable t) {
      Log.e(TAG, "BRIDGE_REPLY_ERR " + Log.getStackTraceString(t));
    }
  }
}
