package com.sablednah.cityworldcyberpunk.platform;

import java.util.HashMap;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Function;
import java.util.function.Supplier;

import com.sablednah.cityworldcyberpunk.platform.client.ClientChannel;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

/** The mod's messages: each has a name of its own on Fabric, the channel's with the message's number after it. */
public final class SimpleChannel {

    /** One kind of message: how it is written and read, and what is done with it by whoever it comes to. */
    public record Message<T>(ResourceLocation id, NetworkDirection direction, BiConsumer<T, FriendlyByteBuf> write,
            Function<FriendlyByteBuf, T> read, BiConsumer<T, Supplier<NetworkEvent.Context>> handler) {
    }

    /** Those a client is sent (platform/client/ClientChannel hears them). */
    public static final Map<ResourceLocation, Message<?>> TO_CLIENT = new HashMap<>();

    private final ResourceLocation name;
    private final Map<Class<?>, Message<?>> messages = new HashMap<>();

    SimpleChannel(ResourceLocation name) {
        this.name = name;
    }

    public <T> Builder<T> messageBuilder(Class<T> type, int number, NetworkDirection direction) {
        return new Builder<>(type, number, direction);
    }

    @SuppressWarnings("unchecked")
    private <T> Message<T> of(T message) {
        return (Message<T>) messages.get(message.getClass());
    }

    private static <T> FriendlyByteBuf written(Message<T> kind, T message) {
        FriendlyByteBuf to = PacketByteBufs.create();
        kind.write().accept(message, to);
        return to;
    }

    public <T> void send(PacketDistributor.Target target, T message) {
        Message<T> kind = of(message);
        ServerPlayer player = target.player().get();
        // (a player whose game has not got the mod is not sent what it could not read)
        if (ServerPlayNetworking.canSend(player, kind.id()))
            ServerPlayNetworking.send(player, kind.id(), written(kind, message));
    }

    /** (Asked by a client's screen only: what sends it is a class of the client's.) */
    public <T> void sendToServer(T message) {
        Message<T> kind = of(message);
        ClientChannel.send(kind.id(), written(kind, message));
    }

    public final class Builder<T> {

        private final Class<T> type;
        private final int number;
        private final NetworkDirection direction;
        private BiConsumer<T, FriendlyByteBuf> write;
        private Function<FriendlyByteBuf, T> read;
        private BiConsumer<T, Supplier<NetworkEvent.Context>> handler;

        private Builder(Class<T> type, int number, NetworkDirection direction) {
            this.type = type;
            this.number = number;
            this.direction = direction;
        }

        public Builder<T> encoder(BiConsumer<T, FriendlyByteBuf> write) {
            this.write = write;
            return this;
        }

        public Builder<T> decoder(Function<FriendlyByteBuf, T> read) {
            this.read = read;
            return this;
        }

        /** The handler runs on the game's own thread. */
        public Builder<T> consumerMainThread(BiConsumer<T, Supplier<NetworkEvent.Context>> handler) {
            this.handler = handler;
            return this;
        }

        public void add() {
            Message<T> kind = new Message<>(name.withSuffix("/" + number), direction, write, read, handler);
            messages.put(type, kind);
            if (direction == NetworkDirection.PLAY_TO_CLIENT)
                TO_CLIENT.put(kind.id(), kind);
            else
                ServerPlayNetworking.registerGlobalReceiver(kind.id(), (server, player, connection, from, answer) -> {
                    T message = kind.read().apply(from);
                    server.execute(() -> kind.handler().accept(message, () -> new NetworkEvent.Context(player)));
                });
        }
    }
}
