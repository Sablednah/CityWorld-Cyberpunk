package com.sablednah.cityworldcyberpunk.block;

import com.sablednah.cityworldcyberpunk.HoloBlocks;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

/**
 * A spool of cable, for a player to do what the city does: use it on a cable bracket (or a festoon bracket), then
 * on another of the same kind within reach, and a cable hangs between them. Each bracket keeps its own wires, so a
 * second and a third from the same one make a bundle. Sneak and use the spool on a bracket to cut its wires.
 */
public class CableSpoolItem extends Item {

    /** The longest cable a spool will run, in blocks: a street and a bit. */
    public static final int REACH = 32;

    public CableSpoolItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        if (!(level.getBlockEntity(pos) instanceof CableBlockEntity here))
            return InteractionResult.PASS;
        if (level.isClientSide())
            return InteractionResult.sidedSuccess(level.isClientSide());
        Player player = context.getPlayer();
        ItemStack stack = context.getItemInHand();
        if (context.isSecondaryUseActive()) {
            here.clearSpans();
            stack.remove(HoloBlocks.CABLE_START.get());
            say(player, "cut");
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        BlockPos start = stack.get(HoloBlocks.CABLE_START.get());
        if (start == null || start.equals(pos)) {
            stack.set(HoloBlocks.CABLE_START.get(), pos.immutable());
            say(player, "started");
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        stack.remove(HoloBlocks.CABLE_START.get());
        if (!level.isLoaded(start) || !(level.getBlockEntity(start) instanceof CableBlockEntity from)
                || !level.getBlockState(start).is(level.getBlockState(pos).getBlock())) {
            say(player, "lost");
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if (start.distManhattan(pos) > REACH * 2 || !start.closerThan(pos, REACH)) {
            say(player, "too_far");
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        from.addSpan(pos.getX() - start.getX(), pos.getY() - start.getY(), pos.getZ() - start.getZ());
        if (player == null || !player.hasInfiniteMaterials())
            stack.shrink(1);
        say(player, "hung");
        return InteractionResult.sidedSuccess(level.isClientSide());
    }

    private static void say(Player player, String what) {
        if (player != null)
            player.displayClientMessage(Component.translatable("item.cityworld_cyberpunk.cable_spool." + what), true);
    }
}
