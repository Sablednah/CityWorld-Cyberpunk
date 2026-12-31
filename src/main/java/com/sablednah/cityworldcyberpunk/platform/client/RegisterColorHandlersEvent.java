package com.sablednah.cityworldcyberpunk.platform.client;

import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.minecraft.client.color.item.ItemColor;
import net.minecraft.world.level.ItemLike;

/** The step at which what is drawn in grey is given its tint. */
public final class RegisterColorHandlersEvent {

    private RegisterColorHandlersEvent() {
    }

    /** The items'. */
    public static final class Item {

        public void register(ItemColor tint, ItemLike... items) {
            ColorProviderRegistry.ITEM.register(tint, items);
        }
    }
}
