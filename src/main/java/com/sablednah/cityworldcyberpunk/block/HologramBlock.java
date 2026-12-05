package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A hologram of another block (owner, 2026-11-24: "holographic blocks are non-solid, transparent ... with a blue
 * tint and a light glow/glitch effect ... it's a copy that's just light"). One block for every block in the game,
 * modded ones included: its block entity remembers which block state it shows, and the client draws that block's
 * own model see-through and blue. It has no collision, and nothing about the block it copies is touched.
 *
 * <p>Because it is an ordinary block with data, worldgen can place one: CityWorld's schematic wrapper (7.4) writes
 * the block it stands in for into the block entity as {@code cityworld_wrapped}, which {@link HologramBlockEntity}
 * reads.</p>
 */
public class HologramBlock extends BaseEntityBlock {

    public static final MapCodec<HologramBlock> CODEC = simpleCodec(HologramBlock::new);

    public HologramBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new HologramBlockEntity(pos, state);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE; // the block entity's renderer draws it
    }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) {
        return true;
    }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) {
        return 1.0F;
    }
}
