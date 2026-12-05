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

    // 26.x: the compiler numbers this game's lambdas the other way: the trigger is lambda$create$3 on 26.1 (read from
    // the game's bytecode: the one static lambda in AcquirePoi that loads the long 20), lambda$create$8 on 1.21.11
    @ModifyConstant(method = "lambda$create$3", constant = @Constant(longValue = 20L), require = 0)
    private static long cityworldCyberpunk$crowdPace(long ticks) {
        return ticks * Crowds.pace();
    }
}
