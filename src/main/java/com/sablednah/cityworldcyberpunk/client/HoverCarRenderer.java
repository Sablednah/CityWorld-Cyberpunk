package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.resources.Identifier;

public class HoverCarRenderer extends MobRenderer<HoverCarEntity, HoverCarRenderer.State, HoverCarModel> {

    public static class State extends LivingEntityRenderState {
        int paint;
    }

    private static final Identifier[] TEXTURES = HoverCarEntity.PAINTS.stream()
            .map(paint -> Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/hover_car_" + paint + ".png"))
            .toArray(Identifier[]::new);

    public HoverCarRenderer(EntityRendererProvider.Context context) {
        super(context, new HoverCarModel(context.bakeLayer(HoverCarModel.LAYER)), 1.0F);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(HoverCarEntity car, State state, float partialTick) {
        super.extractRenderState(car, state, partialTick);
        state.paint = car.paint();
    }

    @Override
    public Identifier getTextureLocation(State state) {
        return TEXTURES[state.paint];
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F; // a machine does not keel over
    }
}
