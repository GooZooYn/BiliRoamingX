'use strict';
// Dynamic black-box verification of the installed standalone LSPosed module.
// Runs inside tv.danmaku.bili through frida-java-bridge and mutates only synthetic
// protobuf objects, plus one temporary restore-on-exit gate-field probe.
var bridge = require('../../../chat/member-demo-vip/frida/agent/node_modules/frida-java-bridge');
globalThis.Java = bridge.default || bridge;

function errText(e) { return String(e) + (e && e.stack ? ' | ' + String(e.stack) : ''); }
function jbool(v) {
  if (v === true || String(v) === 'true') return true;
  if (v === false || String(v) === 'false') return false;
  try { if (v !== null && typeof v.booleanValue === 'function') return v.booleanValue() === true; } catch (e) {}
  return false;
}
function jint(v) { if (typeof v === 'number') return v; return parseInt(String(v), 10); }
function boxInt(v) { return Java.use('java.lang.Integer').$new(v); }
function callM(obj, name, args) {
  var ms = obj.getClass().getMethods();
  for (var i = 0; i < ms.length; i++) {
    var m = ms[i];
    if (String(m.getName()) === name && m.getParameterCount() === args.length) {
      m.setAccessible(true);
      return m.invoke(obj, args);
    }
  }
  throw new Error('no method ' + name + '/' + args.length + ' on ' + obj.getClass().getName());
}
function findField(obj, name) {
  var c = obj.getClass();
  while (c !== null) {
    try { var f = c.getDeclaredField(name); f.setAccessible(true); return f; } catch (e) {}
    c = c.getSuperclass();
  }
  throw new Error('field not found ' + name + ' on ' + obj.getClass().getName());
}
function getField(obj, name) { return findField(obj, name).get(obj); }
function setField(obj, name, value) { findField(obj, name).set(obj, value); }
function setIntField(obj, name, value) { findField(obj, name).setInt(obj, value); }
function getStaticField(cls, name) {
  var f = cls.class.getDeclaredField(name); f.setAccessible(true); return f.get(null);
}
function invokeStatic(cls, name, args) {
  var ms = cls.class.getDeclaredMethods();
  for (var i = 0; i < ms.length; i++) {
    var m = ms[i];
    if (String(m.getName()) === name && m.getParameterCount() === args.length) {
      m.setAccessible(true); return m.invoke(null, args);
    }
  }
  throw new Error('no static method ' + name + '/' + args.length + ' on ' + cls.class.getName());
}
function loadModuleClass() {
  var loaders = Java.enumerateClassLoadersSync();
  for (var i = 0; i < loaders.length; i++) {
    try { return loaders[i].loadClass('io.github.biliunlock.BiliUnlockModule'); } catch (e) {}
  }
  throw new Error('BiliUnlockModule not found in ' + loaders.length + ' classloaders');
}
var moduleClass = null;
function moduleStatic(name, args) {
  if (moduleClass === null) moduleClass = loadModuleClass();
  var ms = moduleClass.getDeclaredMethods();
  for (var i = 0; i < ms.length; i++) {
    var m = ms[i];
    if (String(m.getName()) === name && m.getParameterCount() === args.length) {
      m.setAccessible(true);
      return m.invoke(null, args);
    }
  }
  throw new Error('module method not found: ' + name + '/' + args.length);
}
function staticFlag(name) {
  try { return { ok: true, value: jbool(moduleStatic(name, [])) }; }
  catch (e) { return { ok: false, error: errText(e) }; }
}
function staticInt(name) {
  try { return { ok: true, value: jint(moduleStatic(name, [])) }; }
  catch (e) { return { ok: false, error: errText(e) }; }
}
function activeFlags() {
  return {
    moduleClass: moduleClass ? String(moduleClass.getName()) : null,
    gate: staticFlag('isGateHookActive'),
    request: staticFlag('isRequestHookActive'),
    reply: staticFlag('isReplyHookActive'),
    old: staticFlag('isOldHookActive'),
    net: staticFlag('isNetHookActive'),
    reqNet: staticFlag('isReqNetHookActive'),
    gateTotal: staticInt('getGateTotalCount'),
    gateActualTrue: staticInt('getGateActualTrueCount')
  };
}

