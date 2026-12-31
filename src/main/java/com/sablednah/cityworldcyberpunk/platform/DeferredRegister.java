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
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;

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

    public static Blocks createBlocks(String namespace) {
        return new Blocks(namespace);
    }

    public static Items createItems(String namespace) {
        return new Items(namespace);
    }

    public static Entities createEntities(String namespace) {
        return new Entities(namespace);
    }

    public static DataComponents createDataComponents(ResourceKey<Registry<DataComponentType<?>>> registry, String namespace) {
        return new DataComponents(registry, namespace);
    }

    protected Identifier id(String name) {
        return Identifier.fromNamespaceAndPath(namespace, name);
    }

    protected ResourceKey<T> key(String name) {
        return ResourceKey.create(registry, id(name));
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
        Registry<T> into = (Registry<T>) BuiltInRegistries.REGISTRY.getValue(registry.identifier());
        if (into != null)
            Registry.register(into, holder.getId(), made);
        holder.set(made);
    }

    /** The mod's blocks. */
    public static final class Blocks extends DeferredRegister<Block> {

        private Blocks(String namespace) {
            super(Registries.BLOCK, namespace);
        }

        public <B extends Block> DeferredBlock<B> registerBlock(String name, Function<BlockBehaviour.Properties, ? extends B> make,
                UnaryOperator<BlockBehaviour.Properties> properties) {
            return add(new DeferredBlock<>(id(name)),
                    () -> make.apply(properties.apply(BlockBehaviour.Properties.of()).setId(key(name))));
        }
    }

    /** The mod's items. */
    public static final class Items extends DeferredRegister<Item> {

        private Items(String namespace) {
            super(Registries.ITEM, namespace);
        }

        public DeferredItem<BlockItem> registerSimpleBlockItem(String name, Supplier<? extends Block> block) {
            return registerItem(name, p -> new BlockItem(block.get(), p), Item.Properties::useBlockDescriptionPrefix);
        }

        public DeferredItem<Item> registerSimpleItem(String name) {
            return registerItem(name, Item::new);
        }

        public <I extends Item> DeferredItem<I> registerItem(String name, Function<Item.Properties, ? extends I> make) {
            return registerItem(name, make, UnaryOperator.identity());
        }

        public <I extends Item> DeferredItem<I> registerItem(String name, Function<Item.Properties, ? extends I> make,
                UnaryOperator<Item.Properties> properties) {
            return add(new DeferredItem<>(id(name)), () -> {
                I item = make.apply(properties.apply(new Item.Properties()).setId(key(name)));
                if (item instanceof BlockItem blockItem)
                    blockItem.registerBlocks(Item.BY_BLOCK, item); // (as the game does for its own)
                return item;
            });
        }
    }

    /** The mod's entity types. */
    public static final class Entities extends DeferredRegister<EntityType<?>> {

        private Entities(String namespace) {
            super(Registries.ENTITY_TYPE, namespace);
        }

        public <E extends Entity> DeferredHolder<EntityType<?>, EntityType<E>> registerEntityType(String name,
                EntityType.EntityFactory<E> factory, MobCategory category, UnaryOperator<EntityType.Builder<E>> builder) {
            return register(name, () -> builder.apply(EntityType.Builder.of(factory, category)).build(key(name)));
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
