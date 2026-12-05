package com.sablednah.cityworldcyberpunk.sign;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.CeilingHangingSignBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.WallHangingSignBlock;
import net.minecraft.world.level.block.WallSignBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.WoodType;

/** Vanilla's four sign blocks, making the neon block entities (and ticking them: the edit lock times out). */
public final class NeonSignBlocks {

    private NeonSignBlocks() {
    }

    public static class Standing extends StandingSignBlock {
        public Standing(WoodType type, BlockBehaviour.Properties properties) {
            super(properties, type); // (1.20.1: properties first)
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new NeonSignBlockEntity(pos, state);
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
            return createTickerHelper(type, NeonSigns.SIGN_ENTITY.get(), SignBlockEntity::tick);
        }
    }

    public static class Wall extends WallSignBlock {
        public Wall(WoodType type, BlockBehaviour.Properties properties) {
            super(properties, type); // (1.20.1: properties first)
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new NeonSignBlockEntity(pos, state);
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
            return createTickerHelper(type, NeonSigns.SIGN_ENTITY.get(), SignBlockEntity::tick);
        }
    }

    public static class Ceiling extends CeilingHangingSignBlock {
        public Ceiling(WoodType type, BlockBehaviour.Properties properties) {
            super(properties, type); // (1.20.1: properties first)
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new NeonHangingSignBlockEntity(pos, state);
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
            return createTickerHelper(type, NeonSigns.HANGING_SIGN_ENTITY.get(), SignBlockEntity::tick);
        }
    }

    public static class WallHanging extends WallHangingSignBlock {
        public WallHanging(WoodType type, BlockBehaviour.Properties properties) {
            super(properties, type); // (1.20.1: properties first)
        }

        @Override
        public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new NeonHangingSignBlockEntity(pos, state);
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
            return createTickerHelper(type, NeonSigns.HANGING_SIGN_ENTITY.get(), SignBlockEntity::tick);
        }
    }
}
