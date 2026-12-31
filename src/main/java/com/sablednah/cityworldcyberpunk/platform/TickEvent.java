package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.server.MinecraftServer;

/** The game's ticks. */
public final class TickEvent {

    /** Forge tells of each tick twice, before and after; the mod waits for its end, and that is all this tells of. */
    public enum Phase {
        END
    }

    /** A server's. */
    public static final class ServerTickEvent {

        public final Phase phase = Phase.END;
        private final MinecraftServer server;

        public ServerTickEvent(MinecraftServer server) {
            this.server = server;
        }

        public MinecraftServer getServer() {
            return server;
        }
    }

    private TickEvent() {
    }
}
