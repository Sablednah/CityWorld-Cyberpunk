package com.sablednah.cityworldcyberpunk.client;

import net.minecraft.resources.ResourceLocation;

/**
 * 1.20.1: no video on billboards. WATERMeDIA 3.x (which the other lines play video through) has no build for this
 * game, and this line is not built against any media mod; VideoScreens is told no media mod is installed
 * (VideoScreens.available), so this is never asked for a frame. Kept as the same seam so VideoScreens reads as it
 * does on the other lines.
 */
final class WaterMediaVideo {

    private WaterMediaVideo() {
    }

    /** What a screen draws this frame. */
    record Playing(ResourceLocation texture, int width, int height) {
    }

    static Playing playing(String address) {
        return null;
    }

    static void tick() {
    }

    static void releaseAll() {
    }
}
