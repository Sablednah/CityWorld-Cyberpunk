package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A walk-in shower, two cells (block/TallClutterBlock) and two and a half blocks high: a tray, a glass screen on
 * either side, the mixer, the riser and the head on the wall behind. {@code facing} is the open side, the way out. A
 * player walks in: what is solid is the tray (a pixel high) and the two screens, never the head, the tap or the rail
 * over the way in. The upper half's screens stand half a block into the cell over it, as a fence's collision does.
 */
public class ShowerBlock extends TallClutterBlock {

    public static final MapCodec<ShowerBlock> CODEC = simpleCodec(ShowerBlock::new);
    private static final VoxelShape TRAY = Block.box(0, 0, 0, 16, 1, 16);
    // the screens of a shower that opens north or south, then of one that opens east or west; lower half, upper half
    private static final VoxelShape[] SCREENS = {
            Shapes.or(TRAY, Block.box(0, 0, 0, 1, 16, 16), Block.box(15, 0, 0, 16, 16, 16)),
            Shapes.or(Block.box(0, 0, 0, 1, 24, 16), Block.box(15, 0, 0, 16, 24, 16)),
            Shapes.or(TRAY, Block.box(0, 0, 0, 16, 16, 1), Block.box(0, 0, 15, 16, 16, 16)),
            Shapes.or(Block.box(0, 0, 0, 16, 24, 1), Block.box(0, 0, 15, 16, 24, 16)) };

    public ShowerBlock(BlockBehaviour.Properties properties) {
        super(properties, 0, 0, 16, 16);
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        int across = state.getValue(FACING).getAxis() == Direction.Axis.Z ? 0 : 2;
        return SCREENS[across + (state.getValue(HALF) == DoubleBlockHalf.LOWER ? 0 : 1)];
    }
}
