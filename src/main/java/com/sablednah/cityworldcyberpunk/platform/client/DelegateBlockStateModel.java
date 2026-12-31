package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;

import org.jspecify.annotations.Nullable;

import net.fabricmc.fabric.api.client.model.loading.v1.wrapper.WrapperBlockStateModel;
import net.fabricmc.fabric.api.client.renderer.v1.mesh.QuadEmitter;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;

/** A block's model over another: what it puts in the parts at a place is drawn there, or where it puts nothing, the other. */
public abstract class DelegateBlockStateModel extends WrapperBlockStateModel {

    protected DelegateBlockStateModel(BlockStateModel delegate) {
        super(delegate);
    }

    /** (Left as it is, it puts nothing in.) */
    public void collectParts(BlockAndTintGetter level, BlockPos pos, BlockState state, RandomSource random, List<BlockStateModelPart> parts) {
    }

    @Override
    public void emitQuads(QuadEmitter emitter, BlockAndTintGetter level, BlockPos pos, BlockState state, RandomSource random,
            Predicate<@Nullable Direction> cullTest) {
        List<BlockStateModelPart> parts = new ArrayList<>();
        collectParts(level, pos, state, random, parts);
        if (parts.isEmpty())
            super.emitQuads(emitter, level, pos, state, random, cullTest);
        else
            parts.forEach(part -> part.emitQuads(emitter, cullTest));
    }

    /** What is drawn depends on the place: no two are the same. */
    @Override
    public @Nullable Object createGeometryKey(BlockAndTintGetter level, BlockPos pos, BlockState state, RandomSource random) {
        return null;
    }
}
