package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;
import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A statue's plinth (owner, 2026-11-24: "have player statues of the people who have played the game appear"). The
 * block is the stone; its block entity stands the figure on it: one of Minecraft's own mannequins, several times
 * life size, in the skin of someone who has played in this world, picked by where the plinth stands. Break the
 * plinth and the figure goes with it. CityWorld stands plinths through a spawn file, like any block.
 */
public class StatuePlinthBlock extends BaseEntityBlock {

    public static final MapCodec<StatuePlinthBlock> CODEC = simpleCodec(StatuePlinthBlock::new);

    public StatuePlinthBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    // 1.21.1: a block entity has no leave-taking of its own on this line; the block's is where the figure is taken down
    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.is(newState.getBlock()) && level.getBlockEntity(pos) instanceof StatuePlinthBlockEntity plinth)
            plinth.takeDown();
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new StatuePlinthBlockEntity(pos, state);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide() ? null : createTickerHelper(type, HoloBlocks.PLINTH_ENTITY.get(), StatuePlinthBlockEntity::serverTick);
    }
}
