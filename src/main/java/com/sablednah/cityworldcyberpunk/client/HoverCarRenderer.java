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
        int design, paint;
        float hover, tilt;
    }

    private static Identifier skin(String design, String paint) {
        return Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/hover_car/" + design + "_" + paint + ".png");
    }

    /** A design's five paints, and its glass. */
    private static final Identifier[][] TEXTURES = HoverCarEntity.DESIGNS.stream()
            .map(design -> HoverCarEntity.PAINTS.stream().map(paint -> skin(design, paint)).toArray(Identifier[]::new))
            .toArray(Identifier[][]::new);
    private static final Identifier[] GLASS = HoverCarEntity.DESIGNS.stream().map(design -> skin(design, "glass"))
            .toArray(Identifier[]::new);

    /** A body for each design: the one a car is drawn with is picked as it is drawn. */
    private final HoverCarModel[] bodies;

    public HoverCarRenderer(EntityRendererProvider.Context context) {
        super(context, new HoverCarModel(context.bakeLayer(HoverCarModel.DESIGNS.get(0).body())), 1.4F);
        bodies = HoverCarModel.DESIGNS.stream().map(design -> new HoverCarModel(context.bakeLayer(design.body())))
                .toArray(HoverCarModel[]::new);
        addLayer(new Glass(this, HoverCarModel.DESIGNS.stream().map(design -> new HoverCarModel(context.bakeLayer(design.glass())))
                .toArray(HoverCarModel[]::new)));
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector,
            net.minecraft.client.renderer.state.CameraRenderState camera) {
        model = bodies[state.design];
        super.submit(state, pose, collector, camera);
    }

    /**
     * The windows, see-through, as a layer of their own: a see-through model is drawn after every solid one, so
     * whoever sits in the car is seen through the glass and not cut out by it.
     */
    private static class Glass extends RenderLayer<State, HoverCarModel> {
        private final HoverCarModel[] models;

        Glass(RenderLayerParent<State, HoverCarModel> parent, HoverCarModel[] models) {
            super(parent);
            this.models = models;
        }

        @Override
        public void submit(PoseStack pose, SubmitNodeCollector collector, int light, State state, float yRot, float xRot) {
            if (state.isInvisible)
                return;
            collector.order(1).submitModel(models[state.design], state, pose, RenderTypes.entityTranslucent(GLASS[state.design]), light,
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
        state.design = car.design();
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
        return TEXTURES[state.design][state.paint];
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F; // a machine does not keel over
    }
}
