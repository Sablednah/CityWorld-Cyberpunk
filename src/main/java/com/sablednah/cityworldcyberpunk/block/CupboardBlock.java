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
import net.minecraft.world.phys.BlockHitResult;

/**
 * A cupboard with a front: a kitchen's wall unit, a bathroom's mirrored cabinet, an office's filing cabinet. A
 * piece with one box (block/ClutterBlock) that holds things (block/CupboardBlockEntity): {@code rows} of nine, and
 * {@code door} says what it sounds like (0 wood, 1 metal, 2 a fridge).
 */
public class CupboardBlock extends ClutterBlock implements EntityBlock, CupboardBlockEntity.Holder {

    private final double x0, y0, z0, x1, y1, z1;
    private final int rows, door;

    public CupboardBlock(BlockBehaviour.Properties properties, double x0, double y0, double z0, double x1, double y1,
            double z1, int rows, int door) {
        super(properties, x0, y0, z0, x1, y1, z1);
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.x1 = x1;
        this.y1 = y1;
        this.z1 = z1;
        this.rows = rows;
        this.door = door;
    }


    @Override
    public int rows() {
        return rows;
    }

    @Override
    public int door() {
        return door;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new CupboardBlockEntity(pos, state);
    }

    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return CupboardBlockEntity.open(level, pos, player);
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
        return AbstractContainerMenu.getRedstoneSignalFromBlockEntity(level.getBlockEntity(pos));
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
