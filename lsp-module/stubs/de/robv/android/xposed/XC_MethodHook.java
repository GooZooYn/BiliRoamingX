package de.robv.android.xposed;

import de.robv.android.xposed.callbacks.IXUnhook;
import de.robv.android.xposed.callbacks.XCallback;

import java.lang.reflect.Executable;
import java.lang.reflect.Member;

public abstract class XC_MethodHook extends XCallback {

    public static class MethodHookParam<T extends Executable> extends XCallback.Param {
        public Object[] args;
        public Member method;
        public Object thisObject;
        public Object result;
        public Throwable throwable;
        public boolean returnEarly;

        public Object getResult() {
            return this.result;
        }

        public Object getResultOrThrowable() throws Throwable {
            return this.result;
        }

        public Throwable getThrowable() {
            return this.throwable;
        }

        public boolean hasThrowable() {
            return this.throwable != null;
        }

        public void setResult(Object result) {
            this.result = result;
            this.throwable = null;
            this.returnEarly = true;
        }

        public void setThrowable(Throwable throwable) {
            this.throwable = throwable;
            this.result = null;
            this.returnEarly = true;
        }
    }

    public class Unhook implements IXUnhook<XC_MethodHook> {
        @Override
        public XC_MethodHook getCallback() {
            return XC_MethodHook.this;
        }

        @Override
        public void unhook() {
        }
    }

    public XC_MethodHook() {
    }

    public XC_MethodHook(int priority) {
        super(priority);
    }

    public void beforeHookedMethod(MethodHookParam<?> param) {
    }

    public void afterHookedMethod(MethodHookParam<?> param) {
    }

    public void callBeforeHookedMethod(MethodHookParam<?> param) {
        beforeHookedMethod(param);
    }

    public void callAfterHookedMethod(MethodHookParam<?> param) {
        afterHookedMethod(param);
    }
}
