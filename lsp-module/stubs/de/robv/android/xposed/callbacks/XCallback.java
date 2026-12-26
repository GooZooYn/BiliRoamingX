package de.robv.android.xposed.callbacks;

public abstract class XCallback {

    public static final int PRIORITY_DEFAULT = 50;
    public static final int PRIORITY_HIGHEST = 10000;
    public static final int PRIORITY_LOWEST = -10000;

    public final int priority;

    public XCallback() {
        this.priority = PRIORITY_DEFAULT;
    }

    public XCallback(int priority) {
        this.priority = priority;
    }

    public static void callAll(Param param) {
    }

    public void call(Param param) {
    }

    public static abstract class Param {
        public final XCallback[] callbacks;

        public Param() {
            this.callbacks = null;
        }

        public Param(XCallback[] callbacks) {
            this.callbacks = callbacks;
        }
    }
}
