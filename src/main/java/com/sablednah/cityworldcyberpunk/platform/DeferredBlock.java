package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;

/** A block that will be registered, which stands for its item where one is wanted. */
public class DeferredBlock<T extends Block> extends DeferredHolder<Block, T> implements ItemLike {

    protected DeferredBlock(ResourceLocation id) {
        super(id);
    }

    @Override
    public Item asItem() {
        return get().asItem();
    }
}
