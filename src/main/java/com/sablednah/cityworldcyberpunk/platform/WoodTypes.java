package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.fabric.api.object.builder.v1.block.type.WoodTypeBuilder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.properties.WoodType;

/** Tells the game of a kind of wood: it keeps its own way to itself, and NeoForge opens it. */
public final class WoodTypes {

    private WoodTypes() {
    }

    public static WoodType register(WoodType wood) {
        return WoodTypeBuilder.copyOf(wood).register(ResourceLocation.parse(wood.name()), wood.setType());
    }
}
