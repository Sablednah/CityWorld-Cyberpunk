package com.sablednah.cityworldcyberpunk.platform;

import org.jetbrains.annotations.Nullable;

import net.minecraft.server.level.ServerPlayer;

/** That a message has come. */
public final class NetworkEvent {

    private NetworkEvent() {
    }

    /** Who sent it: a player, or nobody (it is a client's, from its server). */
    public record Context(@Nullable ServerPlayer sender) {

        public @Nullable ServerPlayer getSender() {
            return sender;
        }
    }
}
