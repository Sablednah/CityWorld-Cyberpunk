package com.sablednah.cityworldcyberpunk.client;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Arrays;
import java.util.Map;

import com.mojang.blaze3d.vertex.PoseStack;

import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.HangingSignRenderer;
import net.minecraft.client.renderer.blockentity.SignRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.SignBlock;
import net.minecraft.world.level.block.StandingSignBlock;
import net.minecraft.world.level.block.entity.SignBlockEntity;
import net.minecraft.world.level.block.entity.SignText;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.WoodType;

/**
 * Vanilla's sign renderers, drawing the lines in the neon font.
 *
 * <p><b>1.20.1:</b> the steps a sign is drawn in (place the sign, draw the board, draw each side's lines) are methods
 * the game keeps to its own package, so they cannot be overridden from here, and this line's access transformers are
 * written in the game's run-time names. So each renderer draws the sign as the game's own render() does, calling
 * those steps by reflection (found by their parameters, which no other method of the class shares: names differ
 * between the development game and a player's), and hands the lines over restyled. If a step cannot be found, the
 * sign is drawn as the game draws it, in the game's font.</p>
 */
public final class NeonSignRenderers {

    private NeonSignRenderers() {
    }

    private static final Method TRANSLATE = find(SignRenderer.class, PoseStack.class, float.class, BlockState.class);
    private static final Method BOARD = find(SignRenderer.class, PoseStack.class, MultiBufferSource.class, int.class, int.class,
            WoodType.class, Model.class);
    private static final Method TEXT = find(SignRenderer.class, BlockPos.class, SignText.class, PoseStack.class,
            MultiBufferSource.class, int.class, int.class, int.class, boolean.class);

    private static Method find(Class<?> owner, Class<?>... parameters) {
        for (Method method : owner.getDeclaredMethods())
            if (method.getReturnType() == void.class && Arrays.equals(method.getParameterTypes(), parameters)) {
                method.setAccessible(true);
                return method;
            }
        com.sablednah.cityworldcyberpunk.CyberpunkMod.LOGGER.warn("Neon signs: no {}({}) in {}: signs keep the game's font",
                "method", Arrays.toString(parameters), owner.getName());
        return null;
    }

    /** The one map of sign models by wood a renderer class declares (SignRenderer's, HangingSignRenderer's). */
    @SuppressWarnings("unchecked")
    private static Map<WoodType, ? extends Model> models(Object renderer, Class<?> owner) {
        for (Field field : owner.getDeclaredFields())
            if (Map.class.isAssignableFrom(field.getType()))
                try {
                    field.setAccessible(true);
                    return (Map<WoodType, ? extends Model>) field.get(renderer);
                } catch (ReflectiveOperationException | RuntimeException e) {
                    return null;
                }
        return null;
    }

    /** As SignRenderer.renderSignWithText, with the lines in the neon font; false when it could not be done. */
    private static boolean draw(SignRenderer renderer, Map<WoodType, ? extends Model> models, SignBlockEntity sign, PoseStack pose,
            MultiBufferSource buffers, int light, int overlay) {
        if (TRANSLATE == null || BOARD == null || TEXT == null || models == null)
            return false;
        BlockState state = sign.getBlockState();
        SignBlock block = (SignBlock) state.getBlock();
        WoodType wood = SignBlock.getWoodType(block);
        Model model = models.get(wood);
        if (model == null)
            return false;
        if (model instanceof SignRenderer.SignModel standing)
            standing.stick.visible = block instanceof StandingSignBlock;
        else if (model instanceof HangingSignRenderer.HangingSignModel hanging)
            hanging.evaluateVisibleParts(state);
        pose.pushPose();
        try {
            TRANSLATE.invoke(renderer, pose, -block.getYRotationDegrees(state), state);
            BOARD.invoke(renderer, pose, buffers, light, overlay, wood, model);
            TEXT.invoke(renderer, sign.getBlockPos(), NeonFont.styled(sign.getFrontText()), pose, buffers, light,
                    sign.getTextLineHeight(), sign.getMaxTextLineWidth(), true);
            TEXT.invoke(renderer, sign.getBlockPos(), NeonFont.styled(sign.getBackText()), pose, buffers, light,
                    sign.getTextLineHeight(), sign.getMaxTextLineWidth(), false);
        } catch (ReflectiveOperationException e) {
            pose.popPose();
            return false;
        }
        pose.popPose();
        return true;
    }

    public static class Standing extends SignRenderer {
        private final Map<WoodType, ? extends Model> models = models(this, SignRenderer.class);

        public Standing(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void render(SignBlockEntity sign, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
            if (!draw(this, models, sign, pose, buffers, light, overlay))
                super.render(sign, partialTick, pose, buffers, light, overlay);
        }
    }

    public static class Hanging extends HangingSignRenderer {
        private final Map<WoodType, ? extends Model> models = models(this, HangingSignRenderer.class);

        public Hanging(BlockEntityRendererProvider.Context context) {
            super(context);
        }

        @Override
        public void render(SignBlockEntity sign, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
            if (!draw(this, models, sign, pose, buffers, light, overlay))
                super.render(sign, partialTick, pose, buffers, light, overlay);
        }
    }
}
