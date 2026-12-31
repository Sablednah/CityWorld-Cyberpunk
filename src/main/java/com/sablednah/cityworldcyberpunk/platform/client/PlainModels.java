package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiFunction;
import java.util.function.Predicate;

import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelModifier;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Puts models of the mod's over what another mod makes of some of its blocks, with the plain ones to hand. Fabric makes the
 * models one by one, on several threads and in no order, so a plain model of another state may not be there yet when the
 * new one is made: it is asked for when it is drawn.
 */
public final class PlainModels {

    private PlainModels() {
    }

    /** The plain models of the blocks asked for, as they were before any mod touched them. */
    private static final Map<BlockState, BlockStateModel> PLAIN = new ConcurrentHashMap<>();

    public static BlockStateModel of(BlockState state) {
        return PLAIN.get(state);
    }

    public static void over(Predicate<BlockState> which, BiFunction<BlockState, BlockStateModel, BlockStateModel> model) {
        ModelLoadingPlugin.register(plugin -> {
            plugin.modifyBlockModelAfterBake().register(ModelModifier.OVERRIDE_PHASE, (made, context) -> {
                if (which.test(context.state()))
                    PLAIN.put(context.state(), made);
                return made;
            });
            plugin.modifyBlockModelAfterBake().register(ModelModifier.WRAP_LAST_PHASE,
                    (made, context) -> which.test(context.state()) ? model.apply(context.state(), made) : made);
        });
    }
}
