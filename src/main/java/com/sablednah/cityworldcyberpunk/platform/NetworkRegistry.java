package com.sablednah.cityworldcyberpunk.platform;

import java.util.function.Predicate;
import java.util.function.Supplier;

import net.minecraft.resources.ResourceLocation;

/** Where a mod's channel is made. */
public final class NetworkRegistry {

    private NetworkRegistry() {
    }

    /** (Forge compares the version on both ends. On Fabric a game is only sent the messages it says it knows.) */
    public static SimpleChannel newSimpleChannel(ResourceLocation name, Supplier<String> version, Predicate<String> client,
            Predicate<String> server) {
        return new SimpleChannel(name);
    }
}
