package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/** A car gone to ruin. {@code askew}: it was left standing some twenty degrees off its line, one way or the other. */
public class WreckedCarBlock extends CarShellBlock {

    public static final MapCodec<WreckedCarBlock> CODEC = simpleCodec(WreckedCarBlock::new);
    public static final BooleanProperty ASKEW = BooleanProperty.create("askew");

    public WreckedCarBlock(BlockBehaviour.Properties properties) {
        this(properties, false);
    }

    public WreckedCarBlock(BlockBehaviour.Properties properties, boolean van) {
        super(properties, van);
        registerDefaultState(defaultBlockState().setValue(ASKEW, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(ASKEW);
    }

    /** Put down by a player who crouches, it stands askew. */
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        return state == null ? null : state.setValue(ASKEW, context.isSecondaryUseActive());
    }
}
