package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;

// 1.21.1: no render state on this line. What the later lines copy into one (design, paint, hover, tilt, mirrored)
// is read from the car as it is drawn.
public class HoverCarRenderer extends MobRenderer<HoverCarEntity, HoverCarModel> {

    private static ResourceLocation skin(String design, String paint) {
        return ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "textures/entity/hover_car/" + design + "_" + paint + ".png");
    }

    /** A design's five paints, and its glass. */
    private static final ResourceLocation[][] TEXTURES = HoverCarEntity.DESIGNS.stream()
            .map(design -> HoverCarEntity.PAINTS.stream().map(paint -> skin(design, paint)).toArray(ResourceLocation[]::new))
            .toArray(ResourceLocation[][]::new);
    private static final ResourceLocation[] GLASS = HoverCarEntity.DESIGNS.stream().map(design -> skin(design, "glass"))
            .toArray(ResourceLocation[]::new);

    /**
     * A body for each design, as drawn and mirrored ([0] the wheel on the right, [1] on the left): the one a car
     * is drawn with is picked as it is drawn.
     */
    private final HoverCarModel[][] bodies;

    public HoverCarRenderer(EntityRendererProvider.Context context) {
        super(context, new HoverCarModel(context.bakeLayer(HoverCarModel.DESIGNS.get(0).body())), 1.4F);
        bodies = java.util.stream.Stream.of(HoverCarModel.DESIGNS, HoverCarModel.MIRRORED)
                .map(hand -> hand.stream().map(design -> new HoverCarModel(context.bakeLayer(design.body())))
                        .toArray(HoverCarModel[]::new))
                .toArray(HoverCarModel[][]::new);
        addLayer(new Glass(this, java.util.stream.Stream.of(HoverCarModel.DESIGNS, HoverCarModel.MIRRORED)
                .map(hand -> hand.stream().map(design -> new HoverCarModel(context.bakeLayer(design.glass())))
                        .toArray(HoverCarModel[]::new))
                .toArray(HoverCarModel[][]::new)));
    }

    @Override
    public void render(HoverCarEntity car, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        model = bodies[car.wheelLeft() ? 1 : 0][car.design()];
        super.render(car, yaw, partialTick, pose, buffers, light);
    }

    /**
     * The windows, see-through, as a layer of their own: a see-through model is drawn after every solid one, so
     * whoever sits in the car is seen through the glass and not cut out by it.
     *
     * <p><b>1.21.1:</b> it is only noted down here, and drawn once every entity has been ({@link LateGlass}).</p>
     */
    private static class Glass extends RenderLayer<HoverCarEntity, HoverCarModel> {
        private final HoverCarModel[][] models;

        Glass(RenderLayerParent<HoverCarEntity, HoverCarModel> parent, HoverCarModel[][] models) {
            super(parent);
            this.models = models;
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, HoverCarEntity car, float limbSwing,
                float limbSwingAmount, float partialTick, float ageInTicks, float headYaw, float headPitch) {
            if (car.isInvisible())
                return;
            HoverCarModel glass = models[car.wheelLeft() ? 1 : 0][car.design()];
            LateGlass.add(glass, () -> {
            }, GLASS[car.design()], pose, buffers, light, LivingEntityRenderer.getOverlayCoords(car, 0.0F));
        }
    }

    /** Manned, it rides off the ground and pitches about its middle (HoverCarEntity, "hovering"). */
    @Override
    protected void setupRotations(HoverCarEntity car, PoseStack pose, float bob, float bodyRot, float partialTick, float scale) {
        super.setupRotations(car, pose, bob, bodyRot, partialTick, scale);
        float hover = car.hover(partialTick), tilt = car.tilt(partialTick);
        if (hover != 0 || tilt != 0) {
            // here the car's nose is toward -z and up is +y: a turn about +x lifts the nose, so a dip is a turn back
            pose.translate(0, hover + 0.6F, 0);
            pose.mulPose(com.mojang.math.Axis.XP.rotationDegrees(-tilt));
            pose.translate(0, -0.6F, 0);
        }
    }

    @Override
    public ResourceLocation getTextureLocation(HoverCarEntity car) {
        return TEXTURES[car.design()][car.paint()];
    }

    @Override
    protected float getFlipDegrees(HoverCarEntity car) {
        return 0.0F; // a machine does not keel over
    }
}
