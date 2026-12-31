package com.sablednah.cityworldcyberpunk.compat;

import java.util.function.Function;
import java.util.function.UnaryOperator;

import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import com.sablednah.cityworldcyberpunk.platform.DeferredBlock;
import com.sablednah.cityworldcyberpunk.platform.DeferredHolder;
import com.sablednah.cityworldcyberpunk.platform.DeferredItem;
import com.sablednah.cityworldcyberpunk.platform.DeferredRegister;

/**
 * 1.21.1: the registers as the rest of the mod calls them. On this Minecraft line NeoForge's block register takes a
 * block's properties ready made, not a function that fills them in, and has no register of entity types with a
 * builder; the mod's code (written for 1.21.11) uses both forms throughout, so they are supplied here and every
 * registration reads as it does on the other lines.
 */
public final class Registers {

    private Registers() {
    }

    public static final class Blocks extends DeferredRegister.Blocks {

        public Blocks(String namespace) {
            super(namespace);
        }

        public <B extends Block> DeferredBlock<B> registerBlock(String name, Function<BlockBehaviour.Properties, ? extends B> make,
                UnaryOperator<BlockBehaviour.Properties> properties) {
            return register(name, () -> make.apply(properties.apply(BlockBehaviour.Properties.of())));
        }
    }

    public static final class Items extends DeferredRegister.Items {

        public Items(String namespace) {
            super(namespace);
        }

        public <I extends Item> DeferredItem<I> registerItem(String name, Function<Item.Properties, ? extends I> make,
                UnaryOperator<Item.Properties> properties) {
            return register(name, () -> make.apply(properties.apply(new Item.Properties())));
        }
    }

    public static final class Entities extends DeferredRegister<EntityType<?>> {

        public Entities(String namespace) {
            super(Registries.ENTITY_TYPE, namespace);
        }

        public <E extends Entity> DeferredHolder<EntityType<?>, EntityType<E>> registerEntityType(String name,
                EntityType.EntityFactory<E> factory, MobCategory category, UnaryOperator<EntityType.Builder<E>> builder) {
            return register(name, () -> builder.apply(EntityType.Builder.of(factory, category)).build());
        }
    }
}
