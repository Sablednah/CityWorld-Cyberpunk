package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.loader.api.FabricLoader;

/** Which mods are installed. */
public final class ModList {

    private static final ModList INSTALLED = new ModList();

    private ModList() {
    }

    public static ModList get() {
        return INSTALLED;
    }

    public boolean isLoaded(String mod) {
        return FabricLoader.getInstance().isModLoaded(mod);
    }
}
