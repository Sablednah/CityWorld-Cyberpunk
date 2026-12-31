package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.function.Supplier;

import org.jetbrains.annotations.Nullable;

import com.google.gson.JsonObject;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.client.TurnedModel;

import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelModifier;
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
import net.minecraft.client.renderer.block.model.BlockModel;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.client.resources.model.UnbakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Draws each block in the layer its model names ({@link RenderLayers}). A block is all in one layer here, so where only a
 * part of it is glass (a car's windows) the block is solid and the glass is told by its model: its faces, one by one,
 * are drawn see-through. The same goes for a face that glows (client/TurnedModel has read which do), and an item drawn as
 * two models together, its body and its glass, is put together here (NeoForge's "composite"), as is a block whose state names
 * a model of several parts (scripts/dialect.py makes those: {@link #several}).
 */
public final class BlockLayers {

    private BlockLayers() {
    }

    public static void init() {
        put(RenderLayers.CUTOUT, RenderType.cutout());
        put(RenderLayers.TRANSLUCENT, RenderType.translucent());
        ModelLoadingPlugin.register(plugin -> {
            plugin.modifyModelOnLoad().register((model, context) -> {
                List<String> parts = RenderLayers.TOGETHER.get(name(context.resourceId(), context.topLevelId()));
                return parts == null ? model : new Together(parts.stream().map(BlockLayers::id).toList());
            });
            plugin.modifyModelAfterBake().register(ModelModifier.WRAP_PHASE, (model, context) -> {
                String name = name(context.resourceId(), context.topLevelId());
                if (model == null || name.isEmpty() || model instanceof BothBaked)
                    return model;
                boolean pane = RenderLayers.PANES.contains(name);
                return pane || glows(model) ? new Face(model, pane) : model;
            });
        });
    }

    /** A model of the mod by its path (an item's too: item/...), or nothing: it is another's, or a block's state. */
    private static String name(@Nullable ResourceLocation id, @Nullable ModelResourceLocation top) {
        if (id != null)
            return id.getNamespace().equals(CyberpunkMod.MODID) ? id.getPath() : "";
        return top != null && top.id().getNamespace().equals(CyberpunkMod.MODID) && top.getVariant().equals(ModelResourceLocation.INVENTORY_VARIANT)
                ? "item/" + top.id().getPath() : "";
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, path);
    }

    private static void put(Set<String> blocks, RenderType layer) {
        for (String block : blocks)
            BlockRenderLayerMap.INSTANCE.putBlock(BuiltInRegistries.BLOCK.get(id(block)), layer);
    }

    /** Whether a face of it glows. (A model of several, by chance or by part, is asked for nothing: its models come here themselves.) */
    private static boolean glows(BakedModel model) {
        if (!model.isVanillaAdapter())
            return false;
        RandomSource dice = RandomSource.create(0);
        for (int side = 0; side <= ModelHelper.NULL_FACE_ID; side++)
            for (BakedQuad quad : model.getQuads(null, ModelHelper.faceFromIndex(side), dice))
                if (TurnedModel.glows(quad))
                    return true;
        return false;
    }

    /** A model whose faces are each told how to be drawn: see-through, or glowing. */
    private static final class Face extends ForwardingBakedModel {

        private final boolean pane;

        private Face(BakedModel model, boolean pane) {
            super(model);
            this.pane = pane;
        }

        @Override
        public boolean isVanillaAdapter() {
            return false; // (the game would draw a block all in one layer, and light every face as the place it is in is lit)
        }

        @Override
        public void emitBlockQuads(BlockAndTintGetter level, BlockState state, BlockPos pos, Supplier<RandomSource> dice, RenderContext context) {
            emit(state, dice, context, wrapped.useAmbientOcclusion() ? TriState.DEFAULT : TriState.FALSE);
        }

        @Override
        public void emitItemQuads(ItemStack stack, Supplier<RandomSource> dice, RenderContext context) {
            emit(null, dice, context, TriState.DEFAULT);
        }

        private void emit(@Nullable BlockState state, Supplier<RandomSource> dice, RenderContext context, TriState shade) {
            RenderMaterial how = RendererAccess.INSTANCE.getRenderer().materialFinder()
                    .shadeMode(ShadeMode.VANILLA).blendMode(pane ? BlendMode.TRANSLUCENT : BlendMode.DEFAULT).ambientOcclusion(shade).find();
            QuadEmitter emitter = context.getEmitter();
            for (int side = 0; side <= ModelHelper.NULL_FACE_ID; side++) {
                Direction cull = ModelHelper.faceFromIndex(side);
                // (a face's own light is among what it carries, and the brighter of that and the place's is drawn)
                for (BakedQuad quad : wrapped.getQuads(state, cull, dice.get()))
                    emitter.fromVanilla(quad, how, cull).emit();
            }
        }
    }

    /**
     * A block's model of several, if that is what was read and it is this mod's: the game keeps it among its models, and it is
     * named by the picture of the first of them, its parent.
     */
    public static BlockModel several(BlockModel read, JsonObject model) {
        if (!GsonHelper.getAsString(model, "loader", "").equals("neoforge:composite"))
            return read;
        List<ResourceLocation> parts = GsonHelper.getAsJsonObject(model, "children").entrySet().stream()
                .map(part -> ResourceLocation.parse(GsonHelper.getAsString(part.getValue().getAsJsonObject(), "parent"))).toList();
        return parts.stream().allMatch(part -> part.getNamespace().equals(CyberpunkMod.MODID)) ? new Several(parts) : read;
    }

    /** (That model: all it has of its own is what it is made of.) */
    private static final class Several extends BlockModel {

        private final Together parts;

        private Several(List<ResourceLocation> parts) {
            super(parts.get(0), List.of(), Map.of(), null, null, ItemTransforms.NO_TRANSFORMS, List.of());
            this.parts = new Together(parts);
        }

        @Override
        public Collection<ResourceLocation> getDependencies() {
            return parts.getDependencies(); // (its parent is one of them)
        }

        @Override
        public void resolveParents(Function<ResourceLocation, UnbakedModel> models) {
            super.resolveParents(models);
            parts.resolveParents(models);
        }

        @Override
        public BakedModel bake(ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state) {
            return parts.bake(baker, sprites, state);
        }

        @Override
        public BakedModel bake(ModelBaker baker, BlockModel asked, Function<Material, TextureAtlasSprite> sprites, ModelState state, boolean flat) {
            return parts.bake(baker, sprites, state);
        }
    }

    /** Several models drawn as one. */
    private record Together(List<ResourceLocation> parts) implements UnbakedModel {

        @Override
        public Collection<ResourceLocation> getDependencies() {
            return parts;
        }

        @Override
        public void resolveParents(Function<ResourceLocation, UnbakedModel> models) {
            parts.forEach(part -> models.apply(part).resolveParents(models));
        }

        @Override
        public BakedModel bake(ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state) {
            return new BothBaked(parts.stream().map(part -> baker.bake(part, state)).toList());
        }
    }

    /** (It hangs in a hand, stands in a frame and is named by its picture as the first of them.) */
    private static final class BothBaked extends ForwardingBakedModel {

        private final List<BakedModel> parts;

        private BothBaked(List<BakedModel> parts) {
            super(parts.get(0));
            this.parts = parts;
        }

        @Override
        public boolean isVanillaAdapter() {
            return false;
        }

        @Override
        public void emitBlockQuads(BlockAndTintGetter level, BlockState state, BlockPos pos, Supplier<RandomSource> dice, RenderContext context) {
            parts.forEach(part -> part.emitBlockQuads(level, state, pos, dice, context));
        }

        @Override
        public void emitItemQuads(ItemStack stack, Supplier<RandomSource> dice, RenderContext context) {
            parts.forEach(part -> part.emitItemQuads(stack, dice, context));
        }

        /** (For whoever draws without Fabric's renderer: all of them, in the one layer of the block or the item.) */
        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource dice) {
            return parts.stream().flatMap(part -> part.getQuads(state, side, dice).stream()).toList();
        }
    }
}
