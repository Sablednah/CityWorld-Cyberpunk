package com.sablednah.cityworldcyberpunk.platform;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.PoweredRailBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A rail that speeds a minecart as the game's powered rail does. The game's class of that name says only how such a rail is
 * lit: what a lit one does to a cart it does for its own powered rail alone, asked for by name. The mixins that have to do
 * with it (AbstractMinecart, OldMinecartBehavior, NewMinecartBehavior, PoweredRailBlock) ask {@link #is} instead.
 */
public class BoosterRailBlock extends PoweredRailBlock {

    public BoosterRailBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    /** Whether the rail is the block asked for; one of these is when that is the game's powered rail. */
    public static boolean is(BlockState rail, Block asked, Operation<Boolean> is) {
        return is.call(rail, asked) || asked == Blocks.POWERED_RAIL && rail.getBlock() instanceof BoosterRailBlock;
    }

    /** Whether a rail speeds carts: two that do hand their light on to each other, of whichever kind they are. */
    public static boolean boosts(BlockState rail) {
        return rail.is(Blocks.POWERED_RAIL) || rail.getBlock() instanceof BoosterRailBlock;
    }
}
