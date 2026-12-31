package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.sablednah.cityworldcyberpunk.platform.WetBed;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.MushroomBlock;
import net.minecraft.world.level.block.PitcherCropBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Whatever grows up out of soil stands on the hydroponic bed. (1.20.1: the bed is soil and no more. What a plant asks of the light it asks
 * still, as with Forge on this line: these three ask the soil in {@code canSurvive}, and every other plant by way of the first.)
 */
@Mixin({ BushBlock.class, MushroomBlock.class, PitcherCropBlock.class })
abstract class PlantsMixin {

    // (each asks it of itself, and a name without the class it is asked of is not carried over into the shipped jar)
    @ModifyExpressionValue(method = "canSurvive", at = {
            @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/BushBlock;mayPlaceOn(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/BlockGetter;Lnet/minecraft/core/BlockPos;)Z"),
            @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/MushroomBlock;mayPlaceOn(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/BlockGetter;Lnet/minecraft/core/BlockPos;)Z"),
            @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/PitcherCropBlock;mayPlaceOn(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/BlockGetter;Lnet/minecraft/core/BlockPos;)Z") })
    private boolean cyberpunk$bed(boolean soil, BlockState plant, LevelReader level, BlockPos pos) {
        return soil || WetBed.under(plant, level, pos);
    }
}
