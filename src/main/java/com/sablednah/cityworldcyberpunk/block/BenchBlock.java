package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.entity.SeatEntity;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.phys.BlockHitResult;

/**
 * A metal park bench (owner, 2026-11-27: "metal park benches (that corner connect like stairs) to replace the fake
 * 'stairs' seats in parks"). It IS a stair block, so it turns corners as stairs do and goes wherever CityWorld
 * stands a stair for a seat; only its look is a bench's, and it is sat on by using it.
 */
public class BenchBlock extends StairBlock {

    public BenchBlock(BlockState base, BlockBehaviour.Properties properties) {
        super(base, properties);
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        // (a stair faces the way it climbs, which is the bench's back: the sitter looks the other way)
        return state.getValue(HALF) == Half.BOTTOM
                ? SeatEntity.sit(level, pos, player, 0.5, state.getValue(FACING).getOpposite()) : InteractionResult.PASS;
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(net.minecraft.world.level.block.state.BlockState state,
            net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos, net.minecraft.world.entity.player.Player player,
            net.minecraft.world.InteractionHand hand, net.minecraft.world.phys.BlockHitResult hit) {
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
