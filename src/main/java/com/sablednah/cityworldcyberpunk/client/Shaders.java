package com.sablednah.cityworldcyberpunk.client;

import java.lang.reflect.Method;

/**
 * Whether a shader pack is drawing the world (Iris, or Oculus on Forge), asked by reflection so the mod needs
 * neither. With one in use the pack draws every entity again from the sun or moon for its shadows, through the same
 * renderers, so anything a renderer notes down to draw later must not be noted then (HoverCarRenderer's glass came
 * out as a second windscreen hanging in the air, turned to the sun).
 */
public final class Shaders {
    private static Object api;
    private static Method inUse;
    private static boolean looked;

    private Shaders() {
    }

    /** A shader pack is in use: draw now, and let the pack order what is see-through. */
    public static boolean active() {
        if (!looked) {
            looked = true;
            try {
                Class<?> c = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
                api = c.getMethod("getInstance").invoke(null);
                inUse = c.getMethod("isShaderPackInUse");
            } catch (Throwable e) {
                api = null; // no Iris or Oculus
            }
        }
        if (api == null)
            return false;
        try {
            return (Boolean) inUse.invoke(api);
        } catch (Throwable e) {
            return false;
        }
    }
}
