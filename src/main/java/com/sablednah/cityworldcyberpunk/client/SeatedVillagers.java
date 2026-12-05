package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.minecraft.world.entity.Entity;

/**
 * Which villagers are to be drawn sitting: the ones in a hover car. The model asks as it poses itself
 * (mixin/VillagerModelMixin).
 *
 * <p><b>1.21.1:</b> a model is posed from the creature itself on this line, so there is no mark to put on a render
 * state: the question is asked of the villager.</p>
 */
public final class SeatedVillagers {

    private SeatedVillagers() {
    }

    public static boolean seated(Entity villager) {
        return villager.getVehicle() instanceof HoverCarEntity;
    }
}
