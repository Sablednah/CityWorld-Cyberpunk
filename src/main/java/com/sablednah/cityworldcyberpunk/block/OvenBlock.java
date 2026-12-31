package com.sablednah.cityworldcyberpunk.block;

import com.mojang.serialization.MapCodec;
import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.stats.Stats;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.AbstractFurnaceBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A cooker the height of a kitchen unit, a hob on top: the game's smoker by another shape. It is the game's own
 * furnace block (its {@code facing}, the way the door faces, and its {@code lit}) with a block entity that is the
 * game's own furnace entity cooking the smoking recipes (block/OvenBlockEntity), and it opens the smoker's menu.
 * No smoke and no crackle: a kitchen's oven is quiet.
 */
public class OvenBlock extends AbstractFurnaceBlock implements KitchenRun {

    public static final MapCodec<OvenBlock> CODEC = simpleCodec(OvenBlock::new);

    public OvenBlock(BlockBehaviour.Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends AbstractFurnaceBlock> codec() {
        return CODEC;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new OvenBlockEntity(pos, state);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return createFurnaceTicker(level, type, CyberBlockEntities.OVEN.get());
    }

    @Override
    protected void openContainer(Level level, BlockPos pos, Player player) {
        if (level.getBlockEntity(pos) instanceof OvenBlockEntity oven) {
            player.openMenu(oven);
            player.awardStat(Stats.INTERACT_WITH_SMOKER);
        }
    }
}
