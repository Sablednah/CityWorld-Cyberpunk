package com.sablednah.cityworldcyberpunk.client;

import org.jspecify.annotations.Nullable;

import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.HangingSignRenderer;
import net.minecraft.client.renderer.blockentity.StandingSignRenderer;
import net.minecraft.client.renderer.blockentity.state.HangingSignRenderState;
import net.minecraft.client.renderer.blockentity.state.StandingSignRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.phys.Vec3;

/** Vanilla's sign renderers, drawing the lines in the neon font. */
public final class NeonSignRenderers {

    private NeonSignRenderers() {
    }

    public static class Standing extends StandingSignRenderer { // 26.x: SignRenderer's new name, with a state of its own
        public Standing(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void extractRenderState(SignBlockEntity sign, StandingSignRenderState state, float partialTick, Vec3 camera,
                ModelFeatureRenderer.@Nullable CrumblingOverlay crumbling) {
            super.extractRenderState(sign, state, partialTick, camera, crumbling);
            state.frontText = NeonFont.styled(state.frontText);
            state.backText = NeonFont.styled(state.backText);
        }
    }

    public static class Hanging extends HangingSignRenderer {
        public Hanging(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void extractRenderState(SignBlockEntity sign, HangingSignRenderState state, float partialTick, Vec3 camera,
                ModelFeatureRenderer.@Nullable CrumblingOverlay crumbling) {
            super.extractRenderState(sign, state, partialTick, camera, crumbling);
            state.frontText = NeonFont.styled(state.frontText);
            state.backText = NeonFont.styled(state.backText);
        }
    }
}
