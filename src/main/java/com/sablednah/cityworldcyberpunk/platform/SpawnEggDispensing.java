package com.sablednah.cityworldcyberpunk.platform;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.core.BlockSource;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.dispenser.DefaultDispenseItemBehavior;
import net.minecraft.world.entity.MobSpawnType;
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

    /** For every egg of the mod's: Forge does it for each of its own kind of egg on this line. */
    public static void registerAll(String mod) {
        SpawnEggDispensing hatching = new SpawnEggDispensing();
        for (var one : BuiltInRegistries.ITEM.entrySet())
            if (one.getKey().location().getNamespace().equals(mod) && one.getValue() instanceof SpawnEggItem egg)
                DispenserBlock.registerBehavior(egg, hatching);
    }

    @Override
    public ItemStack execute(BlockSource source, ItemStack stack) {
        Direction direction = source.getBlockState().getValue(DispenserBlock.FACING);
        var type = ((SpawnEggItem) stack.getItem()).getType(stack.getTag());
        if (type == null)
            return stack;
        try {
            type.spawn(source.getLevel(), stack, null, source.getPos().relative(direction), MobSpawnType.DISPENSER,
                    direction != Direction.UP, false);
        } catch (Exception e) {
            CyberpunkMod.LOGGER.error("Error while dispensing spawn egg from dispenser at {}", source.getPos(), e);
            return ItemStack.EMPTY;
        }
        stack.shrink(1);
        source.getLevel().gameEvent(null, GameEvent.ENTITY_PLACE, source.getPos());
        return stack;
    }
}
