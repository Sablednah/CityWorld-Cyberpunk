package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.List;
import java.util.function.Supplier;

import org.jetbrains.annotations.Nullable;

import net.fabricmc.fabric.api.renderer.v1.RendererAccess;
import net.fabricmc.fabric.api.renderer.v1.material.BlendMode;
import net.fabricmc.fabric.api.renderer.v1.material.RenderMaterial;
import net.fabricmc.fabric.api.renderer.v1.material.ShadeMode;
import net.fabricmc.fabric.api.renderer.v1.mesh.QuadEmitter;
import net.fabricmc.fabric.api.renderer.v1.model.ForwardingBakedModel;
import net.fabricmc.fabric.api.renderer.v1.model.ModelHelper;
import net.fabricmc.fabric.api.renderer.v1.render.RenderContext;
import net.fabricmc.fabric.api.util.TriState;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * A model laid over another that draws by where it stands: asked first for what it wants to know of the place, then for its
 * faces with that. Where it wants to know nothing the other model draws, by whatever way it has.
 */
public abstract class BakedModelWrapper<T extends BakedModel> extends ForwardingBakedModel {

    protected BakedModelWrapper(T model) {
        super(model);
    }

    public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) {
        return data;
    }

    public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource random, ModelData data,
            @Nullable RenderType type) {
        return wrapped.getQuads(state, side, random);
    }

    public TriState useAmbientOcclusion(BlockState state, ModelData data, RenderType type) {
        return TriState.DEFAULT;
    }

    @Override
    public boolean isVanillaAdapter() {
        return false;
    }

    @Override
    public void emitBlockQuads(BlockAndTintGetter level, BlockState state, BlockPos pos, Supplier<RandomSource> dice, RenderContext context) {
        ModelData data = getModelData(level, pos, state, ModelData.EMPTY);
        if (data == ModelData.EMPTY) {
            super.emitBlockQuads(level, state, pos, dice, context);
            return;
        }
        RenderMaterial how = RendererAccess.INSTANCE.getRenderer().materialFinder().shadeMode(ShadeMode.VANILLA)
                .blendMode(BlendMode.DEFAULT).ambientOcclusion(useAmbientOcclusion(state, data, null)).find();
        QuadEmitter emitter = context.getEmitter();
        for (int side = 0; side <= ModelHelper.NULL_FACE_ID; side++) {
            Direction cull = ModelHelper.faceFromIndex(side);
            // (a face's own light is among what it carries, and the brighter of that and the place's is drawn)
            for (BakedQuad quad : getQuads(state, cull, dice.get(), data, null))
                emitter.fromVanilla(quad, how, cull).emit();
        }
    }
}
