package com.sablednah.cityworldcyberpunk.platform.client;

import com.sablednah.cityworldcyberpunk.platform.NetworkEvent;
import com.sablednah.cityworldcyberpunk.platform.SimpleChannel;

import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;

/** The client's end of the mod's channel. */
public final class ClientChannel {

    private ClientChannel() {
    }

    /** Hears every message a client is sent, and does with it what was said where it was registered, on the client's own thread. */
    public static void listen() {
        SimpleChannel.TO_CLIENT.values().forEach(ClientChannel::listen);
    }

    private static <T> void listen(SimpleChannel.Message<T> kind) {
        ClientPlayNetworking.registerGlobalReceiver(kind.id(), (client, connection, from, answer) -> {
            T message = kind.read().apply(from);
            client.execute(() -> kind.handler().accept(message, () -> new NetworkEvent.Context(null)));
        });
    }

    public static void send(ResourceLocation id, FriendlyByteBuf message) {
        ClientPlayNetworking.send(id, message);
    }
}
