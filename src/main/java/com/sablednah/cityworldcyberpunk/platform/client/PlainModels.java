package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiFunction;

import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelModifier;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Models laid over the ones every other mod has laid over the game's: the block's own is kept as it was first made, and ours
 * goes on last of all. (NeoForge hands out all the baked models at once, first and last; Fabric tells of each as it is made.)
 */
public final class PlainModels {

    private PlainModels() {
    }

    /** The models of the blocks asked for, as they were before any mod touched them. */
    private static final Map<BlockState, BakedModel> PLAIN = new ConcurrentHashMap<>();

    public static BakedModel of(BlockState state) {
        return PLAIN.get(state);
    }

    public static void over(List<? extends Block> blocks, BiFunction<BlockState, BakedModel, BakedModel> model) {
        Map<ModelResourceLocation, BlockState> which = new HashMap<>();
        for (Block block : blocks)
            for (BlockState state : block.getStateDefinition().getPossibleStates())
                which.put(BlockModelShaper.stateToModelLocation(state), state);
        ModelLoadingPlugin.register(plugin -> {
            plugin.modifyModelAfterBake().register(ModelModifier.OVERRIDE_PHASE, (made, context) -> {
                BlockState state = context.topLevelId() == null ? null : which.get(context.topLevelId());
                if (state != null && made != null)
                    PLAIN.put(state, made);
                return made;
            });
            plugin.modifyModelAfterBake().register(ModelModifier.WRAP_LAST_PHASE, (made, context) -> {
                BlockState state = context.topLevelId() == null ? null : which.get(context.topLevelId());
                return state == null || made == null ? made : model.apply(state, made);
            });
        });
    }
}
