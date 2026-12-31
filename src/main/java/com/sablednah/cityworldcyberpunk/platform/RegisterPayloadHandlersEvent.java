package com.sablednah.cityworldcyberpunk.platform;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BiConsumer;

import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** The step at which the mod's messages are made known, and what the server does with those it is sent. */
public final class RegisterPayloadHandlersEvent {

    /** (NeoForge compares this version on both ends. On Fabric a game is only sent the messages it says it knows.) */
    public Registrar registrar(String version) {
        return new Registrar();
    }

    /** A message a client is sent, and what it does with it. */
    public record ToClient<T extends CustomPacketPayload>(CustomPacketPayload.Type<T> type, BiConsumer<T, IPayloadContext> handler) {
    }

    public static final List<ToClient<?>> TO_CLIENT = new ArrayList<>();

    public static final class Registrar {

        private Registrar() {
        }

        /** (What a client does with it is kept for the client's half: platform/client/RegisterClientPayloadHandlersEvent.) */
        public <T extends CustomPacketPayload> void playToClient(CustomPacketPayload.Type<T> type,
                StreamCodec<? super RegistryFriendlyByteBuf, T> codec, BiConsumer<T, IPayloadContext> handler) {
            PayloadTypeRegistry.playS2C().register(type, codec);
            TO_CLIENT.add(new ToClient<>(type, handler));
        }

        /** The handler runs on the server's own thread. */
        public <T extends CustomPacketPayload> void playToServer(CustomPacketPayload.Type<T> type,
                StreamCodec<? super RegistryFriendlyByteBuf, T> codec, BiConsumer<T, IPayloadContext> handler) {
            PayloadTypeRegistry.playC2S().register(type, codec);
            ServerPlayNetworking.registerGlobalReceiver(type, (message, context) -> handler.accept(message, context::player));
        }
    }
}
