package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * An office's water cooler (block/TallClutterBlock): the stand below, the bottle on it, its {@code facing} the side
 * the taps are on. The bottle fills ten pixels of the upper cell, so its box is its own.
 */
public class WaterCoolerBlock extends TallClutterBlock {

    public static final MapCodec<WaterCoolerBlock> CODEC = simpleCodec(WaterCoolerBlock::new);
    private static final VoxelShape STAND = Block.box(4, 0, 4, 12, 16, 12);
    private static final VoxelShape BOTTLE = Block.box(4.5, 0, 4.5, 11.5, 10, 11.5);

    public WaterCoolerBlock(BlockBehaviour.Properties properties) {
        super(properties, 4, 4, 12, 12);
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER ? STAND : BOTTLE;
    }
}
