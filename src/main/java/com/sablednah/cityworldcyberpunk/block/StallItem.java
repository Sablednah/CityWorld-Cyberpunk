package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** A market stall of a colour other than the block's own item's: it places the one block with its colour set. */
public class StallItem extends BlockItem {

    private final StallBlock.Colour colour;

    public StallItem(Block block, Item.Properties properties, StallBlock.Colour colour) {
        super(block, properties);
        this.colour = colour;
    }

    @Override
    protected BlockState getPlacementState(BlockPlaceContext context) {
        BlockState state = super.getPlacementState(context);
        return state == null ? null : state.setValue(StallBlock.COLOUR, colour);
    }

    @Override
    public void registerBlocks(Map<Block, Item> blockToItem, Item item) {
        // the block's item is the red stall's: these are not what "the item of this block" means
    }
}
