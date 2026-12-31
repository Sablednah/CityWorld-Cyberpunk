package com.sablednah.cityworldcyberpunk.platform;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Supplier;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;

/**
 * A list of what the mod puts in one registry, made and registered when that registry's turn comes ({@link RegisterEvent}).
 * Forge's; what the mod calls is compat/DeferredRegister, which has one of these inside.
 */
public final class DeferredRegister<T> {

    private final ResourceKey<? extends Registry<T>> registry;
    private final String namespace;
    private final Map<RegistryObject<? extends T>, Supplier<? extends T>> entries = new LinkedHashMap<>();

    private DeferredRegister(ResourceKey<? extends Registry<T>> registry, String namespace) {
        this.registry = registry;
        this.namespace = namespace;
    }

    public static <T> DeferredRegister<T> create(ResourceKey<? extends Registry<T>> registry, String namespace) {
        return new DeferredRegister<>(registry, namespace);
    }

    public <I extends T> RegistryObject<I> register(String name, Supplier<? extends I> make) {
        RegistryObject<I> object = new RegistryObject<>(new ResourceLocation(namespace, name));
        entries.put(object, make);
        return object;
    }

    public void register(IEventBus bus) {
        bus.addListener(EventPriority.NORMAL, false, RegisterEvent.class, event -> {
            if (event.registry().equals(registry))
                entries.forEach(this::make);
        });
    }

    @SuppressWarnings("unchecked")
    private <I extends T> void make(RegistryObject<I> object, Supplier<? extends T> make) {
        I made = (I) make.get();
        if (made instanceof BlockItem blockItem)
            blockItem.registerBlocks(Item.BY_BLOCK, blockItem); // (as the game does for its own)
        // (a kind of thing the game has no registry for is made and kept: ForgeRegistries)
        Registry<T> into = (Registry<T>) BuiltInRegistries.REGISTRY.get(registry.location());
        if (into != null)
            Registry.register(into, object.getId(), made);
        object.set(made);
    }
}
