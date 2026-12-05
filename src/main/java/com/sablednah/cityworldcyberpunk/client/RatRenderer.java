package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

// 1.21.1: no render state on this line. Whether a rat is up on its hind legs or curled up asleep is read from the
// rat by its model as it is posed (RatModel.setupAnim).
public class RatRenderer extends MobRenderer<RatEntity, RatModel> {

    private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/rat.png");

    public RatRenderer(EntityRendererProvider.Context context) {
        super(context, new RatModel(context.bakeLayer(RatModel.LAYER)), 0.2F);
    }

    @Override
    public ResourceLocation getTextureLocation(RatEntity rat) {
        return TEXTURE;
    }
}
