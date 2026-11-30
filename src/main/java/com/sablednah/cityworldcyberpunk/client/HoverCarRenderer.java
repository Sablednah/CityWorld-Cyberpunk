package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;

public class HoverCarRenderer extends MobRenderer<HoverCarEntity, HoverCarRenderer.State, HoverCarModel> {

    public static class State extends LivingEntityRenderState {
        int paint;
        float hover, tilt;
    }

    private static final Identifier[] TEXTURES = HoverCarEntity.PAINTS.stream()
            .map(paint -> Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/hover_car_" + paint + ".png"))
            .toArray(Identifier[]::new);
    private static final Identifier GLASS = Identifier.fromNamespaceAndPath(CyberpunkMod.MODID,
            "textures/entity/hover_car_glass.png");

    public HoverCarRenderer(EntityRendererProvider.Context context) {
        super(context, new HoverCarModel(context.bakeLayer(HoverCarModel.LAYER)), 1.4F);
        addLayer(new Glass(this, new HoverCarModel(context.bakeLayer(HoverCarModel.GLASS))));
    }

    /**
     * The windows, see-through, as a layer of their own: a see-through model is drawn after every solid one, so
     * whoever sits in the car is seen through the glass and not cut out by it.
     */
    private static class Glass extends RenderLayer<State, HoverCarModel> {
        private final HoverCarModel model;

        Glass(RenderLayerParent<State, HoverCarModel> parent, HoverCarModel model) {
            super(parent);
            this.model = model;
        }

        @Override
        public void submit(PoseStack pose, SubmitNodeCollector collector, int light, State state, float yRot, float xRot) {
            if (state.isInvisible)
                return;
            collector.order(1).submitModel(model, state, pose, RenderTypes.entityTranslucent(GLASS), light,
                    LivingEntityRenderer.getOverlayCoords(state, 0.0F), -1, null, state.outlineColor, null);
        }
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(HoverCarEntity car, State state, float partialTick) {
        super.extractRenderState(car, state, partialTick);
        state.paint = car.paint();
        state.hover = car.hover(partialTick);
        state.tilt = car.tilt(partialTick);
    }

    /** Manned, it rides off the ground and pitches about its middle (HoverCarEntity, "hovering"). */
    @Override
    protected void setupRotations(State state, PoseStack pose, float bodyRot, float scale) {
        super.setupRotations(state, pose, bodyRot, scale);
        if (state.hover == 0 && state.tilt == 0)
            return;
        // here the car's nose is toward -z and up is +y: a turn about +x lifts the nose, so a dip is a turn back
        pose.translate(0, state.hover + 0.6F, 0);
        pose.mulPose(com.mojang.math.Axis.XP.rotationDegrees(-state.tilt));
        pose.translate(0, -0.6F, 0);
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
