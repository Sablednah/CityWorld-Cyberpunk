package com.sablednah.cityworldcyberpunk.client;

import java.util.ArrayList;
import java.util.List;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.QuadInstance;
import com.sablednah.cityworldcyberpunk.block.HologramBlock;
import com.sablednah.cityworldcyberpunk.block.HologramBlockEntity;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Draws a hologram: the model of the block it shows, see-through, blue and lit from within. It breathes slowly and
 * now and then jumps a hair sideways for a few ticks; with "Steady lights" on it does neither. A face against
 * another hologram is not drawn, so a statue of them is one shape and not a stack of glass boxes.
 */
public class HologramRenderer implements BlockEntityRenderer<HologramBlockEntity, HologramRenderer.State> {

    public static class State extends BlockEntityRenderState {
        final List<BakedQuad> quads = new ArrayList<>();
        long ticks, seed;
        /** The scan-line sprite laid over every face: its corners in the block atlas. */
        float u0, u1, v0, v1;
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(HologramBlockEntity hologram, State state, float partialTick, Vec3 camera,
            ModelFeatureRenderer.CrumblingOverlay crumbling) {
        BlockEntityRenderState.extractBase(hologram, state, crumbling);
        state.quads.clear();
        BlockState shown = hologram.shown();
        BlockPos pos = hologram.getBlockPos();
        var level = hologram.getLevel();
        state.ticks = level == null || ClientOptions.steady() ? -1 : level.getGameTime();
        state.seed = pos.asLong();
        // 26.x: block models are asked of the model manager's set, a model hands its parts to a list, and a quad's
        // sprite is in its material
        var models = Minecraft.getInstance().getModelManager().getBlockStateModelSet();
        var model = models.get(shown);
        // the hologram block's own (never drawn) model carries the scan-line texture
        List<BlockStateModelPart> parts = new ArrayList<>();
        models.get(hologram.getBlockState()).collectParts(RandomSource.create(42L), parts);
        for (BlockStateModelPart part : parts) {
            List<BakedQuad> own = part.getQuads(Direction.UP);
            if (!own.isEmpty()) {
                var sprite = own.get(0).materialInfo().sprite();
                state.u0 = sprite.getU0();
                state.u1 = sprite.getU1();
                state.v0 = sprite.getV0();
                state.v1 = sprite.getV1();
            }
        }
        parts.clear();
        model.collectParts(RandomSource.create(42L), parts);
        for (BlockStateModelPart part : parts) {
            for (Direction side : Direction.values())
                if (level == null || !(level.getBlockState(pos.relative(side)).getBlock() instanceof HologramBlock))
                    state.quads.addAll(part.getQuads(side));
            state.quads.addAll(part.getQuads(null));
        }
    }

    @Override
    public void submit(State state, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera) {
        if (state.quads.isEmpty())
            return;
        float alpha = 0.5F, shift = 0;
        if (state.ticks >= 0) {
            // a slow breath (six seconds), and a glitch: three ticks in every eight seconds or so, each hologram
            // at its own moment, a sixteenth of a block sideways and dimmer
            long own = Math.floorMod(state.seed * 31, 160);
            alpha = 0.5F + 0.08F * Mth.sin((state.ticks + own) * (Mth.TWO_PI / 120F));
            if (Math.floorMod(state.ticks + own, 160) < 3) {
                shift = 1F / 16F;
                alpha *= 0.6F;
            }
        }
        float a = alpha, dx = shift;
        pose.pushPose();
        pose.translate(dx, 0, 0);
        collector.submitCustomGeometry(pose, RenderTypes.entityTranslucentEmissive(TextureAtlas.LOCATION_BLOCKS), (p, vc) -> {
            // the block's own picture, see-through and only a little cooled: its colours are still its own
            QuadInstance tint = new QuadInstance(); // 26.x: putBulkData's colour, light and overlay, as one object
            tint.setColor(net.minecraft.util.ARGB.colorFromFloat(a * 0.9F, 0.8F, 0.94F, 1.0F));
            tint.setLightCoords(0xF000F0);
            tint.setOverlayCoords(OverlayTexture.NO_OVERLAY);
            for (BakedQuad quad : state.quads)
                vc.putBakedQuad(p, quad, tint);
            // and over it the light itself: bright scan lines that run level through every block of the thing,
            // laid on each face by where it is, so a statue's lines do not break at its blocks' edges
            if (state.u1 > state.u0)
                for (BakedQuad quad : state.quads) {
                    Direction side = quad.direction();
                    for (int k = 0; k < 4; k++) {
                        var at = quad.position(k);
                        float across = side.getAxis() == Direction.Axis.X ? at.z() : at.x();
                        float down = side.getAxis() == Direction.Axis.Y ? at.z() : 1 - at.y();
                        vc.addVertex(p, at.x(), at.y(), at.z()).setColor(0.8F, 0.95F, 1.0F, a)
                                .setUv(Mth.lerp(Mth.clamp(across, 0, 1), state.u0, state.u1),
                                        Mth.lerp(Mth.clamp(down, 0, 1), state.v0, state.v1))
                                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(0xF000F0)
                                .setNormal(p, side.getStepX(), side.getStepY(), side.getStepZ());
                    }
                }
        });
        pose.popPose();
    }
}
