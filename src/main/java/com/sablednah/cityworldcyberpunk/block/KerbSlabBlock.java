package com.sablednah.cityworldcyberpunk.block;

import java.util.EnumMap;
import java.util.Map;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A road slab with a kerb's lip along the side its {@code facing} names: the kerb carried over a bridge, where the
 * deck is half slabs and the lip cannot stand in a cell of its own. CityWorld finds it from the deck slab's id by
 * name ({@code <deck>_kerb}) and lays it against each pavement.
 */
public class KerbSlabBlock extends HorizontalDirectionalBlock {

    public static final MapCodec<KerbSlabBlock> CODEC = simpleCodec(KerbSlabBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = new EnumMap<>(Direction.class);
    static {
        VoxelShape slab = Block.box(0, 0, 0, 16, 8, 16);
        SHAPES.put(Direction.NORTH, Shapes.or(slab, Block.box(0, 8, 0, 16, 16, 5)));
        SHAPES.put(Direction.EAST, Shapes.or(slab, Block.box(11, 8, 0, 16, 16, 16)));
        SHAPES.put(Direction.SOUTH, Shapes.or(slab, Block.box(0, 8, 11, 16, 16, 16)));
        SHAPES.put(Direction.WEST, Shapes.or(slab, Block.box(0, 8, 0, 5, 16, 16)));
    }

    public KerbSlabBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }
}
