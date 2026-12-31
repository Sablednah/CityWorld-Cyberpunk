package com.sablednah.cityworldcyberpunk.compat;

import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Function;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** 1.21.1 and 1.20.1: what later lines' {@code Shapes} and {@code Block} do with a block's boxes and these do not. */
public final class Boxes {

    private Boxes() {
    }

    /** A shape made facing north, turned to each of the four ways ({@code Shapes.rotateHorizontal}). */
    public static Map<Direction, VoxelShape> rotateHorizontal(VoxelShape north) {
        Map<Direction, VoxelShape> turned = new EnumMap<>(Direction.class);
        VoxelShape shape = north;
        for (Direction side : new Direction[] { Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST }) {
            turned.put(side, shape);
            VoxelShape[] next = { Shapes.empty() };
            // a quarter clockwise, seen from above: north comes to stand east
            shape.forAllBoxes((x0, y0, z0, x1, y1, z1) -> next[0] = Shapes.or(next[0], Shapes.box(1 - z1, y0, x0, 1 - z0, y1, x1)));
            shape = next[0];
        }
        return turned;
    }

    /** One shape for each state of a block, worked out once ({@code Block.getShapeForEachState}). */
    public static Function<BlockState, VoxelShape> forEachState(Block block, Function<BlockState, VoxelShape> shape) {
        Map<BlockState, VoxelShape> shapes = new HashMap<>();
        for (BlockState state : block.getStateDefinition().getPossibleStates())
            shapes.put(state, shape.apply(state));
        return shapes::get;
    }
}
