package com.sablednah.cityworldcyberpunk.client;

import java.util.ArrayList;
import java.util.List;

import com.mojang.blaze3d.vertex.PoseStack;
import com.sablednah.cityworldcyberpunk.block.HologramBlock;
import com.sablednah.cityworldcyberpunk.block.HologramBlockEntity;

import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.model.data.ModelData;

/**
 * Draws a hologram: the model of the block it shows, see-through, blue and lit from within. It breathes slowly and
 * now and then jumps a hair sideways for a few ticks; with "Steady lights" on it does neither. A face against
 * another hologram is not drawn, so a statue of them is one shape and not a stack of glass boxes.
 */
public class HologramRenderer implements BlockEntityRenderer<HologramBlockEntity> {

    // 1.21.1: no render states on this line; the renderer keeps one of its own, filled and drawn from at once
    // (see BillboardRenderer)
    public static class State {
        final List<BakedQuad> quads = new ArrayList<>();
        long ticks, seed;
        /** The scan-line sprite laid over every face: its corners in the block atlas. */
        float u0, u1, v0, v1;
    }

    private final State state = new State();

    @Override
    public void render(HologramBlockEntity hologram, float partialTick, PoseStack pose, MultiBufferSource buffers, int light,
            int overlay) {
        extractRenderState(hologram, state);
        submit(state, pose, buffers);
    }

    private void extractRenderState(HologramBlockEntity hologram, State state) {
        state.quads.clear();
        BlockState shown = hologram.shown();
        BlockPos pos = hologram.getBlockPos();
        var level = hologram.getLevel();
        state.ticks = level == null || ClientOptions.steady() ? -1 : level.getGameTime();
        state.seed = pos.asLong();
        var model = Minecraft.getInstance().getBlockRenderer().getBlockModel(shown);
        // the hologram block's own (never drawn) model carries the scan-line texture
        // (1.21.1: a model is asked for its quads side by side on this line, each time with the same dice, so a
        // model that picks among several picks the same one for every side)
        {
            List<BakedQuad> own = Minecraft.getInstance().getBlockRenderer().getBlockModel(hologram.getBlockState())
                    .getQuads(hologram.getBlockState(), Direction.UP, RandomSource.create(42L), ModelData.EMPTY, null);
            if (!own.isEmpty()) {
                var sprite = own.get(0).getSprite();
                state.u0 = sprite.getU0();
                state.u1 = sprite.getU1();
                state.v0 = sprite.getV0();
                state.v1 = sprite.getV1();
            }
        }
        for (Direction side : Direction.values())
            if (level == null || !(level.getBlockState(pos.relative(side)).getBlock() instanceof HologramBlock))
                state.quads.addAll(model.getQuads(shown, side, RandomSource.create(42L), ModelData.EMPTY, null));
        state.quads.addAll(model.getQuads(shown, null, RandomSource.create(42L), ModelData.EMPTY, null));
    }

    private void submit(State state, PoseStack pose, MultiBufferSource buffers) {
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
        {
            PoseStack.Pose p = pose.last();
            VertexConsumer vc = buffers.getBuffer(RenderType.entityTranslucentEmissive(TextureAtlas.LOCATION_BLOCKS));
            // the block's own picture, see-through and only a little cooled: its colours are still its own
            for (BakedQuad quad : state.quads)
                vc.putBulkData(p, quad, 0.8F, 0.94F, 1.0F, a * 0.9F, 0xF000F0, OverlayTexture.NO_OVERLAY, false);
            // and over it the light itself: bright scan lines that run level through every block of the thing,
            // laid on each face by where it is, so a statue's lines do not break at its blocks' edges
            if (state.u1 > state.u0)
                for (BakedQuad quad : state.quads) {
                    Direction side = quad.getDirection();
                    int[] packed = quad.getVertices(); // (eight ints a corner, its place the first three)
                    for (int k = 0; k < 4; k++) {
                        var at = new org.joml.Vector3f(Float.intBitsToFloat(packed[k * 8]), Float.intBitsToFloat(packed[k * 8 + 1]),
                                Float.intBitsToFloat(packed[k * 8 + 2]));
                        float across = side.getAxis() == Direction.Axis.X ? at.z() : at.x();
                        float down = side.getAxis() == Direction.Axis.Y ? at.z() : 1 - at.y();
                        vc.vertex(p.pose(), at.x(), at.y(), at.z()).color(0.8F, 0.95F, 1.0F, a)
                                .uv(Mth.lerp(Mth.clamp(across, 0, 1), state.u0, state.u1),
                                        Mth.lerp(Mth.clamp(down, 0, 1), state.v0, state.v1))
                                .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(0xF000F0)
                                .normal(p.normal(), side.getStepX(), side.getStepY(), side.getStepZ()).endVertex();
                    }
                }
        }
        pose.popPose();
    }
}
