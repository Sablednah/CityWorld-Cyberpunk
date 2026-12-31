package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.server.MinecraftServer;

/** A server's tick. */
public final class ServerTickEvent {

    private ServerTickEvent() {
    }

    /** ...at its end. */
    public record Post(MinecraftServer server) {

        public MinecraftServer getServer() {
            return server;
        }
    }
}
