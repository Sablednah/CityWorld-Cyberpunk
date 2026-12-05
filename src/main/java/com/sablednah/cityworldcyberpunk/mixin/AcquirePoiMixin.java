package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

import com.sablednah.cityworldcyberpunk.Crowds;

import net.minecraft.world.entity.ai.behavior.AcquirePoi;

/**
 * The wait between a villager's looks for a bed, a job or a meeting place, made longer in a crowd (Crowds). The
 * game's is twenty ticks and up to twenty more; the twenty is what this changes, in the one place it is written:
 * the behaviour's trigger, which is a lambda and so has only the name the compiler gave it. Should a later game
 * name it otherwise this does nothing, and says nothing: it is asked for, not required.
 */
@Mixin(AcquirePoi.class)
public abstract class AcquirePoiMixin {

    // 1.21.1: the trigger is lambda$create$6 on this line (so the game's own names for 1.21.1 have it, and so the
    // compiled class reads: the one lambda of the eleven that holds the twenty)
    @ModifyConstant(method = "lambda$create$6", constant = @Constant(longValue = 20L), require = 0)
    private static long cityworldCyberpunk$crowdPace(long ticks) {
        return ticks * Crowds.pace();
    }
}
