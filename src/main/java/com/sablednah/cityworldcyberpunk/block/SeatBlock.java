package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;
import com.sablednah.cityworldcyberpunk.entity.SeatEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** A chair or a stool: a piece of clutter with a front that a player sits on by using it. */
public class SeatBlock extends ClutterBlock {

    private final double x0, y0, z0, x1, y1, z1, seat;

    /** {@code seat}: how high the sitter sits, in sixteenths of the block. */
    public SeatBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1, double z1,
            double seat) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
        this.seat = seat;
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new SeatBlock(p, x0, y0, z0, x1, y1, z1, seat));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return SeatEntity.sit(level, pos, player, seat / 16.0, state.getValue(FACING));
    }
}
