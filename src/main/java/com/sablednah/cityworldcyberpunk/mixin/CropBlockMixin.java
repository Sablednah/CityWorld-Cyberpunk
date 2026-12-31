package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.sablednah.cityworldcyberpunk.block.WetRootsBlock;

import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;

/** How fast a crop grows over the hydroponic bed: as over farmland, wet while the bed holds water. */
@Mixin(CropBlock.class)
abstract class CropBlockMixin {

    @WrapOperation(method = "getGrowthSpeed", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;is(Lnet/minecraft/tags/TagKey;)Z"))
    private static boolean cyberpunk$bed(BlockState soil, TagKey<Block> asked, Operation<Boolean> is) {
        return is.call(soil, asked) || asked == BlockTags.GROWS_CROPS && soil.getBlock() instanceof WetRootsBlock;
    }

    /** (The one value it asks of the soil: how wet it is.) */
    @WrapOperation(method = "getGrowthSpeed", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/block/state/BlockState;getValueOrElse(Lnet/minecraft/world/level/block/state/properties/Property;Ljava/lang/Comparable;)Ljava/lang/Comparable;"))
    private static Comparable<?> cyberpunk$water(BlockState soil, Property<?> asked, Comparable<?> unasked, Operation<Comparable<?>> value) {
        return soil.getBlock() instanceof WetRootsBlock ? (Integer) (soil.getValue(WetRootsBlock.WATERLOGGED) ? 7 : 0) : value.call(soil, asked, unasked);
    }
}
