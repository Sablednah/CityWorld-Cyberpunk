package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.dispenser.BlockSource;
import net.minecraft.core.dispenser.DefaultDispenseItemBehavior;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.level.block.DispenserBlock;
import net.minecraft.world.level.gameevent.GameEvent;

/**
 * What a dispenser does with an item that is a spawn egg by its kind (the rat's egg, the hover car): it puts the thing down before
 * itself. The game says so only for the eggs there are when it starts, before any mod's; this is its own behaviour again.
 */
public final class SpawnEggDispensing extends DefaultDispenseItemBehavior {

    private SpawnEggDispensing() {
    }

    /**
     * For a mod's eggs, as the game does it for its own: it keeps ONE egg to a kind of creature, the last made. So of the
     * three hover cars the outrider is set down and the other two drop out as things, here as on NeoForge.
     */
    public static void registerAll(String mod) {
        SpawnEggDispensing hatching = new SpawnEggDispensing();
        for (SpawnEggItem egg : SpawnEggItem.eggs())
            if (BuiltInRegistries.ITEM.getKey(egg).getNamespace().equals(mod))
                DispenserBlock.registerBehavior(egg, hatching);
    }

    @Override
    public ItemStack execute(BlockSource source, ItemStack stack) {
        Direction direction = source.state().getValue(DispenserBlock.FACING);
        var type = ((SpawnEggItem) stack.getItem()).getType(stack);
        if (type == null)
            return stack;
        try {
            type.spawn(source.level(), stack, null, source.pos().relative(direction), EntitySpawnReason.DISPENSER,
                    direction != Direction.UP, false);
        } catch (Exception e) {
            CyberpunkMod.LOGGER.error("Error while dispensing spawn egg from dispenser at {}", source.pos(), e);
            return ItemStack.EMPTY;
        }
        stack.shrink(1);
        source.level().gameEvent(null, GameEvent.ENTITY_PLACE, source.pos());
        return stack;
    }
}
