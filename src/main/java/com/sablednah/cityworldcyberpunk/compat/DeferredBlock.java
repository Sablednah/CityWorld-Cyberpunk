package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;
import com.sablednah.cityworldcyberpunk.platform.RegistryObject;

/** 1.20.1: a registered block (see {@link DeferredHolder}). */
public class DeferredBlock<B extends Block> extends DeferredHolder<Block, B> implements ItemLike {

    public DeferredBlock(RegistryObject<B> object) {
        super(object);
    }

    @Override
    public Item asItem() {
        return get().asItem();
    }
}
