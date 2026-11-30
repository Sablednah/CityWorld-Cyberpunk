package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A searchlight slung under something: a lamp housing on the underside of the block above, and a beam of light
 * swept slowly round below it (client/SearchlightRenderer). The patrol craft that hovers over the city carries one
 * (owner, 2026-11-29: a police spinner with a searchlight in place of the balloons).
 */
public class SearchlightBlock extends BaseEntityBlock {

    public static final MapCodec<SearchlightBlock> CODEC = simpleCodec(SearchlightBlock::new);
    private static final VoxelShape SHAPE = Block.box(4, 8, 4, 12, 16, 12);

    public SearchlightBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new SearchlightBlockEntity(pos, state);
    }
}
