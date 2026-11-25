package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Cardboard boxes, one to three of different sizes in a pile (placed again on itself to add one), neat or
 * {@code crumpled}: rained on, sat on, half collapsed. CityWorld's spawn files pick both with
 * {@code [boxes=*,crumpled=*]}.
 */
public class CardboardBlock extends Block {

    public static final MapCodec<CardboardBlock> CODEC = simpleCodec(CardboardBlock::new);
    public static final IntegerProperty BOXES = IntegerProperty.create("boxes", 1, 3);
    public static final BooleanProperty CRUMPLED = BooleanProperty.create("crumpled");
    private static final VoxelShape[] SHAPES = { Block.box(3, 0, 3, 13, 8, 13), Block.box(1, 0, 1, 15, 9, 15),
            Block.box(1, 0, 1, 15, 14, 15) };

    public CardboardBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(BOXES, 1).setValue(CRUMPLED, false));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BOXES, CRUMPLED);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState there = context.getLevel().getBlockState(context.getClickedPos());
        return there.is(this) ? there.setValue(BOXES, Math.min(3, there.getValue(BOXES) + 1)) : defaultBlockState();
    }

    @Override
    protected boolean canBeReplaced(BlockState state, BlockPlaceContext context) {
        return !context.isSecondaryUseActive() && context.getItemInHand().is(asItem()) && state.getValue(BOXES) < 3
                || super.canBeReplaced(state, context);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES[state.getValue(BOXES) - 1];
    }
}
