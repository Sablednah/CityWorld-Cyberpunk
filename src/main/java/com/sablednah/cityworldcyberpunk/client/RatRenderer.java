package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.resources.Identifier;

public class RatRenderer extends MobRenderer<RatEntity, RatRenderer.State, RatModel> {

    /** A rat as drawn: up on its hind legs, or curled up asleep, or neither. */
    public static class State extends LivingEntityRenderState {
        public boolean standing, curled;
    }

    private static final Identifier TEXTURE = Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/rat.png");

    public RatRenderer(EntityRendererProvider.Context context) {
        super(context, new RatModel(context.bakeLayer(RatModel.LAYER)), 0.2F);
    }

    @Override
    public Identifier getTextureLocation(State state) {
        return TEXTURE;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(RatEntity rat, State state, float partialTick) {
        super.extractRenderState(rat, state, partialTick);
        state.standing = rat.isStanding();
        state.curled = rat.isCurled();
    }
}
