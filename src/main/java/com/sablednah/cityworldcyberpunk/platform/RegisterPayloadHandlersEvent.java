package com.sablednah.cityworldcyberpunk.platform;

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

    public static final class Registrar {

        private Registrar() {
        }

        /** (The client's half says what it does with it: platform/client/RegisterClientPayloadHandlersEvent.) */
        public <T extends CustomPacketPayload> void playToClient(CustomPacketPayload.Type<T> type,
                StreamCodec<? super RegistryFriendlyByteBuf, T> codec) {
            PayloadTypeRegistry.clientboundPlay().register(type, codec);
        }

        /** The handler runs on the server's own thread. */
        public <T extends CustomPacketPayload> void playToServer(CustomPacketPayload.Type<T> type,
                StreamCodec<? super RegistryFriendlyByteBuf, T> codec, BiConsumer<T, IPayloadContext> handler) {
            PayloadTypeRegistry.serverboundPlay().register(type, codec);
            ServerPlayNetworking.registerGlobalReceiver(type, (message, context) -> handler.accept(message, context::player));
        }
    }
}
