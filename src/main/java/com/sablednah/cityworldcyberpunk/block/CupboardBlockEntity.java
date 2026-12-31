package com.sablednah.cityworldcyberpunk.block;

import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.ContainerUser;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * What is in a kitchen unit, a wall cupboard, a bathroom cabinet (one row of nine), a fridge-freezer or a filing
 * cabinet (three rows). A container with a loot table like any other, so CityWorld stocks one as it stocks a chest.
 * The block says how big it is and what it sounds like ({@link Holder}); nothing is drawn open.
 */
public class CupboardBlockEntity extends RandomizableContainerBlockEntity {

    /** A block that keeps its things in a cupboard. */
    public interface Holder {
        /** Rows of nine: 1 or 3. */
        int rows();

        /** 0 a wooden door, 1 a metal one, 2 a fridge's. */
        int door();
    }

    private NonNullList<ItemStack> items;

    private final ContainerOpenersCounter openers = new ContainerOpenersCounter() {
        @Override
        protected void onOpen(Level level, BlockPos pos, BlockState state) {
            sound(true);
        }

        @Override
        protected void onClose(Level level, BlockPos pos, BlockState state) {
            sound(false);
        }

        @Override
        protected void openerCountChanged(Level level, BlockPos pos, BlockState state, int before, int now) {
        }

        @Override
        public boolean isOwnContainer(Player player) {
            return player.containerMenu instanceof ChestMenu menu && menu.getContainer() == CupboardBlockEntity.this;
        }
    };

    public CupboardBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.CUPBOARD.get(), pos, state);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
    }

    private Holder holder() {
        return getBlockState().getBlock() instanceof Holder holder ? holder : null;
    }

    @Override
    public int getContainerSize() {
        Holder holder = holder();
        return holder != null && holder.rows() == 3 ? 27 : 9;
    }

    @Override
    protected void saveAdditional(ValueOutput output) {
        super.saveAdditional(output);
        if (!trySaveLootTable(output))
            ContainerHelper.saveAllItems(output, items);
    }

    @Override
    protected void loadAdditional(ValueInput input) {
        super.loadAdditional(input);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
        if (!tryLoadLootTable(input))
            ContainerHelper.loadAllItems(input, items);
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> items) {
        this.items = items;
    }

    @Override
    protected Component getDefaultName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return getContainerSize() == 27 ? ChestMenu.threeRows(id, inventory, this)
                : new ChestMenu(MenuType.GENERIC_9x1, id, inventory, this, 1);
    }

    @Override
    public void startOpen(ContainerUser user) {
        if (!remove && !user.getLivingEntity().isSpectator())
            openers.incrementOpeners(user.getLivingEntity(), getLevel(), getBlockPos(), getBlockState(),
                    user.getContainerInteractionRange());
    }

    @Override
    public void stopOpen(ContainerUser user) {
        if (!remove && !user.getLivingEntity().isSpectator())
            openers.decrementOpeners(user.getLivingEntity(), getLevel(), getBlockPos(), getBlockState());
    }

    @Override
    public List<ContainerUser> getEntitiesWithContainerOpen() {
        return openers.getEntitiesWithContainerOpen(getLevel(), getBlockPos());
    }

    /** The block's scheduled tick: whoever had it open may have walked away. */
    public void recheckOpen() {
        if (!remove)
            openers.recheckOpeners(getLevel(), getBlockPos(), getBlockState());
    }

    private void sound(boolean open) {
        Holder holder = holder();
        int door = holder == null ? 0 : holder.door();
        SoundEvent sound = door == 2 ? (open ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE)
                : door == 1 ? (open ? SoundEvents.IRON_TRAPDOOR_OPEN : SoundEvents.IRON_TRAPDOOR_CLOSE)
                        : (open ? SoundEvents.WOODEN_TRAPDOOR_OPEN : SoundEvents.WOODEN_TRAPDOOR_CLOSE);
        level.playSound(null, worldPosition.getX() + 0.5, worldPosition.getY() + 0.5, worldPosition.getZ() + 0.5, sound,
                SoundSource.BLOCKS, 0.5F, level.getRandom().nextFloat() * 0.1F + 0.9F);
    }

    /** A block's use: the cupboard at {@code pos} opens for the player. */
    public static InteractionResult open(Level level, BlockPos pos, Player player) {
        if (level instanceof ServerLevel && level.getBlockEntity(pos) instanceof CupboardBlockEntity cupboard)
            player.openMenu(cupboard);
        return InteractionResult.SUCCESS;
    }
}
