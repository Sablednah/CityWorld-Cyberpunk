package com.sablednah.cityworldcyberpunk.platform;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.ItemLike;

/** An item that will be registered. */
public class DeferredItem<T extends Item> extends DeferredHolder<Item, T> implements ItemLike {

    protected DeferredItem(ResourceLocation id) {
        super(id);
    }

    @Override
    public Item asItem() {
        return get();
    }
}
