package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.SkyBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** A searchlight's place in the world: it holds nothing, and is there for its renderer to draw the beam from. */
public class SearchlightBlockEntity extends BlockEntity {

    public SearchlightBlockEntity(BlockPos pos, BlockState state) {
        super(SkyBlocks.SEARCHLIGHT_ENTITY.get(), pos, state);
    }

    /** 1.20.1: what the beam may reach (client/SearchlightRenderer's LENGTH), for the game to cull by. */
    @Override
    public net.minecraft.world.phys.AABB getRenderBoundingBox() {
        return new net.minecraft.world.phys.AABB(getBlockPos()).inflate(56);
    }
}
