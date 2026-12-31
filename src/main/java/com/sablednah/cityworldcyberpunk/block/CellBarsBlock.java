package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathComputationType;

/**
 * A cell's bars, at the EDGE of their block in one line with a shut door's leaf (owner, 2026-12-30: "the didgy police
 * cel bars that connect in middle - and the iron door thats on an edge. we can fig this will our own cell bars that sit
 * at the edge of the block like the door."). {@code facing} is the side of the block they stand along; {@code shape} is a
 * kerb's, so a cage turns its corners, inner and outer. Three sixteenths deep, as a door is, and nobody walks through.
 */
public class CellBarsBlock extends KerbBlock {

    public static final MapCodec<CellBarsBlock> CODEC = simpleCodec(CellBarsBlock::new);

    public CellBarsBlock(BlockBehaviour.Properties properties) {
        super(properties, 3, 16);
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // (on the near side of the block, where a door put down from the same spot has its leaf; over or under other
        // bars, in their line)
        BlockState state = defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
        if (context.getClickedFace().getAxis().isVertical()) {
            BlockState on = context.getLevel().getBlockState(context.getClickedPos().relative(context.getClickedFace().getOpposite()));
            if (on.is(this))
                state = state.setValue(FACING, on.getValue(FACING));
        }
        return state.setValue(SHAPE, shapeOf(state, context.getLevel(), context.getClickedPos()));
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }
}
