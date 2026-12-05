package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.world.InteractionResult;

/**
 * 1.20.1: the later lines' answer to "a block used with an item in hand". This line has one {@code use} for a block,
 * with or without an item; the mod's blocks keep the later lines' two methods (useItemOn, useWithoutItem) and a
 * {@code use} of this line's that asks the first, then (in the main hand, as the later game does) the second.
 */
public enum ItemInteractionResult {
    SUCCESS, CONSUME, CONSUME_PARTIAL, PASS_TO_DEFAULT_BLOCK_INTERACTION, SKIP_DEFAULT_BLOCK_INTERACTION, FAIL;

    public static ItemInteractionResult sidedSuccess(boolean client) {
        return client ? SUCCESS : CONSUME;
    }

    public InteractionResult result() {
        return switch (this) {
        case SUCCESS -> InteractionResult.SUCCESS;
        case CONSUME -> InteractionResult.CONSUME;
        case CONSUME_PARTIAL -> InteractionResult.CONSUME_PARTIAL;
        case FAIL -> InteractionResult.FAIL;
        default -> InteractionResult.PASS;
        };
    }
}