// 1) Gate semantics on the real settings descriptor, restored afterwards.
function testGate() {
  var out = { ok: false, errors: [] };
  try {
    var Jnjb = Java.use('kofua.jnjb');
    var descriptor = Jnjb.VDkb.value;
    out.descriptorClass = String(descriptor.getClass().getName());
    var origNNp = getField(descriptor, 'NNp');
    var origJAJ = getField(descriptor, 'jAJ');
    out.originalNNp = jbool(origNNp);
    out.defaultJAJ = jbool(origJAJ);
    var Xe = Java.use('kofua.xEab');
    out.xEabXxo = jbool(invokeStatic(Xe, 'Xxo', []));
    out.xEabBN = jbool(invokeStatic(Xe, 'BN', []));
    var parent = getField(descriptor, 'vuD');
    out.parentNull = parent === null;
    out.hooked = true;
    try {
      var BooleanClass = Java.use('java.lang.Boolean');
      setField(descriptor, 'NNp', BooleanClass.$new(true));
      out.readbackNNpTrue = jbool(getField(descriptor, 'NNp'));
      out.helperComputedWhenTrue = jbool(moduleStatic('computeGateValue', [descriptor]));
      // Reading through the native Frida bridge can invoke the saved original ArtMethod
      // and bypass LSPosed's replacement. The real callback coverage is evidenced separately
      // by the module's gateTotal/gateActualTrue counters accumulated from app calls.
      try { out.fridaOriginalInvocationWhenTrue = jbool(descriptor.BN()); } catch (e2) { out.fridaOriginalInvocationError = errText(e2); }
      setField(descriptor, 'NNp', BooleanClass.$new(false));
      out.readbackNNpFalse = jbool(getField(descriptor, 'NNp'));
      out.helperComputedWhenFalse = jbool(moduleStatic('computeGateValue', [descriptor]));
    } finally {
      setField(descriptor, 'NNp', origNNp);
      setField(descriptor, 'jAJ', origJAJ);
    }
    out.restoredNNp = jbool(getField(descriptor, 'NNp'));
    out.restoredJAJ = jbool(getField(descriptor, 'jAJ'));
    out.ok = out.helperComputedWhenTrue === true && out.helperComputedWhenFalse === false && out.restoredNNp === out.originalNNp; 
  } catch (e) { out.errors.push(errText(e)); }
  return out;
}
var FALSE_BOX;
function initBoxes() { FALSE_BOX = Java.use('java.lang.Boolean').valueOf(false); }

// 2) Network forcing: actual hooked RuntimeHelper methods + synthetic default Network.
function testNetwork() {
  var out = { ok: false, errors: [] };
  try {
    var RH = Java.use('com.bilibili.lib.moss.utils.RuntimeHelper');
    var NT = Java.use('com.bapis.bilibili.metadata.network.NetworkType');
    var wifiValue = jint(getStaticField(NT, 'WIFI_VALUE'));
    var wifiEnum = getStaticField(NT, 'WIFI');
    out.wifiValue = wifiValue;
    var runtimeInstance = RH.INSTANCE.value;
    out.runtimeHelperClass = runtimeInstance === null ? null : String(runtimeInstance.getClass().getName());
    out.runtimeNetReturn = jint(runtimeInstance.net());
    out.runtimeNetIsWifi = out.runtimeNetReturn === wifiValue;
    var reqNet = runtimeInstance.reqNetwork();
    out.reqNetworkClass = reqNet === null ? null : String(reqNet.getClass().getName());
    if (reqNet !== null) {
      var reqType = reqNet.getType();
      out.reqNetworkType = String(reqType);
      out.reqNetworkIsWifi = out.reqNetworkType === 'WIFI';
    }
    var Network = Java.use('com.bapis.bilibili.metadata.network.Network');
    var net = Network.newBuilder().build();
    out.syntheticBefore = String(callM(net, 'getType', []));
    out.syntheticChanged = jbool(moduleStatic('forceWifiNetwork', [net]));
    out.syntheticAfter = String(callM(net, 'getType', []));
    out.syntheticAfterIsWifi = out.syntheticAfter === 'WIFI';
    out.syntheticSecondChanged = jbool(moduleStatic('forceWifiNetwork', [net]));
    out.ok = out.runtimeNetIsWifi && out.syntheticChanged === true && out.syntheticAfterIsWifi === true && out.syntheticSecondChanged === false && (reqNet === null || out.reqNetworkIsWifi === true);
  } catch (e) { out.errors.push(errText(e)); }
  return out;
}

