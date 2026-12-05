package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.NonNullList;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

/**
 * A holographic plate and any block make that block's hologram (owner: "using up the plate but not the item").
 * The block comes back out of the grid; the hologram is its own item, so it stands in for the block in no recipe.
 */
public class HologramRecipe extends CustomRecipe {

    // 26.x: a special recipe has no book category of its own any more (CustomRecipe answers MISC), and its
    // serializer is a pair of codecs: this recipe has no fields, so both are the one instance.
    public static final HologramRecipe INSTANCE = new HologramRecipe();
    public static final MapCodec<HologramRecipe> MAP_CODEC = MapCodec.unit(INSTANCE);
    public static final StreamCodec<RegistryFriendlyByteBuf, HologramRecipe> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    private HologramRecipe() {
    }

    /** The slot holding the block to copy, or -1 unless the grid is exactly one plate and one block. */
    private static int blockSlot(CraftingInput input) {
        int plates = 0, block = -1;
        for (int i = 0; i < input.size(); i++) {
            ItemStack stack = input.getItem(i);
            if (stack.isEmpty())
                continue;
            if (stack.is(HoloBlocks.PLATE.get()))
                plates++;
            else if (stack.getItem() instanceof BlockItem item && !(item.getBlock() instanceof HologramBlock) && block < 0)
                block = i;
            else
                return -1;
        }
        return plates == 1 ? block : -1;
    }

    @Override
    public boolean matches(CraftingInput input, Level level) {
        return blockSlot(input) >= 0;
    }

    @Override
    public ItemStack assemble(CraftingInput input) {
        int slot = blockSlot(input);
        if (slot < 0)
            return ItemStack.EMPTY;
        ItemStack out = new ItemStack(HoloBlocks.HOLOGRAM_ITEM.get());
        out.set(HoloBlocks.SHOWN.get(), ((BlockItem) input.getItem(slot).getItem()).getBlock().defaultBlockState());
        return out;
    }

    @Override
    public NonNullList<ItemStack> getRemainingItems(CraftingInput input) {
        NonNullList<ItemStack> left = NonNullList.withSize(input.size(), ItemStack.EMPTY);
        int slot = blockSlot(input);
        if (slot >= 0)
            left.set(slot, input.getItem(slot).copyWithCount(1));
        return left;
    }

    @Override
    public RecipeSerializer<? extends CustomRecipe> getSerializer() {
        return HoloBlocks.RECIPE.get();
    }
}
