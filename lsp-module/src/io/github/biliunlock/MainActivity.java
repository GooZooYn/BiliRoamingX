package io.github.biliunlock;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.text.TextUtils;
import android.view.Gravity;
import android.widget.ScrollView;
import android.widget.TextView;

/** Minimal standalone information screen. It never loads Xposed classes in the module app process. */
public final class MainActivity extends Activity {
    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        int pad = Math.round(22 * getResources().getDisplayMetrics().density);
        ScrollView scroll = new ScrollView(this);
        TextView view = new TextView(this);
        view.setPadding(pad, pad, pad, pad);
        view.setTextSize(16f);
        view.setTextColor(Color.rgb(32, 36, 42));
        view.setLineSpacing(4f, 1.12f);
        view.setText(toText());
        scroll.addView(view);
        setContentView(scroll);
        setTitle(getString(R.string.app_name));
    }

    private CharSequence toText() {
        String text = "漫游X本地解锁\n\n"
                + "这是一个独立的 LSPosed / Xposed 模块，不包含、也不修改 B 站 APK。\n\n"
                + "使用步骤\n"
                + "1. 安装未被二次打包的原始 BiliRoamingX 1.28.7（B站 9.22.0）APK，先确认它能正常启动。\n"
                + "2. 在 LSPosed 管理器中启用「漫游X本地解锁」，作用域只勾选“哔哩哔哩”。\n"
                + "3. 强行停止 B 站后重新打开。模块随作用域启用而生效，取消作用域即关闭。\n\n"
                + "启用后的功能\n"
                + "• 去除 BiliRoamingX 设置读取层的本地使用资格限制（仍保留父开关语义）。\n"
                + "• 无限试用会员画质：对非下载的 Unite 请求写入 isNeedTrial；清除响应中的 QnTrialInfo；仅把受限的 DASH 流改为 needVip=false、vipFree=true，质量等级字段保持不变；旧 playurl 响应同样处理；同时把播放请求的网络元数据标记为 WIFI。\n\n"
                + "兼容范围\n"
                + "Bilibili 9.22.0（versionCode 9220300）与 BiliRoamingX 1.28.7 闭源原包。其他版本类名可能变化，模块会安全退出。\n\n"
                + "边界\n"
                + "模块只改变本地客户端语义，不保证服务端一定下发试用流或高画质；实际效果仍取决于官方接口与账号状态。";
        return text;
    }
}
