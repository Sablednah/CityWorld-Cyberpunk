package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** A hologram in the hand: named for the block it shows ("Holographic Stone Bricks"). */
public class HologramItem extends BlockItem {

    public HologramItem(Block block, Item.Properties properties) {
        super(block, properties);
    }

    @Override
    public Component getName(ItemStack stack) {
        BlockState shown = stack.get(HoloBlocks.SHOWN.get());
        return shown == null ? super.getName(stack)
                : Component.translatable("block.cityworld_cyberpunk.hologram.of", shown.getBlock().getName());
    }
}
