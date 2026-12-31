package com.sablednah.cityworldcyberpunk.mixin.client;

import java.lang.reflect.Type;
import java.util.List;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.sablednah.cityworldcyberpunk.client.TurnedModel;
import com.sablednah.cityworldcyberpunk.platform.client.BlockLayers;

import net.minecraft.client.renderer.block.model.BlockElement;
import net.minecraft.client.renderer.block.model.BlockModel;

/** The game's reader of models, asked for the boxes only the mod's own models have (client/TurnedModel). */
@Mixin(BlockModel.Deserializer.class)
abstract class BlockModelReaderMixin {

    @ModifyReturnValue(method = "getElements", at = @At("RETURN"))
    private List<BlockElement> cyberpunk$boxes(List<BlockElement> read, JsonDeserializationContext context, JsonObject model) {
        return TurnedModel.read(model, context, read);
    }

    /** A block drawn as several models together (platform/client/BlockLayers). */
    @ModifyReturnValue(method = "deserialize(Lcom/google/gson/JsonElement;Ljava/lang/reflect/Type;Lcom/google/gson/JsonDeserializationContext;)Lnet/minecraft/client/renderer/block/model/BlockModel;", at = @At("RETURN"))
    private BlockModel cyberpunk$several(BlockModel read, JsonElement model, Type type, JsonDeserializationContext context) {
        return BlockLayers.several(read, model.getAsJsonObject());
    }
}
