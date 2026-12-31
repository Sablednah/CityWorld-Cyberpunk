package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.function.BiConsumer;

import com.sablednah.cityworldcyberpunk.platform.IPayloadContext;

import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** The step at which the client says what it does with the messages it is sent. */
public final class RegisterClientPayloadHandlersEvent {

    /** The handler runs on the client's own thread. */
    public <T extends CustomPacketPayload> void register(CustomPacketPayload.Type<T> type, BiConsumer<T, IPayloadContext> handler) {
        ClientPlayNetworking.registerGlobalReceiver(type, (message, context) -> handler.accept(message, context::player));
    }
}
