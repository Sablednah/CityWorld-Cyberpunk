package com.sablednah.cityworldcyberpunk.entity;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import com.sablednah.cityworldcyberpunk.platform.DeferredSpawnEggItem;

/**
 * A hover car in the hand: one item to each design (owner, 2026-12-04: "split the car recipes into 3 one for each
 * type. and dyes for changing colour"). It is a spawn egg whose entity data names the design, and the paint once
 * one has been chosen (a car and a dye on a crafting grid; one picked up keeps the paint it wore), so standing it
 * needs no code of its own. Its name and its picture follow the paint (the picture by the item's model file,
 * which chooses on this same data).
 *
 * <p><b>1.21.1:</b> its name follows the paint; its picture does not. An item's model cannot choose on a data
 * component on this line, so each design has one picture, its first paint's, whatever paint the item carries.</p>
 */
public class HoverCarItem extends DeferredSpawnEggItem {

    // 1.21.1: a spawn egg is an egg picture in two colours on this line, tinted by its item. These wear a picture
    // of their own, so both colours are white: no tint.
    public HoverCarItem(java.util.function.Supplier<? extends EntityType<? extends net.minecraft.world.entity.Mob>> type,
            Item.Properties properties) {
        super(type, 0xFFFFFF, 0xFFFFFF, properties);
    }

    /** The properties of the item of one design: one to a slot, and the data that makes the car that design. */
    public static Item.Properties of(Item.Properties properties, int design) {
        return properties.stacksTo(1).component(DataComponents.ENTITY_DATA, CustomData.of(data(design, -1)));
    }

    /** The item of a car of this design in this paint. */
    public static ItemStack stack(int design, int paint) {
        ItemStack stack = new ItemStack(CyberEntities.HOVER_CAR_ITEMS.get(design).get());
        stack.set(DataComponents.ENTITY_DATA, CustomData.of(data(design, paint)));
        return stack;
    }

    // (the same two keys, spelt the same, as the recipes' results and the item models' cases: scripts/creatures.py)
    private static CompoundTag data(int design, int paint) {
        CompoundTag tag = new CompoundTag();
        // (1.21.1: the entity's id is one of the data's own keys on this line; the type's id is known before the type is)
        tag.putString("id", CyberEntities.HOVER_CAR.getId().toString());
        tag.putString("Design", HoverCarEntity.DESIGNS.get(design));
        if (paint >= 0)
            tag.putString("Paint", HoverCarEntity.PAINTS.get(paint));
        return tag;
    }

    @Override
    public Component getName(ItemStack stack) {
        CustomData data = stack.get(DataComponents.ENTITY_DATA);
        String paint = data == null ? "" : data.copyTag().getString("Paint");
        if (HoverCarEntity.PAINTS.contains(paint))
            return Component.translatable(getDescriptionId() + "." + paint);
        return super.getName(stack);
    }
}
