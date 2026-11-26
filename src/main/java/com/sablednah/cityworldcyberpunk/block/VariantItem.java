package com.sablednah.cityworldcyberpunk.block;

import java.util.Map;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;

/**
 * An item for one value of a block's property: a kiosk's trade, a truck's livery. It places the one block with that
 * value set; it is not "the item of the block", which is the plain one's.
 */
public class VariantItem<T extends Comparable<T>> extends BlockItem {

    private final Property<T> property;
    private final T value;

    public VariantItem(Block block, Item.Properties properties, Property<T> property, T value) {
        super(block, properties);
        this.property = property;
        this.value = value;
    }

    @Override
    protected BlockState getPlacementState(BlockPlaceContext context) {
        BlockState state = super.getPlacementState(context);
        return state == null ? null : state.setValue(property, value);
    }

    @Override
    public void registerBlocks(Map<Block, Item> blockToItem, Item item) {
    }
}
