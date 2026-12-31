package com.sablednah.cityworldcyberpunk.block;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import com.mojang.serialization.MapCodec;
import com.sablednah.cityworldcyberpunk.atm.Atm;
import com.sablednah.cityworldcyberpunk.atm.AtmPayloads;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * A cash machine: a piece with a front (its screen), stood against a wall. Using it shows the player's balance
 * (atm/Atm). CityWorld stands them through {@code #cityworld:fittings/atm}, on a base block against an inside wall,
 * the screen to the room.
 */
public class AtmBlock extends ClutterBlock {

    private final double x0, y0, z0, x1, y1, z1;

    public AtmBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1, double z1) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new AtmBlock(p, x0, y0, z0, x1, y1, z1));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player instanceof ServerPlayer customer)
            Atm.show(customer, pos, AtmPayloads.NOTHING);
        return InteractionResult.sidedSuccess(level.isClientSide());
    }
}
