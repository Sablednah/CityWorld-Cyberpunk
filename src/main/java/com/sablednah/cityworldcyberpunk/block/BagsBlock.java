package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Rubbish bags, one to four in a heap (placed again on itself to add one, as sea pickles are), so a few together
 * stand at different heights. CityWorld's spawn files pick the count with {@code [bags=*]}.
 */
public class BagsBlock extends Block {

    public static final MapCodec<BagsBlock> CODEC = simpleCodec(BagsBlock::new);
    public static final IntegerProperty BAGS = IntegerProperty.create("bags", 1, 4);
    private static final VoxelShape[] SHAPES = { Block.box(4, 0, 4, 12, 9, 12), Block.box(2, 0, 2, 14, 9, 14),
            Block.box(1, 0, 1, 15, 10, 15), Block.box(1, 0, 1, 15, 15, 15) };

    public BagsBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(BAGS, 1));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BAGS);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState there = context.getLevel().getBlockState(context.getClickedPos());
        return there.is(this) ? there.setValue(BAGS, Math.min(4, there.getValue(BAGS) + 1)) : defaultBlockState();
    }

    @Override
    protected boolean canBeReplaced(BlockState state, BlockPlaceContext context) {
        return !context.isSecondaryUseActive() && context.getItemInHand().is(asItem()) && state.getValue(BAGS) < 4
                || super.canBeReplaced(state, context);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES[state.getValue(BAGS) - 1];
    }
}
