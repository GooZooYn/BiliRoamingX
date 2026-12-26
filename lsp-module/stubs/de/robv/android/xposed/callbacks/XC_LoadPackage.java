package de.robv.android.xposed.callbacks;

public abstract class XC_LoadPackage extends XCallback {

    public static class LoadPackageParam extends XCallback.Param {
        public ClassLoader classLoader;
        public boolean isFirstApplication;
        public String packageName;
        public String processName;
    }

    public XC_LoadPackage() {
    }

    public XC_LoadPackage(int priority) {
        super(priority);
    }
}
