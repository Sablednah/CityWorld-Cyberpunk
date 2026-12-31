package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.Set;

import org.jspecify.annotations.Nullable;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.wrapper.WrapperUnbakedModel;
import net.fabricmc.fabric.api.client.rendering.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.renderer.v1.Renderer;
import net.fabricmc.fabric.api.renderer.v1.mesh.MutableMesh;
import net.fabricmc.fabric.api.renderer.v1.model.MeshBakedGeometry;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.chunk.ChunkSectionLayer;
import net.minecraft.client.resources.model.QuadCollection;
import net.minecraft.client.resources.model.UnbakedGeometry;
import net.minecraft.client.resources.model.UnbakedModel;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;

/**
 * Draws each block in the layer its model names ({@link RenderLayers}). A block is all in one layer here, so where only a
 * part of it is glass (a car's windows) the block is solid and the glass is told by its model: its faces, one by one,
 * are drawn see-through.
 */
public final class BlockLayers {

    private BlockLayers() {
    }

    public static void init() {
        put(RenderLayers.CUTOUT, ChunkSectionLayer.CUTOUT);
        put(RenderLayers.TRANSLUCENT, ChunkSectionLayer.TRANSLUCENT);
        ModelLoadingPlugin.register(plugin -> plugin.modifyModelOnLoad().register((model, context) -> {
            Identifier id = context.id();
            return id.getNamespace().equals(CyberpunkMod.MODID) && RenderLayers.PANES.contains(id.getPath()) ? new Pane(model) : model;
        }));
    }

    private static void put(Set<String> blocks, ChunkSectionLayer layer) {
        for (String block : blocks)
            BlockRenderLayerMap.putBlock(BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, block)), layer);
    }

    /** A model whose every face is seen through. */
    private static final class Pane extends WrapperUnbakedModel {

        private Pane(UnbakedModel model) {
            super(model);
        }

        @Override
        public @Nullable UnbakedGeometry geometry() {
            UnbakedGeometry shape = super.geometry();
            return shape == null ? null
                    : (textures, baker, state, name) -> seeThrough(shape.bake(textures, baker, state, name));
        }

        private static QuadCollection seeThrough(QuadCollection quads) {
            MutableMesh mesh = Renderer.get().mutableMesh();
            for (BakedQuad quad : quads.getQuads(null))
                mesh.emitter().fromBakedQuad(quad).cullFace(null).renderLayer(ChunkSectionLayer.TRANSLUCENT).emit();
            for (Direction side : Direction.values())
                for (BakedQuad quad : quads.getQuads(side))
                    mesh.emitter().fromBakedQuad(quad).cullFace(side).renderLayer(ChunkSectionLayer.TRANSLUCENT).emit();
            return new MeshBakedGeometry(mesh.immutableCopy());
        }
    }
}
