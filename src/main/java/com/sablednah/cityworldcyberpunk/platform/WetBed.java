package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.block.WetRootsBlock;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.fabricmc.fabric.api.util.TriState;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

/**
 * The hydroponic bed as soil. The game asks for its own earth and farmland by name; the mixins of PlantsMixin and
 * CropBlockMixin ask the bed itself ({@link WetRootsBlock}), as NeoForge has every plant ask what it stands on.
 */
public final class WetBed {

    private WetBed() {
    }

    /** Whether the plant that is, or is to be, at {@code pos} stands on a bed that will have it. */
    public static boolean under(BlockState plant, BlockGetter level, BlockPos pos) {
        // (the upper half of a tall plant stands on its lower half and on nothing else)
        if (plant.getOptionalValue(BlockStateProperties.DOUBLE_BLOCK_HALF).orElse(DoubleBlockHalf.LOWER) == DoubleBlockHalf.UPPER)
            return false;
        BlockPos below = pos.below();
        BlockState soil = level.getBlockState(below);
        return soil.getBlock() instanceof WetRootsBlock bed && bed.canSustainPlant(soil, level, below, Direction.UP, plant) == TriState.TRUE;
    }
}
