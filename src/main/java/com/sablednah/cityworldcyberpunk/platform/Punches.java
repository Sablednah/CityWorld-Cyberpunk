package com.sablednah.cityworldcyberpunk.platform;

import net.fabricmc.fabric.api.event.player.AttackBlockCallback;
import net.minecraft.world.InteractionResult;

/** Tells {@link MinecraftForge#EVENT_BUS} of each block punched. */
public final class Punches {

    /** The game's own wait between two blocks broken in creative mode, in ticks. */
    private static final int WAIT = 5;

    private static int last;

    private Punches() {
    }

    public static void register() {
        AttackBlockCallback.EVENT.register((player, level, hand, pos, side) -> {
            if (!MinecraftForge.EVENT_BUS.post(new PlayerInteractEvent.LeftClickBlock(player, pos)).isCanceled())
                return InteractionResult.PASS;
            // called off: the player's arm swings, and the server is told and calls it off too. A button held down asks again
            // every tick, and in creative mode, where the game waits between two blocks, that wait would be skipped
            if (level.isClientSide() && player.getAbilities().instabuild) {
                if (player.tickCount >= last && player.tickCount - last < WAIT)
                    return InteractionResult.FAIL;
                last = player.tickCount;
            }
            return InteractionResult.SUCCESS;
        });
    }
}
