package com.sablednah.cityworldcyberpunk.platform;

import java.util.function.Supplier;

import net.minecraft.server.level.ServerPlayer;

/** Who a message is sent to. */
public final class PacketDistributor {

    /** One player. */
    public static final PacketDistributor PLAYER = new PacketDistributor();

    private PacketDistributor() {
    }

    public record Target(Supplier<ServerPlayer> player) {
    }

    public Target with(Supplier<ServerPlayer> player) {
        return new Target(player);
    }
}
