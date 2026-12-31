package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;

/** Sends the mod's messages to players. */
public final class PacketDistributor {

    private PacketDistributor() {
    }

    public static void sendToPlayer(ServerPlayer player, CustomPacketPayload message) {
        // (a player whose game has not got the mod is not sent what it could not read)
        if (ServerPlayNetworking.canSend(player, message.type()))
            ServerPlayNetworking.send(player, message);
    }

    /** (Asked by a client's screen only: what sends it is a class of the client's.) */
    public static void sendToServer(CustomPacketPayload message) {
        com.sablednah.cityworldcyberpunk.platform.client.ClientPacketDistributor.sendToServer(message);
    }
}
