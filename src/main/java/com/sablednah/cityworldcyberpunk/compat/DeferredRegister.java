package com.sablednah.cityworldcyberpunk.compat;

import java.util.function.Supplier;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import com.sablednah.cityworldcyberpunk.platform.IEventBus;

/**
 * 1.20.1: NeoForge's DeferredRegister as the mod calls it, over Forge's. Same names, same shapes: {@code create},
 * {@code register(name, supplier)}, the {@code Blocks} and {@code Items} kinds with their helpers, and
 * {@code register(bus)}.
 */
public class DeferredRegister<T> {

    protected final com.sablednah.cityworldcyberpunk.platform.DeferredRegister<T> forge;
    protected final String namespace;

    protected DeferredRegister(ResourceKey<? extends Registry<T>> key, String namespace) {
        this.forge = com.sablednah.cityworldcyberpunk.platform.DeferredRegister.create(key, namespace);
        this.namespace = namespace;
    }

    public static <T> DeferredRegister<T> create(ResourceKey<? extends Registry<T>> key, String namespace) {
        return new DeferredRegister<>(key, namespace);
    }

    public <I extends T> DeferredHolder<T, I> register(String name, Supplier<? extends I> make) {
        return new DeferredHolder<>(forge.register(name, make));
    }

    public void register(IEventBus bus) {
        forge.register(bus);
    }

    public String getNamespace() {
        return namespace;
    }

    public static class Blocks extends DeferredRegister<Block> {

        protected Blocks(String namespace) {
            super(Registries.BLOCK, namespace);
        }

        public static Blocks createBlocks(String namespace) {
            return new Blocks(namespace);
        }

        @Override
        public <B extends Block> DeferredBlock<B> register(String name, Supplier<? extends B> make) {
            return new DeferredBlock<>(forge.register(name, make));
        }
    }

    public static class Items extends DeferredRegister<Item> {

        protected Items(String namespace) {
            super(Registries.ITEM, namespace);
        }

        public static Items createItems(String namespace) {
            return new Items(namespace);
        }

        @Override
        public <I extends Item> DeferredItem<I> register(String name, Supplier<? extends I> make) {
            return new DeferredItem<>(forge.register(name, make));
        }

        public <I extends Item> DeferredItem<I> registerItem(String name, java.util.function.Function<Item.Properties, ? extends I> make) {
            return register(name, () -> make.apply(new Item.Properties()));
        }

        public DeferredItem<Item> registerSimpleItem(String name) {
            return register(name, () -> new Item(new Item.Properties()));
        }

        public DeferredItem<BlockItem> registerSimpleBlockItem(String name, Supplier<? extends Block> block) {
            return register(name, () -> new BlockItem(block.get(), new Item.Properties()));
        }

        public DeferredItem<BlockItem> registerSimpleBlockItem(DeferredBlock<?> block) {
            return registerSimpleBlockItem(block.getId().getPath(), block);
        }
    }
}