// 3) Unite request gating and mutation.
function buildUniteReq(download) {
  var VV = Java.use('com.bapis.bilibili.playershared.VideoVod');
  var vv = VV.newBuilder().build();
  if (download !== 0) setIntField(vv, 'download_', download);
  var REQ = Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq');
  return REQ.newBuilder().setVod(vv).build();
}
function testRequest() {
  var out = { ok: false, errors: [] };
  try {
    var req0 = buildUniteReq(0);
    var vod0 = callM(req0, 'getVod', []);
    out.downloadBefore = jint(callM(vod0, 'getDownload', []));
    out.trialBefore = jbool(callM(vod0, 'getIsNeedTrial', []));
    out.changed0 = jbool(moduleStatic('mutateUniteRequest', [req0]));
    var vod0after = callM(req0, 'getVod', []);
    out.downloadAfter = jint(callM(vod0after, 'getDownload', []));
    out.trialAfter = jbool(callM(vod0after, 'getIsNeedTrial', []));
    out.secondCallChanged = jbool(moduleStatic('mutateUniteRequest', [req0]));
    var req1 = buildUniteReq(1);
    var vod1 = callM(req1, 'getVod', []);
    out.download1Before = jint(callM(vod1, 'getDownload', []));
    out.changedDownload1 = jbool(moduleStatic('mutateUniteRequest', [req1]));
    var vod1after = callM(req1, 'getVod', []);
    out.download1TrialAfter = jbool(callM(vod1after, 'getIsNeedTrial', []));
    out.ok = out.downloadBefore === 0 && out.trialBefore === false && out.changed0 === true && out.downloadAfter === 0 && out.trialAfter === true && out.secondCallChanged === false && out.download1Before === 1 && out.changedDownload1 === false && out.download1TrialAfter === false;
  } catch (e) { out.errors.push(errText(e)); }
  return out;
}

