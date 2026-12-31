package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import com.sablednah.cityworldcyberpunk.platform.WetBed;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.MushroomBlock;
import net.minecraft.world.level.block.PitcherCropBlock;
import net.minecraft.world.level.block.SmallDripleafBlock;
import net.minecraft.world.level.block.VegetationBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Whatever grows up out of soil stands on the hydroponic bed, in the dark too: each class here has a say of its own. */
@Mixin({ VegetationBlock.class, CropBlock.class, MushroomBlock.class, PitcherCropBlock.class, SmallDripleafBlock.class })
abstract class PlantsMixin {

    @Inject(method = "canSurvive", at = @At("HEAD"), cancellable = true)
    private void cyberpunk$bed(BlockState plant, LevelReader level, BlockPos pos, CallbackInfoReturnable<Boolean> info) {
        if (WetBed.under(plant, level, pos))
            info.setReturnValue(true);
    }
}
