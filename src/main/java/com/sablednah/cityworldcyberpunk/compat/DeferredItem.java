package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;
import com.sablednah.cityworldcyberpunk.platform.RegistryObject;

/** 1.20.1: a registered item (see {@link DeferredHolder}). */
public class DeferredItem<I extends Item> extends DeferredHolder<Item, I> implements ItemLike {

    public DeferredItem(RegistryObject<I> object) {
        super(object);
    }

    @Override
    public Item asItem() {
        return get();
    }

    public ItemStack toStack() {
        return new ItemStack(get());
    }
}
