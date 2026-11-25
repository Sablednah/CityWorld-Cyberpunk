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
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.block.state.properties.RotationSegment;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Cardboard boxes, one to three of different sizes in a pile (placed again on itself to add one), neat or
 * {@code crumpled}: rained on, sat on, half collapsed, and turned to any of sixteen angles as a skull is. CityWorld's
 * spawn files pick all three with {@code [boxes=*,crumpled=*,rotation=*]}.
 */
public class CardboardBlock extends Block {

    public static final MapCodec<CardboardBlock> CODEC = simpleCodec(CardboardBlock::new);
    public static final IntegerProperty BOXES = IntegerProperty.create("boxes", 1, 3);
    public static final BooleanProperty CRUMPLED = BooleanProperty.create("crumpled");
    public static final IntegerProperty ROTATION = BlockStateProperties.ROTATION_16;
    private static final VoxelShape[] SHAPES = { Block.box(3, 0, 3, 13, 8, 13), Block.box(1, 0, 1, 15, 9, 15),
            Block.box(1, 0, 1, 15, 14, 15) };

    public CardboardBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(BOXES, 1).setValue(CRUMPLED, false)
                .setValue(ROTATION, 0));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BOXES, CRUMPLED, ROTATION);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState there = context.getLevel().getBlockState(context.getClickedPos());
        if (there.is(this))
            return there.setValue(BOXES, Math.min(3, there.getValue(BOXES) + 1)); // the pile keeps its angle
        return defaultBlockState().setValue(ROTATION, RotationSegment.convertToSegment(context.getRotation() + 180.0F));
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
