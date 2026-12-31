package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * What a piece that comes in several looks and stands two blocks high (a rail of clothes) does about its two halves:
 * a lower and an upper one, as a door has. They are placed and go together, and wear the same look.
 */
final class TwoHigh {

    static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;

    private TwoHigh() {
    }

    static boolean lower(BlockState state) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER;
    }

    static boolean room(BlockPlaceContext context) {
        BlockPos pos = context.getClickedPos();
        Level level = context.getLevel();
        return pos.getY() < level.getMaxY() && level.getBlockState(pos.above()).canBeReplaced(context);
    }

    static void crown(Level level, BlockPos pos, BlockState state) {
        level.setBlock(pos.above(), state.setValue(HALF, DoubleBlockHalf.UPPER), Block.UPDATE_ALL);
    }

    /** What a half is once the cell over it or under it has changed: gone with its other half, or in that one's look. */
    static BlockState beside(BlockState state, Direction direction, BlockState neighbour) {
        if (direction != (lower(state) ? Direction.UP : Direction.DOWN))
            return state;
        if (!neighbour.is(state.getBlock()) || neighbour.getValue(HALF) == state.getValue(HALF))
            return Blocks.AIR.defaultBlockState();
        return state.setValue(VariantBlock.STYLE, neighbour.getValue(VariantBlock.STYLE));
    }

    /** A box for each way the piece may face, given facing north. */
    static Map<Direction, VoxelShape> shapes(double x0, double z0, double x1, double z1, double top) {
        return new EnumMap<>(Shapes.rotateHorizontal(Block.box(x0, 0, z0, x1, top, z1)));
    }
}