// 4) Unite response semantics with synthetic, mutable protobuf objects.
function buildUniteReply(opts) {
  var PS = 'com.bapis.bilibili.playershared.';
  var SI = Java.use(PS + 'StreamInfo');
  var si = SI.newBuilder().setNeedVip(opts.needVip).setVipFree(false).setQuality(opts.quality).build();
  var ST = Java.use(PS + 'Stream');
  var sb = ST.newBuilder().setStreamInfo(si);
  if (opts.dash) {
    var DV = Java.use(PS + 'DashVideo');
    sb = sb.setDashVideo(DV.getDefaultInstance());
  }
  var stream = sb.build();
  var VOD = Java.use(PS + 'VodInfo');
  var vod = VOD.newBuilder().addStreamList(stream).setQuality(opts.quality).build();
  var REP = Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply');
  var rb = REP.newBuilder().setVodInfo(vod);
  if (opts.qnTrial) {
    var QT = Java.use(PS + 'QnTrialInfo');
    rb = rb.setQnTrialInfo(QT.newBuilder().setTrialAble(true).build());
  }
  return rb.build();
}
function replyState(reply) {
  var out = {};
  out.hasQnTrialInfo = jbool(callM(reply, 'hasQnTrialInfo', []));
  var vod = callM(reply, 'getVodInfo', []);
  var list = callM(vod, 'getStreamListList', []);
  out.vodQuality = jint(callM(vod, 'getQuality', []));
  out.streamCount = jint(callM(list, 'size', []));
  out.streams = [];
  for (var i = 0; i < out.streamCount; i++) {
    var st = callM(list, 'get', [boxInt(i)]);
    var s = { hasDashVideo: jbool(callM(st, 'hasDashVideo', [])) };
    var info = callM(st, 'getStreamInfo', []);
    s.needVip = jbool(callM(info, 'getNeedVip', []));
    s.vipFree = jbool(callM(info, 'getVipFree', []));
    s.quality = jint(callM(info, 'getQuality', []));
    out.streams.push(s);
  }
  return out;
}
function testReply() {
  var out = { ok: false, cases: {}, errors: [] };
  try {
    var pos = buildUniteReply({needVip:true, vipFree:false, quality:80, dash:true, qnTrial:true});
    out.cases.positiveBefore = replyState(pos);
    out.cases.positiveChanges = jint(moduleStatic('mutateUniteReply', [pos]));
    out.cases.positiveAfter = replyState(pos);
    out.cases.secondChanges = jint(moduleStatic('mutateUniteReply', [pos]));
    var negVip = buildUniteReply({needVip:false, vipFree:false, quality:80, dash:true, qnTrial:false});
    out.cases.needVipFalseChanges = jint(moduleStatic('mutateUniteReply', [negVip]));
    out.cases.needVipFalseAfter = replyState(negVip);
    var negDash = buildUniteReply({needVip:true, vipFree:false, quality:80, dash:false, qnTrial:false});
    out.cases.nonDashChanges = jint(moduleStatic('mutateUniteReply', [negDash]));
    out.cases.nonDashAfter = replyState(negDash);
    out.cases.nonDashNeedVipAfter = out.cases.nonDashAfter.streams[0].needVip;
    out.cases.nonDashVipFreeAfter = out.cases.nonDashAfter.streams[0].vipFree;
    var onlyTrial = buildUniteReply({needVip:false, vipFree:false, quality:80, dash:true, qnTrial:true});
    out.cases.onlyTrialClearChanges = jint(moduleStatic('mutateUniteReply', [onlyTrial]));
    out.cases.onlyTrialClearAfter = replyState(onlyTrial);
    var posState = out.cases.positiveAfter;
    out.ok = out.cases.positiveChanges === 3 &&
      out.cases.positiveBefore.streams[0].needVip === true &&
      posState.streams[0].needVip === false && posState.streams[0].vipFree === true &&
      posState.streams[0].quality === 80 && posState.vodQuality === 80 && posState.hasQnTrialInfo === false &&
      out.cases.secondChanges === 0 &&
      out.cases.needVipFalseChanges === 0 && out.cases.needVipFalseAfter.streams[0].needVip === false && out.cases.needVipFalseAfter.streams[0].vipFree === false &&
      out.cases.nonDashChanges === 0 && out.cases.nonDashNeedVipAfter === true && out.cases.nonDashVipFreeAfter === false &&
      out.cases.onlyTrialClearChanges === 1 && out.cases.onlyTrialClearAfter.hasQnTrialInfo === false;
    // Non-DASH stream carries a StreamInfo but no dashVideo; verify needVip/vipFree untouched via a direct side probe omitted from replyState.
  } catch (e) { out.errors.push(errText(e)); }
  return out;
}

