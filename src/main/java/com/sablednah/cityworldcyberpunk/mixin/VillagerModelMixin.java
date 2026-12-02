package com.sablednah.cityworldcyberpunk.mixin;

import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import com.sablednah.cityworldcyberpunk.client.SeatedVillagers;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.npc.VillagerModel;
import net.minecraft.client.renderer.entity.state.VillagerRenderState;

/**
 * A villager in a hover car sits. The game has no sitting pose for a villager (one stands in a boat and in a
 * minecart), and a model's pose is set as it is drawn, so nothing short of the model itself can bend the legs:
 * owner, 2026-12-02, of a villager driving, "villagers dont sit ... head pokes out top". Legs forward as a rider's
 * are, and the robe's skirt left out, which would hang straight down through the seat and out under the car. Every
 * copy of the model is this class (the villager, and each layer of its clothes), so they all bend together.
 * Client only, and only for a villager {@link SeatedVillagers} has marked.
 */
@Mixin(VillagerModel.class)
public abstract class VillagerModelMixin {

    @Shadow
    @Final
    private ModelPart rightLeg;
    @Shadow
    @Final
    private ModelPart leftLeg;

    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/VillagerRenderState;)V", at = @At("TAIL"))
    private void cityworldCyberpunk$seated(VillagerRenderState state, CallbackInfo info) {
        boolean seated = Boolean.TRUE.equals(state.getRenderData(SeatedVillagers.SEATED));
        ModelPart body = ((VillagerModel) (Object) this).root().getChild("body");
        if (body.hasChild("jacket"))
            body.getChild("jacket").visible = !seated;
        if (!seated)
            return;
        rightLeg.xRot = -1.4137167F;
        rightLeg.yRot = 0.31415927F;
        leftLeg.xRot = -1.4137167F;
        leftLeg.yRot = -0.31415927F;
    }
}
