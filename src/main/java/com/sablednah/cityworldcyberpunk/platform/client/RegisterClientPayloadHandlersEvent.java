package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.function.BiConsumer;

import com.sablednah.cityworldcyberpunk.platform.IPayloadContext;
import com.sablednah.cityworldcyberpunk.platform.RegisterPayloadHandlersEvent;

import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** The step at which the client says what it does with the messages it is sent. */
public final class RegisterClientPayloadHandlersEvent {

    /** What the mod said a client does with each message, said to the client's half of the network. */
    public void all() {
        RegisterPayloadHandlersEvent.TO_CLIENT.forEach(this::one);
    }

    private <T extends CustomPacketPayload> void one(RegisterPayloadHandlersEvent.ToClient<T> message) {
        register(message.type(), message.handler());
    }

    /** The handler runs on the client's own thread. */
    private <T extends CustomPacketPayload> void register(CustomPacketPayload.Type<T> type, BiConsumer<T, IPayloadContext> handler) {
        ClientPlayNetworking.registerGlobalReceiver(type, (message, context) -> handler.accept(message, context::player));
    }
}
