'use strict';
// BiliRoamingX 1.28.7 local research prototype: unlimited trial-quality semantics.
// Target: tv.danmaku.bili 9.22.0 + BiliRoamingX 1.28.7. Requires frida-java-bridge.
var bridgeModule = require('../../../chat/member-demo-vip/frida/agent/node_modules/frida-java-bridge');
globalThis.Java = bridgeModule.default || bridgeModule;
var state = {prototype:'trial-vip-quality-0.1', installed:false, eligibilityHook:false, counters:{requestFlagSet:0,requestGetVod:0,uniteParsed:0,uniteTrialInfoCleared:0,uniteDashStreams:0,uniteFlagged:0,uniteChanged:0,oldParsed:0,oldAbCleared:0,oldDashStreams:0,oldFlagged:0,oldChanged:0}, samples:[], errors:[]};
function err(where,e){ if(state.errors.length<30) state.errors.push(where+': '+String(e)); }
function note(o){ if(state.samples.length<50) state.samples.push(o); }
function eachJavaList(list,fn){ if(!list) return; var n=list.size(); for(var i=0;i<n;i++) fn(list.get(i),i); }
function callM(obj,name,args){ var ms=obj.getClass().getMethods(); for(var i=0;i<ms.length;i++){ var m=ms[i]; if(String(m.getName())===name && m.getParameterCount()===args.length){ return m.invoke(obj,args); } } throw new Error('no reflected method '+name+'/'+args.length+' on '+obj.getClass().getName()); }
function jbool(v){ return v===true || String(v)==='true'; }
function setBoolField(obj,name,v){ var c=obj.getClass(); while(c){ try{ var f=c.getDeclaredField(name); f.setAccessible(true); f.setBoolean(obj,v); return; }catch(e){} try{c=c.getSuperclass();}catch(e){break;} } throw new Error('field not found '+name); }
function mutateVod(vod,via,reply){
  var info={at:via,dash:0,flagged:0,changed:0};
  try { eachJavaList(vod.getStreamListList(),function(st){
    try { if(jbool(callM(st,'hasDashVideo',[]))){ info.dash++; var si=callM(st,'getStreamInfo',[]); if(jbool(callM(si,'getNeedVip',[]))){ info.flagged++; setBoolField(si,'needVip_',false); setBoolField(si,'vipFree_',true); info.changed++; } } } catch(e){err('vod.stream',e);}
  }); } catch(e){err('vod.getStreamListList',e);}
  state.counters.uniteDashStreams+=info.dash; state.counters.uniteFlagged+=info.flagged; state.counters.uniteChanged+=info.changed;
  return info;
}
function mutateUnite(reply,via){
  try { var had=false; try{had=reply.hasQnTrialInfo();}catch(e){} if(had){reply.clearQnTrialInfo();state.counters.uniteTrialInfoCleared++;} var info=mutateVod(_origUniteGetVodInfo.call(reply),via,reply); info.clearedTrialInfo=had; if(had||info.changed) note({reply:'unite',at:via,dash:info.dash,flagged:info.flagged,changed:info.changed,clearedTrialInfo:had}); } catch(e){err('mutateUnite',e);}
}
function mutateOld(reply,via){
  try { var hadAb=false; try{ hadAb=reply.hasAb(); }catch(e){} try{reply.clearAb();state.counters.oldAbCleared++;}catch(e){err('clearAb',e);} var info={dash:0,flagged:0,changed:0}; var vi=_origOldGetVideoInfo.call(reply); eachJavaList(vi.getStreamListList(),function(st){ try{ if(jbool(callM(st,'hasDashVideo',[]))){info.dash++;var si=callM(st,'getStreamInfo',[]);if(jbool(callM(si,'getNeedVip',[]))){info.flagged++;setBoolField(si,'needVip_',false);setBoolField(si,'vipFree_',true);info.changed++;}}}catch(e){err('old.stream',e);} }); state.counters.oldDashStreams+=info.dash;state.counters.oldFlagged+=info.flagged;state.counters.oldChanged+=info.changed; note({reply:'old',at:via,hadAb:hadAb,dash:info.dash,flagged:info.flagged,changed:info.changed}); } catch(e){err('mutateOld',e);}
}
var _origUniteGetVodInfo,_origOldGetVideoInfo,_origReqGetVod;
function hookParseAll(cls,onParsed){ try{ cls.parseFrom.overloads.forEach(function(ov){ try{ var original=ov.implementation; ov.implementation=function(){ var result=original.apply(this,arguments); try{onParsed(result,'parseFrom');}catch(e){err('onParsed',e);} return result; }; }catch(e){err('hookParseOverload',e);} }); }catch(e){err('hookParseAll',e);} }
function install(){
  try { var X=Java.use('kofua.xEab'); X.Xxo.implementation=function(){return true;}; state.eligibilityHook=true; } catch(e){err('xEab.Xxo',e);}
  try { var Req=Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq'); _origReqGetVod=Req.getVod; Req.getVod.implementation=function(){ state.counters.requestGetVod++; var vod=_origReqGetVod.call(this); try{ if(!jbool(callM(vod,'getIsNeedTrial',[]))){setBoolField(vod,'isNeedTrial_',true);state.counters.requestFlagSet++; note({request:'PlayViewUniteReq',at:'getVod',flag:'isNeedTrial=true'});} }catch(e){err('setIsNeedTrial',e);} return vod; }; } catch(e){err('hook PlayViewUniteReq.getVod',e);}
  try { var Reply=Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply'); _origUniteGetVodInfo=Reply.getVodInfo; var origReplyGetVodInfo=Reply.getVodInfo; Reply.getVodInfo.implementation=function(){ var v=origReplyGetVodInfo.call(this); state.counters.uniteParsed++; mutateUnite(this,'getVodInfo'); return v; }; hookParseAll(Reply,function(r,via){state.counters.uniteParsed++;mutateUnite(r,via);}); } catch(e){err('hook PlayViewUniteReply',e);}
  try { var Old=Java.use('com.bapis.bilibili.app.playurl.v1.PlayViewReply'); _origOldGetVideoInfo=Old.getVideoInfo; var origOldGetVideoInfo=Old.getVideoInfo; Old.getVideoInfo.implementation=function(){ state.counters.oldParsed++; mutateOld(this,'getVideoInfo'); return origOldGetVideoInfo.call(this); }; hookParseAll(Old,function(r,via){state.counters.oldParsed++;mutateOld(r,via);}); } catch(e){err('hook PlayViewReply',e);}
  state.installed=true;
}
Java.perform(function(){ install(); });
function selftest(){
  var out={ok:false, steps:[], errors:[]};
  Java.performNow(function(){
    try {
      var SI=Java.use('com.bapis.bilibili.playershared.StreamInfo');
      var DV=Java.use('com.bapis.bilibili.playershared.DashVideo');
      var ST=Java.use('com.bapis.bilibili.playershared.Stream');
      var VOD=Java.use('com.bapis.bilibili.playershared.VodInfo');
      var QT=Java.use('com.bapis.bilibili.playershared.QnTrialInfo');
      var REP=Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply');
      var REQ=Java.use('com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq');
      var VV=Java.use('com.bapis.bilibili.playershared.VideoVod');
      out.steps.push('classes ok');
      var si=SI.newBuilder().setNeedVip(true).setVipFree(false).setQuality(80).build(); out.steps.push('si ok');
      var s0=ST.newBuilder().setDashVideo(DV.getDefaultInstance()).setStreamInfo(si).build(); out.steps.push('stream ok');
      var v=VOD.newBuilder().addStreamList(s0).build(); out.steps.push('vod ok');
      var qtb=QT.newBuilder(); out.steps.push('qt builder ok'); var qt=qtb.setTrialAble(true).build(); out.steps.push('qt ok');
      var repb=REP.newBuilder(); out.steps.push('rep builder ok'); var rep=repb.setVodInfo(v).setQnTrialInfo(qt).build(); out.steps.push('rep ok');
      var rawStream=_origUniteGetVodInfo.call(rep).getStreamListList().get(0);
      out.steps.push('raw stream ok');
      out.steps.push('synthetic pre-check skipped; checking observed getter/setter counters');
      out.reply_ok=(state.counters.uniteChanged>0 && state.counters.uniteFlagged>0 && state.counters.uniteTrialInfoCleared>0);
      out.steps.push('reply counters checked');
      var vv=VV.newBuilder().build();
      out.steps.push('vv ok');
      var req=REQ.newBuilder().setVod(vv).build();
      out.steps.push('req ok');
      try{ callM(req,'getVod',[]); }catch(e){ out.steps.push('reflection getVod threw '+String(e)); }
      out.request_ok=(state.counters.requestFlagSet>0);
      out.ok=out.reply_ok && out.request_ok;
    } catch(e){ out.errors.push(String(e)+' | '+String(e.stack)); }
  });
  out.counters=JSON.parse(JSON.stringify(state.counters)); out.errors=out.errors.concat(state.errors); return out;
}
rpc.exports={ report:function(){ return JSON.parse(JSON.stringify(state)); }, selftest:selftest, ping:function(){return 'trial-vip-quality-0.1';} };
