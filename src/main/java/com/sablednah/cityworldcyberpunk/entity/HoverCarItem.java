package com.sablednah.cityworldcyberpunk.entity;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.TypedEntityData;

/**
 * A hover car in the hand: one item to each design (owner, 2026-12-04: "split the car recipes into 3 one for each
 * type. and dyes for changing colour"). It is a spawn egg whose entity data names the design, and the paint once
 * one has been chosen (a car and a dye on a crafting grid; one picked up keeps the paint it wore), so standing it
 * needs no code of its own. Its name and its picture follow the paint (the picture by the item's model file,
 * which chooses on this same data).
 */
public class HoverCarItem extends SpawnEggItem {

    public HoverCarItem(Item.Properties properties) {
        super(properties);
    }

    /** The properties of the item of one design: one to a slot, and the data that makes the car that design. */
    public static Item.Properties of(Item.Properties properties, EntityType<?> type, int design) {
        return properties.stacksTo(1).component(DataComponents.ENTITY_DATA, TypedEntityData.of(type, data(design, -1)));
    }

    /** The item of a car of this design in this paint. */
    public static ItemStack stack(int design, int paint) {
        ItemStack stack = new ItemStack(CyberEntities.HOVER_CAR_ITEMS.get(design).get());
        stack.set(DataComponents.ENTITY_DATA, TypedEntityData.of(CyberEntities.HOVER_CAR.get(), data(design, paint)));
        return stack;
    }

    // (the same two keys, spelt the same, as the recipes' results and the item models' cases: scripts/creatures.py)
    private static CompoundTag data(int design, int paint) {
        CompoundTag tag = new CompoundTag();
        tag.putString("Design", HoverCarEntity.DESIGNS.get(design));
        if (paint >= 0)
            tag.putString("Paint", HoverCarEntity.PAINTS.get(paint));
        return tag;
    }

    @Override
    public Component getName(ItemStack stack) {
        TypedEntityData<EntityType<?>> data = stack.get(DataComponents.ENTITY_DATA);
        String paint = data == null ? "" : data.getUnsafe().getStringOr("Paint", "");
        if (HoverCarEntity.PAINTS.contains(paint))
            return Component.translatable(getDescriptionId() + "." + paint);
        return super.getName(stack);
    }
}
