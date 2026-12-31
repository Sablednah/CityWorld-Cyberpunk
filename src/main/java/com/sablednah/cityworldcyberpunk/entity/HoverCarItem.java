package com.sablednah.cityworldcyberpunk.entity;

import com.sablednah.cityworldcyberpunk.CyberEntities;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import com.sablednah.cityworldcyberpunk.platform.ForgeSpawnEggItem;

/**
 * A hover car in the hand: one item to each design (owner, 2026-12-04: "split the car recipes into 3 one for each
 * type. and dyes for changing colour"). It is a spawn egg whose entity data names the design, and the paint once
 * one has been chosen (a car and a dye on a crafting grid; one picked up keeps the paint it wore), so standing it
 * needs no code of its own. Its name and its picture follow the paint (the picture by the item's model file,
 * which chooses on this same data).
 *
 * <p><b>1.21.1:</b> its name follows the paint; its picture does not. An item's model cannot choose on a data
 * component on this line, so each design has one picture, its first paint's, whatever paint the item carries.</p>
 *
 * <p><b>1.20.1:</b> no data components: the car's data is the item's {@code EntityTag} (as a spawn egg's always was
 * on this line), and the design is also the item's own ({@link #design}), so an item made without the tag (the
 * creative tab's, a /give) still stands a car of its design.</p>
 */
public class HoverCarItem extends ForgeSpawnEggItem {

    // 1.21.1: a spawn egg is an egg picture in two colours on this line, tinted by its item. These wear a picture
    // of their own, so both colours are white: no tint.
    public HoverCarItem(java.util.function.Supplier<? extends EntityType<? extends net.minecraft.world.entity.Mob>> type,
            Item.Properties properties) {
        this(type, properties, 0);
    }

    private final int design;

    public HoverCarItem(java.util.function.Supplier<? extends EntityType<? extends net.minecraft.world.entity.Mob>> type,
            Item.Properties properties, int design) {
        super(type, 0xFFFFFF, 0xFFFFFF, properties.stacksTo(1));
        this.design = design;
    }

    /** 1.20.1: the properties of the item of one design (the design itself is the item's: see the constructor). */
    public static Item.Properties of(Item.Properties properties, int design) {
        return properties.stacksTo(1);
    }

    @Override
    public ItemStack getDefaultInstance() {
        ItemStack stack = super.getDefaultInstance();
        stack.getOrCreateTag().put("EntityTag", data(design, -1));
        return stack;
    }

    /** The car's data on this stack, with the item's design written in where the stack has none. */
    private CompoundTag ensure(ItemStack stack) {
        CompoundTag data = stack.getOrCreateTagElement("EntityTag");
        if (!data.contains("Design"))
            data.merge(data(design, -1));
        return data;
    }

    @Override
    public net.minecraft.world.InteractionResult useOn(net.minecraft.world.item.context.UseOnContext context) {
        ensure(context.getItemInHand());
        return super.useOn(context);
    }

    @Override
    public net.minecraft.world.InteractionResultHolder<ItemStack> use(net.minecraft.world.level.Level level,
            net.minecraft.world.entity.player.Player player, net.minecraft.world.InteractionHand hand) {
        ensure(player.getItemInHand(hand));
        return super.use(level, player, hand);
    }

    /** The item of a car of this design in this paint. */
    public static ItemStack stack(int design, int paint) {
        ItemStack stack = new ItemStack(CyberEntities.HOVER_CAR_ITEMS.get(design).get());
        stack.getOrCreateTag().put("EntityTag", data(design, paint));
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
        CompoundTag data = stack.getTagElement("EntityTag");
        String paint = data == null ? "" : data.getString("Paint");
        if (HoverCarEntity.PAINTS.contains(paint))
            return Component.translatable(getDescriptionId() + "." + paint);
        return super.getName(stack);
    }
}
