package com.sablednah.cityworldcyberpunk.platform;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;

/** The step at which one registry's entries are made and put to the game: posted once a registry, {@link #all}. */
public record RegisterEvent(ResourceKey<? extends Registry<?>> registry) {

    /**
     * Every registry, in an order in which nothing is asked for before it is there (NeoForge's): what an item carries
     * first, then the game's own order, which has fluids before blocks, those before entity types, and those before items.
     */
    public static void all(IEventBus bus) {
        List<ResourceKey<? extends Registry<?>>> order = new ArrayList<>();
        order.add(Registries.DATA_COMPONENT_TYPE);
        order.add(NeoForgeRegistries.Keys.FLUID_TYPES);
        order.add(NeoForgeRegistries.Keys.ENTITY_DATA_SERIALIZERS);
        for (Registry<?> registry : BuiltInRegistries.REGISTRY)
            if (!order.contains(registry.key()))
                order.add(registry.key());
        order.forEach(key -> bus.post(new RegisterEvent(key)));
    }
}
