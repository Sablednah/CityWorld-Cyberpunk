package com.sablednah.cityworldcyberpunk.block;

import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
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
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * What is in a garbage can (one row) or a dumpster (three rows), the lid lifting while anyone has it open, as a
 * barrel's does. A container with a loot table like any other: a spawn file gives one its table in the block's data
 * ({@code {LootTable:"..."}}), and CityWorld leaves a tabled container alone.
 */
public class BinBlockEntity extends RandomizableContainerBlockEntity {

    private NonNullList<ItemStack> items;

    private final ContainerOpenersCounter openers = new ContainerOpenersCounter() {
        @Override
        protected void onOpen(Level level, BlockPos pos, BlockState state) {
            sound(SoundEvents.IRON_TRAPDOOR_OPEN);
            lid(state, true);
        }

        @Override
        protected void onClose(Level level, BlockPos pos, BlockState state) {
            sound(SoundEvents.IRON_TRAPDOOR_CLOSE);
            lid(state, false);
        }

        @Override
        protected void openerCountChanged(Level level, BlockPos pos, BlockState state, int before, int now) {
        }

        @Override
        public boolean isOwnContainer(Player player) {
            return player.containerMenu instanceof ChestMenu menu && menu.getContainer() == BinBlockEntity.this;
        }
    };

    public BinBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.BIN.get(), pos, state);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
    }

    private boolean big() {
        return getBlockState().getBlock() instanceof DumpsterBlock || getBlockState().getBlock() instanceof StorageBlock;
    }

    @Override
    public int getContainerSize() {
        return big() ? 27 : 9;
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
        return big() ? ChestMenu.threeRows(id, inventory, this) : new ChestMenu(MenuType.GENERIC_9x1, id, inventory, this, 1);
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

    public void recheckOpen() {
        if (!remove)
            openers.recheckOpeners(getLevel(), getBlockPos(), getBlockState());
    }

    private void lid(BlockState state, boolean open) {
        if (state.hasProperty(BlockStateProperties.OPEN))
            level.setBlock(getBlockPos(), state.setValue(BlockStateProperties.OPEN, open), 3);
    }

    private void sound(SoundEvent sound) {
        level.playSound(null, worldPosition.getX() + 0.5, worldPosition.getY() + 0.8, worldPosition.getZ() + 0.5, sound,
                SoundSource.BLOCKS, 0.5F, level.getRandom().nextFloat() * 0.1F + (big() ? 0.75F : 1.0F));
    }

    /** For the block's use: a can or dumpster opens its menu. */
    public static Container at(Level level, BlockPos pos) {
        return level.getBlockEntity(pos) instanceof BinBlockEntity bin ? bin : null;
    }
}
