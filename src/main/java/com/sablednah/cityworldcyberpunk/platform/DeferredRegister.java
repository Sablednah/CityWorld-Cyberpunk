package com.sablednah.cityworldcyberpunk.platform;

import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Function;
import java.util.function.Supplier;
import java.util.function.UnaryOperator;

import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.network.syncher.EntityDataSerializer;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;

/** A list of what the mod puts in one registry, made and registered when that registry's turn comes ({@link RegisterEvent}). */
public class DeferredRegister<T> {

    private final ResourceKey<? extends Registry<T>> registry;
    protected final String namespace;
    private final Map<DeferredHolder<T, ? extends T>, Supplier<? extends T>> entries = new LinkedHashMap<>();

    protected DeferredRegister(ResourceKey<? extends Registry<T>> registry, String namespace) {
        this.registry = registry;
        this.namespace = namespace;
    }

    public static <T> DeferredRegister<T> create(ResourceKey<? extends Registry<T>> registry, String namespace) {
        return new DeferredRegister<>(registry, namespace);
    }

    public static DataComponents createDataComponents(ResourceKey<Registry<DataComponentType<?>>> registry, String namespace) {
        return new DataComponents(registry, namespace);
    }

    protected ResourceLocation id(String name) {
        return ResourceLocation.fromNamespaceAndPath(namespace, name);
    }

    public <I extends T> DeferredHolder<T, I> register(String name, Supplier<? extends I> make) {
        return add(new DeferredHolder<>(id(name)), make);
    }

    protected <I extends T, H extends DeferredHolder<T, I>> H add(H holder, Supplier<? extends I> make) {
        entries.put(holder, make);
        return holder;
    }

    public Collection<DeferredHolder<T, ? extends T>> entries() {
        return entries.keySet();
    }

    public void register(IEventBus bus) {
        bus.addListener(RegisterEvent.class, event -> {
            if (event.registry().equals(registry))
                entries.forEach(this::make);
        });
    }

    @SuppressWarnings("unchecked")
    private <I extends T> void make(DeferredHolder<T, I> holder, Supplier<? extends T> make) {
        I made = (I) make.get();
        // (a kind of thing the game has no registry for is made and kept: NeoForgeRegistries)
        Registry<T> into = (Registry<T>) BuiltInRegistries.REGISTRY.get(registry.location());
        if (into != null)
            Registry.register(into, holder.getId(), made);
        else if (made instanceof EntityDataSerializer<?> kind)
            EntityDataSerializers.registerSerializer(kind); // (by its number on the wire: the game's own, and then as mods come)
        holder.set(made);
    }

    /** The mod's blocks (what registers one by its properties is compat/Registers' own). */
    public static class Blocks extends DeferredRegister<Block> {

        protected Blocks(String namespace) {
            super(Registries.BLOCK, namespace);
        }

        @Override
        public <B extends Block> DeferredBlock<B> register(String name, Supplier<? extends B> make) {
            return add(new DeferredBlock<>(id(name)), make);
        }
    }

    /** The mod's items. */
    public static class Items extends DeferredRegister<Item> {

        protected Items(String namespace) {
            super(Registries.ITEM, namespace);
        }

        @Override
        public <I extends Item> DeferredItem<I> register(String name, Supplier<? extends I> make) {
            return add(new DeferredItem<>(id(name)), () -> {
                I item = make.get();
                if (item instanceof BlockItem blockItem)
                    blockItem.registerBlocks(Item.BY_BLOCK, item); // (as the game does for its own)
                return item;
            });
        }

        public DeferredItem<BlockItem> registerSimpleBlockItem(String name, Supplier<? extends Block> block) {
            return register(name, () -> new BlockItem(block.get(), new Item.Properties()));
        }

        public DeferredItem<Item> registerSimpleItem(String name) {
            return registerItem(name, Item::new);
        }

        public <I extends Item> DeferredItem<I> registerItem(String name, Function<Item.Properties, ? extends I> make) {
            return register(name, () -> make.apply(new Item.Properties()));
        }
    }

    /** What the mod's items carry. */
    public static final class DataComponents extends DeferredRegister<DataComponentType<?>> {

        private DataComponents(ResourceKey<Registry<DataComponentType<?>>> registry, String namespace) {
            super(registry, namespace);
        }

        public <D> DeferredHolder<DataComponentType<?>, DataComponentType<D>> registerComponentType(String name,
                UnaryOperator<DataComponentType.Builder<D>> builder) {
            return register(name, () -> builder.apply(DataComponentType.builder()).build());
        }
    }
}
