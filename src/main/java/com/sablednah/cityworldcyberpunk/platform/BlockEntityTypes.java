package com.sablednah.cityworldcyberpunk.platform;

import java.util.Set;

import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;

/** Makes a kind of block entity: the game keeps its own way to itself, and NeoForge opens it. */
public final class BlockEntityTypes {

    private BlockEntityTypes() {
    }

    public static <T extends BlockEntity> BlockEntityType<T> of(FabricBlockEntityTypeBuilder.Factory<T> maker, Block... blocks) {
        return FabricBlockEntityTypeBuilder.create(maker, blocks).build();
    }

    public static <T extends BlockEntity> BlockEntityType<T> of(FabricBlockEntityTypeBuilder.Factory<T> maker, Set<Block> blocks) {
        return of(maker, blocks.toArray(Block[]::new));
    }
}
