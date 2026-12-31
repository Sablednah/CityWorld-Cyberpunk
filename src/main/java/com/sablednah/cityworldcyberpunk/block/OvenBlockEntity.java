package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.CyberBlockEntities;
import com.sablednah.cityworldcyberpunk.ServerOptions;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.SmokerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * An oven's inside: the game's furnace entity given the smoking recipes and the smoker's menu, as the game's own
 * SmokerBlockEntity is. A piece of fuel lasts the share of its furnace time that {@code rooms.ovenFuelShare} says
 * (a half as shipped, which is the smoker's).
 */
public class OvenBlockEntity extends AbstractFurnaceBlockEntity {

    public OvenBlockEntity(BlockPos pos, BlockState state) {
        super(CyberBlockEntities.OVEN.get(), pos, state, RecipeType.SMOKING);
    }

    @Override
    protected Component getDefaultName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    protected int getBurnDuration(ServerLevel level, ItemStack stack) {
        return (int) (super.getBurnDuration(level, stack) * ServerOptions.ovenFuelShare());
    }

    /**
     * 26.3: a smoking recipe takes a furnace's 200 ticks there (it was 100), and what makes the game's smoker quick is a
     * condition that names it and the blast furnace (minecraft:block/fast_cooking). This is not one of the two, so
     * what they get from it is given here: twice as fast. (Not by adding to the condition: that would halve the fuel
     * as well, which is {@code rooms.ovenFuelShare}'s.)
     */
    @Override
    protected float getSpeedMultiplier(ServerLevel level, ItemStack fuel) {
        return super.getSpeedMultiplier(level, fuel) * 2.0F;
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new SmokerMenu(id, inventory, this, this.dataAccess);
    }
}
