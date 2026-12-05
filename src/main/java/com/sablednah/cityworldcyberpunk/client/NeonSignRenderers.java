package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.PoseStack;

import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.HangingSignRenderer;
import net.minecraft.client.renderer.blockentity.SignRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.SignText;

/**
 * Vanilla's sign renderers, drawing the lines in the neon font.
 *
 * <p><b>1.21.1:</b> a sign's text is drawn straight from the sign on this line (there is no render state to restyle
 * on its way), by a method the game keeps to its own package: META-INF/accesstransformer.cfg opens it, and the text
 * is restyled as it is handed on.</p>
 */
public final class NeonSignRenderers {

    private NeonSignRenderers() {
    }

    public static class Standing extends SignRenderer {
        public Standing(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void renderSignText(BlockPos pos, SignText text, PoseStack pose, MultiBufferSource buffers, int light, int lineHeight,
                int maxWidth, boolean front) {
            super.renderSignText(pos, NeonFont.styled(text), pose, buffers, light, lineHeight, maxWidth, front);
        }
    }

    public static class Hanging extends HangingSignRenderer {
        public Hanging(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void renderSignText(BlockPos pos, SignText text, PoseStack pose, MultiBufferSource buffers, int light, int lineHeight,
                int maxWidth, boolean front) {
            super.renderSignText(pos, NeonFont.styled(text), pose, buffers, light, lineHeight, maxWidth, front);
        }
    }
}
