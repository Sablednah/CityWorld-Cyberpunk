package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.core.RegistryAccess;
import net.minecraft.core.NonNullList;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

/**
 * A holographic plate and any block make that block's hologram (owner: "using up the plate but not the item").
 * The block comes back out of the grid; the hologram is its own item, so it stands in for the block in no recipe.
 */
public class HologramRecipe extends CustomRecipe {

    public HologramRecipe(net.minecraft.resources.ResourceLocation id, CraftingBookCategory category) {
        super(id, category);
    }

    /** The slot holding the block to copy, or -1 unless the grid is exactly one plate and one block. */
    private static int blockSlot(CraftingContainer input) {
        int plates = 0, block = -1;
        for (int i = 0; i < input.getContainerSize(); i++) {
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
    public boolean matches(CraftingContainer input, Level level) {
        return blockSlot(input) >= 0;
    }

    @Override
    public ItemStack assemble(CraftingContainer input, RegistryAccess registries) {
        int slot = blockSlot(input);
        if (slot < 0)
            return ItemStack.EMPTY;
        ItemStack out = new ItemStack(HoloBlocks.HOLOGRAM_ITEM.get());
        HoloBlocks.show(out, ((BlockItem) input.getItem(slot).getItem()).getBlock().defaultBlockState());
        return out;
    }

    @Override
    public NonNullList<ItemStack> getRemainingItems(CraftingContainer input) {
        NonNullList<ItemStack> left = NonNullList.withSize(input.getContainerSize(), ItemStack.EMPTY);
        int slot = blockSlot(input);
        if (slot >= 0)
            left.set(slot, input.getItem(slot).copyWithCount(1));
        return left;
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return width * height >= 2; // 1.21.1 and 1.20.1: asked of every recipe on these lines (a plate and a block)
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return HoloBlocks.RECIPE.get();
    }
}
