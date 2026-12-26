'use strict';
const bridgeModule = require('../../../chat/member-demo-vip/frida/agent/node_modules/frida-java-bridge');
globalThis.Java = bridgeModule.default || bridgeModule;
function callM(obj,name,args){ args=args||[]; var ms=obj.getClass().getMethods(); for(var i=0;i<ms.length;i++){ var m=ms[i]; if(String(m.getName())===name && m.getParameterCount()===args.length){ return m.invoke(obj,args); } } throw new Error("no reflected method "+name+"/"+args.length+" on "+obj.getClass().getName()); }
function jb(v){ return String(v)==="true"; }
function fieldBool(obj,name){ var c=obj.getClass(); while(c){ try{ var f=c.getDeclaredField(name); f.setAccessible(true); return String(f.getBoolean(obj)); }catch(e){} c=c.getSuperclass(); } throw new Error("field "+name+" not found"); }
function eachJavaList(list){ var arr=[]; var it=callM(list,"iterator",[]); while(jb(callM(it,"hasNext",[]))){ arr.push(callM(it,"next",[])); } return arr; }
function snapUnite(rep){ var v=callM(rep,"getVodInfo",[]); var arr=eachJavaList(callM(v,"getStreamListList",[])); var i0=callM(arr[0],"getStreamInfo",[]), i1=callM(arr[1],"getStreamInfo",[]); return {hasQnTrialInfo:jb(callM(rep,"hasQnTrialInfo",[])), dash0_needVip:jb(callM(i0,"getNeedVip",[])), dash0_vipFree:jb(callM(i0,"getVipFree",[])), dash0_quality:Number(callM(i0,"getQuality",[])), nonDash_needVip:jb(callM(i1,"getNeedVip",[])), nonDash_vipFree:jb(callM(i1,"getVipFree",[])), streamCount:arr.length}; }
function ename(e){ if(e===null) return "null"; try{ return String(callM(e,"name",[])); }catch(x){ return String(e); } }
function run(){
  var out={tag:"trial-integration-selftest-1",steps:[],checks:{},errors:[]};
  function check(k,cond,detail){ out.checks[k]=(cond===true); if(detail!==undefined) out.checks[k+"_detail"]=detail; }
  function step(s){ out.steps.push(s); }
  function err(where,e){ out.errors.push(where+": "+String(e)); }
  Java.performNow(function(){
    var orig=null; var pref=null; var B=null;
    try{
      B=Java.use("java.lang.Boolean");
      var J=Java.use("kofua.jnjb"); var X=Java.use("kofua.xEab");
      var TQ=Java.use("kofua.TrialQuality"); step("TrialQuality class loaded from classes41.dex");
      out.loaded_class=String(TQ.class.getName());
      pref=J.VDkb.value; orig=pref.BN(); out.original_pref=String(orig); out.xEab_Xxo=String(X.Xxo()); step("pref original="+String(orig));
      function setEnabled(v){ pref.vuD(B.valueOf(v)); return String(pref.BN()); }
      // --- switch OFF semantics ---
      out.set_off_return=setEnabled(false); check("off_isEnabled_false", TQ.isEnabled()===false, String(TQ.isEnabled()));
      var VV=Java.use("com.bapis.bilibili.playershared.VideoVod"); var REQ=Java.use("com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReq");
      var SIU=Java.use("com.bapis.bilibili.playershared.StreamInfo"); var STU=Java.use("com.bapis.bilibili.playershared.Stream"); var DV=Java.use("com.bapis.bilibili.playershared.DashVideo"); var VOD=Java.use("com.bapis.bilibili.playershared.VodInfo"); var QT=Java.use("com.bapis.bilibili.playershared.QnTrialInfo"); var REP=Java.use("com.bapis.bilibili.app.playerunite.v1.PlayViewUniteReply");
      function mkReq(dl){ var vb=VV.newBuilder(); if(dl>0) vb=vb.setDownload(dl); return REQ.newBuilder().setVod(vb.build()).build(); }
      function mkUnite(){ var f=SIU.newBuilder().setNeedVip(true).setVipFree(false).setQuality(80).build(); var n=SIU.newBuilder().setNeedVip(false).setVipFree(false).setQuality(64).build(); var s0=STU.newBuilder().setDashVideo(DV.getDefaultInstance()).setStreamInfo(f).build(); var s1=STU.newBuilder().setStreamInfo(n).build(); var v=VOD.newBuilder().addStreamList(s0).addStreamList(s1).build(); var q=QT.newBuilder().setTrialAble(true).build(); return REP.newBuilder().setVodInfo(v).setQnTrialInfo(q).build(); }
      var reqOff=mkReq(0); step("reqOff built"); TQ.markNeedTrialUnite(reqOff); step("reqOff helper called"); var vodOff=callM(reqOff,"getVod",[]); check("off_req_not_flagged", fieldBool(vodOff,"isNeedTrial_")==="false", fieldBool(vodOff,"isNeedTrial_")); step("off req checked");
      var repOff=mkUnite(); step("repOff built"); out.unite_before_off=snapUnite(repOff); TQ.makeVipFreeUnite(repOff); out.unite_off=snapUnite(repOff); check("off_reply_unchanged", out.unite_off.hasQnTrialInfo===true && out.unite_off.dash0_needVip===true && out.unite_off.dash0_vipFree===false); step("off unite checked");
      // --- switch ON semantics ---
      out.set_on_return=setEnabled(true); check("on_isEnabled_true", TQ.isEnabled()===true, String(TQ.isEnabled()));
      var reqOn=mkReq(0); TQ.markNeedTrialUnite(reqOn); var vodOn=callM(reqOn,"getVod",[]); check("on_req_download0_flagged", fieldBool(vodOn,"isNeedTrial_")==="true", fieldBool(vodOn,"isNeedTrial_")); step("on req download0 checked");
      try{ var reqDl=mkReq(1); TQ.markNeedTrialUnite(reqDl); var vodDl=callM(reqDl,"getVod",[]); check("on_req_download1_not_flagged", fieldBool(vodDl,"isNeedTrial_")==="false", fieldBool(vodDl,"isNeedTrial_")); }catch(e){ err("req download1",e); } step("on req download1 checked");
      var repOn=mkUnite(); out.unite_before_on=snapUnite(repOn); TQ.makeVipFreeUnite(repOn); out.unite_on=snapUnite(repOn);
      check("on_reply_trialInfo_cleared", out.unite_on.hasQnTrialInfo===false, out.unite_on.hasQnTrialInfo);
      check("on_reply_dash_needVip_false", out.unite_on.dash0_needVip===false, out.unite_on.dash0_needVip);
      check("on_reply_dash_vipFree_true", out.unite_on.dash0_vipFree===true, out.unite_on.dash0_vipFree);
      check("on_reply_quality_preserved", out.unite_on.dash0_quality===80, out.unite_on.dash0_quality);
      check("on_reply_nonDash_untouched", out.unite_on.nonDash_needVip===false && out.unite_on.nonDash_vipFree===false, out.unite_on.nonDash_vipFree); step("on unite checked");
      try{ var bytes=callM(repOn,"toByteArray",[]); out.unite_on_serialized_bytes=(bytes && bytes.length!==undefined)?bytes.length:typeof bytes; step("unite toByteArray called"); }catch(e){ (out.warnings=out.warnings||[]).push("unite toByteArray: "+String(e)); }
      // --- legacy playurl.v1 UGC response ---
      try{ var OLD_SI=Java.use("com.bapis.bilibili.app.playurl.v1.StreamInfo"); var OLD_ST=Java.use("com.bapis.bilibili.app.playurl.v1.Stream"); var OLD_DV=Java.use("com.bapis.bilibili.app.playurl.v1.DashVideo"); var OLD_VI=Java.use("com.bapis.bilibili.app.playurl.v1.VideoInfo"); var OLD_REP=Java.use("com.bapis.bilibili.app.playurl.v1.PlayViewReply");
        function mkOld(){ var si=OLD_SI.newBuilder().setNeedVip(true).setVipFree(false).setQuality(64).build(); var st=OLD_ST.newBuilder().setDashVideo(OLD_DV.getDefaultInstance()).setStreamInfo(si).build(); var vi=OLD_VI.newBuilder().addStreamList(st).build(); return OLD_REP.newBuilder().setVideoInfo(vi).build(); }
        function snapOld(rep){ var arr=eachJavaList(callM(callM(rep,"getVideoInfo",[]),"getStreamListList",[])); var si=callM(arr[0],"getStreamInfo",[]); return {needVip:jb(callM(si,"getNeedVip",[])), vipFree:jb(callM(si,"getVipFree",[])), quality:Number(callM(si,"getQuality",[]))}; }
        setEnabled(false); var oldOff=mkOld(); TQ.makeVipFreeOld(oldOff); out.old_off=snapOld(oldOff); check("off_old_unchanged", out.old_off.needVip===true && out.old_off.vipFree===false);
        setEnabled(true); var oldOn=mkOld(); out.old_before_on=snapOld(oldOn); TQ.makeVipFreeOld(oldOn); out.old_on=snapOld(oldOn); check("on_old_needVip_false", out.old_on.needVip===false, out.old_on.needVip); check("on_old_vipFree_true", out.old_on.vipFree===true, out.old_on.vipFree); step("old playurl checked");
      }catch(e){ err("old path",e); }
      // --- network header mutation ---
      try{ var NET=Java.use("com.bapis.bilibili.metadata.network.Network"); var NT=Java.use("com.bapis.bilibili.metadata.network.NetworkType");
        var nt=NET.$new(); var before=ename(callM(nt,"getType",[])); TQ.forceWifiIfTrial(nt); var afterOn=ename(callM(nt,"getType",[])); var nt2=NET.$new(); setEnabled(false); TQ.forceWifiIfTrial(nt2); var afterOff=ename(callM(nt2,"getType",[])); out.network={before:before,after_on:afterOn,after_off:afterOff}; check("on_network_type_WIFI", afterOn==="WIFI", afterOn); check("off_network_unchanged", afterOff===before, afterOff); step("network header helper checked");
      }catch(e){ err("network helper",e); }
      // --- gateoff preserved + restore pref ---
      setEnabled(true); try{ check("gateoff_pref_true_readback", String(pref.BN())==="true", String(pref.BN())); }catch(e){err("gateoff readback",e);}
      pref.vuD(orig); out.restored_pref=String(pref.BN()); check("restored_original_pref", out.restored_pref===String(orig), out.restored_pref); step("restored original pref");
    }catch(e){ out.errors.push("outer: "+String(e)+" | "+String(e.stack)); try{ if(pref!==null && orig!==null && B!==null) pref.vuD(orig); }catch(x){} }
  });
  out.ok=out.errors.length===0 && Object.keys(out.checks).filter(function(k){return k.indexOf("_detail")<0;}).every(function(k){return out.checks[k]===true;});
  return out;
}
rpc.exports={run:run,ping:function(){return "trial-integration-selftest-1";}};