// 5) Legacy playurl response semantics.
function buildOldReply(opts) {
  var PL = 'com.bapis.bilibili.app.playurl.v1.';
  var SI = Java.use(PL + 'StreamInfo');
  var si = SI.newBuilder().setNeedVip(opts.needVip).setVipFree(false).setQuality(opts.quality).build();
  var ST = Java.use(PL + 'Stream');
  var sb = ST.newBuilder().setStreamInfo(si);
  if (opts.dash) {
    var DV = Java.use(PL + 'DashVideo');
    sb = sb.setDashVideo(DV.getDefaultInstance());
  }
  var stream = sb.build();
  var VI = Java.use(PL + 'VideoInfo');
  var vi = VI.newBuilder().addStreamList(stream).setQuality(opts.quality).build();
  var REP = Java.use(PL + 'PlayViewReply');
  return REP.newBuilder().setVideoInfo(vi).build();
}
function oldState(reply) {
  var out = {};
  var vi = callM(reply, 'getVideoInfo', []);
  var list = callM(vi, 'getStreamListList', []);
  out.videoQuality = jint(callM(vi, 'getQuality', []));
  out.streamCount = jint(callM(list, 'size', []));
  out.streams = [];
  for (var i = 0; i < out.streamCount; i++) {
    var st = callM(list, 'get', [boxInt(i)]);
    var s = { hasDashVideo: jbool(callM(st, 'hasDashVideo', [])) };
    var info = callM(st, 'getStreamInfo', []);
    s.needVip = jbool(callM(info, 'getNeedVip', []));
    s.vipFree = jbool(callM(info, 'getVipFree', []));
    s.quality = jint(callM(info, 'getQuality', []));
    out.streams.push(s);
  }
  try { out.hasAb = jbool(callM(reply, 'hasAb', [])); } catch (e) { out.hasAb = 'unavailable'; }
  return out;
}
function testOldReply() {
  var out = { ok: false, cases: {}, errors: [] };
  try {
    var pos = buildOldReply({needVip:true, vipFree:false, quality:80, dash:true});
    out.cases.positiveBefore = oldState(pos);
    out.cases.positiveChanges = jint(moduleStatic('mutateOldReply', [pos]));
    out.cases.positiveAfter = oldState(pos);
    var negVip = buildOldReply({needVip:false, vipFree:false, quality:80, dash:true});
    out.cases.needVipFalseChanges = jint(moduleStatic('mutateOldReply', [negVip]));
    out.cases.needVipFalseAfter = oldState(negVip);
    var negDash = buildOldReply({needVip:true, vipFree:false, quality:80, dash:false});
    out.cases.nonDashChanges = jint(moduleStatic('mutateOldReply', [negDash]));
    // verify untouched non-DASH stream flags through direct getters
    out.cases.nonDashAfter = oldState(negDash);
    out.cases.nonDashNeedVipAfter = out.cases.nonDashAfter.streams[0].needVip;
    out.cases.nonDashVipFreeAfter = out.cases.nonDashAfter.streams[0].vipFree;
    out.ok = out.cases.positiveBefore.streams[0].needVip === true &&
      (out.cases.positiveChanges & 2) === 2 &&
      out.cases.positiveAfter.streams[0].needVip === false && out.cases.positiveAfter.streams[0].vipFree === true &&
      out.cases.positiveAfter.streams[0].quality === 80 && out.cases.positiveAfter.videoQuality === 80 &&
      out.cases.needVipFalseChanges === 1 && out.cases.needVipFalseAfter.streams[0].needVip === false && out.cases.needVipFalseAfter.streams[0].vipFree === false &&
      out.cases.nonDashChanges === 1 && out.cases.nonDashNeedVipAfter === true && out.cases.nonDashVipFreeAfter === false;
  } catch (e) { out.errors.push(errText(e)); }
  return out;
}

rpc.exports = {
  ping: function () { return 'lsp-module-selftest-v1'; },
  flags: function () { var r; Java.performNow(function () { try { moduleClass = loadModuleClass(); r = activeFlags(); } catch (e) { r = { error: errText(e) }; } }); return r; },
  run: function () {
    var result = { timestamp: new Date().toISOString(), flags: null, gate: null, network: null, request: null, reply: null, oldReply: null };
    Java.performNow(function () {
      try { initBoxes(); moduleClass = loadModuleClass(); } catch (e) { result.fatal = errText(e); return; }
      result.flags = activeFlags();
      result.gate = testGate();
      result.network = testNetwork();
      result.request = testRequest();
      result.reply = testReply();
      result.oldReply = testOldReply();
      result.flagsAfter = activeFlags();
      result.gate.ok = result.gate.ok === true && result.flags.gateTotal.ok && result.flags.gateTotal.value > 0 && result.flags.gateActualTrue.ok && result.flags.gateActualTrue.value > 0;
    });
    return result;
  }
};
