package com.sablednah.cityworldcyberpunk.platform;

import org.jetbrains.annotations.Nullable;

import net.minecraft.server.MinecraftServer;

/** The server that runs in this game now (the entry point says when one starts and when it has gone). */
public final class ServerLifecycleHooks {

    private static volatile @Nullable MinecraftServer current;

    private ServerLifecycleHooks() {
    }

    public static void running(@Nullable MinecraftServer server) {
        current = server;
    }

    public static @Nullable MinecraftServer getCurrentServer() {
        return current;
    }
}
