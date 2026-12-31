package com.sablednah.cityworldcyberpunk.platform;

import java.nio.file.Path;

import net.fabricmc.loader.api.FabricLoader;

/** The game's own folders. */
public enum FMLPaths {
    CONFIGDIR;

    public Path get() {
        return FabricLoader.getInstance().getConfigDir();
    }
}
