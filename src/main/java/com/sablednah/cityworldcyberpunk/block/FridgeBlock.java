package com.sablednah.cityworldcyberpunk.block;


import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;

/**
 * A fridge-freezer: two blocks high (block/TallClutterBlock), three rows of storage, a door's clunk when it is
 * opened and shut. What is in it is kept by its LOWER half; using either half opens it.
 */
public class FridgeBlock extends TallClutterBlock implements EntityBlock, CupboardBlockEntity.Holder {

    private final double x0, z0, x1, z1;

    public FridgeBlock(BlockBehaviour.Properties properties, double x0, double z0, double x1, double z1) {
        super(properties, x0, z0, x1, z1);
        this.x0 = x0;
        this.z0 = z0;
        this.x1 = x1;
        this.z1 = z1;
    }


    @Override
    public int rows() {
        return 3;
    }

    @Override
    public int door() {
        return 2;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER ? new CupboardBlockEntity(pos, state) : null;
    }

    private static BlockPos store(BlockState state, BlockPos pos) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER ? pos : pos.below();
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return CupboardBlockEntity.open(level, store(state, pos), player);
    }

    // 1.21.1: a block that goes drops what it holds and tells its neighbours here (later lines: the block entity's own
    // leave-taking, and affectNeighborsAfterRemoval)
    @Override
    public void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        com.sablednah.cityworldcyberpunk.compat.Contents.drop(state, newState, level, pos);
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    public void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.getBlockEntity(pos) instanceof CupboardBlockEntity cupboard)
            cupboard.recheckOpen();
    }

    @Override
    public boolean hasAnalogOutputSignal(BlockState state) {
        return true;
    }

    @Override
    public int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos) {
        return AbstractContainerMenu.getRedstoneSignalFromBlockEntity(level.getBlockEntity(store(state, pos)));
    }

    // 1.20.1: one use() for a block, with or without an item (compat/ItemInteractionResult)
    @Override
    public net.minecraft.world.InteractionResult use(BlockState state, net.minecraft.world.level.Level level, net.minecraft.core.BlockPos pos,
            net.minecraft.world.entity.player.Player player, net.minecraft.world.InteractionHand hand,
            net.minecraft.world.phys.BlockHitResult hit) {
        return hand == net.minecraft.world.InteractionHand.MAIN_HAND ? useWithoutItem(state, level, pos, player, hit)
                : net.minecraft.world.InteractionResult.PASS;
    }
}
