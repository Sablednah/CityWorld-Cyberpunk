package com.sablednah.cityworldcyberpunk.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;

/**
 * Wet roots (owner, 2026-11-27: "a custom 'wet roots' block that's actually accepted as growing crops on and can be
 * waterlogged .. full sci fi soilless crop farm"): a tray with a mat of roots across its top. Anything that grows
 * in soil grows on it (crops, stems, saplings, flowers), and while it holds water its crops grow as on wet
 * farmland. It is never trampled and never dries to dirt. CityWorld lays it as the bed of every field in this
 * look (palette part farm/soil), full of water.
 */
public class WetRootsBlock extends Block implements SimpleWaterloggedBlock {

    public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;

    public WetRootsBlock(BlockBehaviour.Properties properties) {
        super(properties);
        // wet as it comes: what worldgen lays is the default state
        registerDefaultState(stateDefinition.any().setValue(WATERLOGGED, true));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(WATERLOGGED);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        // by hand it is as wet as where it is put: pour a bucket on it
        return defaultBlockState().setValue(WATERLOGGED,
                context.getLevel().getFluidState(context.getClickedPos()).getType() == Fluids.WATER);
    }

    /**
     * The water is the tray's own, not the world's: wet is a state of the block, and there is no fluid in the
     * cell. (It was a real water source, and the game drips from under whatever a fluid stands on: a rack of beds
     * rained on every deck below it. Owner, 2026-11-28: "can we stop leaking".) A bucket still fills and empties it.
     */
    @Override
    public FluidState getFluidState(BlockState state) {
        return Fluids.EMPTY.defaultFluidState();
    }

    /** Soil to anything that grows upward out of soil. */
    @Override
    public boolean canSustainPlant(BlockState state, BlockGetter level, BlockPos soilPosition, Direction facing,
            net.minecraftforge.common.IPlantable plantable) {
        // (1.20.1: yes or no, where the later lines can answer "as the game would"; the game's own answer for this
        // block, not being farmland, is no)
        return facing == Direction.UP && plantable.getPlant(level, soilPosition.relative(facing)).getBlock() instanceof BushBlock;
    }

    /** Wet farmland to a crop, while it holds water. */
    @Override
    public boolean isFertile(BlockState state, BlockGetter level, BlockPos pos) {
        return state.getValue(WATERLOGGED);
    }
}
