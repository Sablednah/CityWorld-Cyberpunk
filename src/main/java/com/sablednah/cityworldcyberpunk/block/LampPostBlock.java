package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A street light that is one block stacked: the bottom of a stack is its foot, the top its lit head, the rest the
 * pole. The shape is worked out from the same block above and below, so a player builds one by stacking, and
 * CityWorld's street-lamp pool ({@code #cityworld:light/street_lamp}, here the look's own copy of it) draws one the
 * same way: the pool's block, post-high. Only the head gives light.
 */
public class LampPostBlock extends Block {

    public static final MapCodec<LampPostBlock> CODEC = simpleCodec(LampPostBlock::new);

    public enum Part implements StringRepresentable {
        BASE, POLE, HEAD;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    public static final EnumProperty<Part> PART = EnumProperty.create("part", Part.class);

    private static final VoxelShape POLE = Block.box(6, 0, 6, 10, 16, 10), HEAD = Block.box(2, 0, 2, 14, 13, 14);

    public LampPostBlock(BlockBehaviour.Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(PART, Part.HEAD));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(PART);
    }

    /** The head where nothing of the lamp is above; else the foot where nothing of it is below; else the pole. */
    private BlockState shaped(BlockState state, BlockGetter level, BlockPos pos) {
        boolean above = level.getBlockState(pos.above()).is(this), below = level.getBlockState(pos.below()).is(this);
        return state.setValue(PART, !above ? Part.HEAD : !below ? Part.BASE : Part.POLE);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return shaped(defaultBlockState(), context.getLevel(), context.getClickedPos());
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos,
            Direction direction, BlockPos neighbourPos, BlockState neighbourState, RandomSource random) {
        return direction.getAxis().isVertical() ? shaped(state, level, pos) : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(PART) == Part.HEAD ? HEAD : POLE;
    }

    /** For the registration's light level: the head alone is lit. */
    public static int light(BlockState state) {
        return state.getValue(PART) == Part.HEAD ? 15 : 0;
    }
}
