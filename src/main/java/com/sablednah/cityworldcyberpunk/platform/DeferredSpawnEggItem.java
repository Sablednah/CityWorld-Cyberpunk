package com.sablednah.cityworldcyberpunk.platform;

import java.util.function.Supplier;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.SpawnEggItem;

/** A spawn egg for a creature of the mod: every entity type is registered before the first item is made ({@link RegisterEvent}). */
public class DeferredSpawnEggItem extends SpawnEggItem {

    public DeferredSpawnEggItem(Supplier<? extends EntityType<? extends Mob>> type, int backgroundColor, int highlightColor,
            Properties properties) {
        super(type.get(), backgroundColor, highlightColor, properties);
    }
}
