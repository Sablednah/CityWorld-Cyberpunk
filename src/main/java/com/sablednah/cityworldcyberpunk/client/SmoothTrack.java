package com.sablednah.cityworldcyberpunk.client;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.jspecify.annotations.Nullable;
import org.slf4j.Logger;

import com.mojang.logging.LogUtils;
import com.sablednah.cityworldcyberpunk.RailBlocks;

import net.minecraft.client.model.geom.builders.UVPair;
import net.minecraft.client.renderer.block.BlockAndTintGetter;
import net.minecraft.client.renderer.block.dispatch.BlockStateModel;
import net.minecraft.client.renderer.block.dispatch.BlockStateModelPart;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.client.resources.model.sprite.Material;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.BaseRailBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RailShape;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.DelegateBlockStateModel;

/**
 * Our raised track, bent along a run that Slash Rails has smoothed.
 *
 * <p>Slash Rails draws every rail of a smoothed run as a flat ribbon of the block's picture, whatever its model is. That
 * is right for the game's rails and wrong for ours, which stand up from the ground: the monorail's beam and the maglev's
 * guideway lay flat wherever CityWorld (which asks the mod to smooth each bend, and a run takes in the straight track
 * either side of it) or a player's Track Smoother had been, while a rail placed by hand beside them stood up. The owner,
 * 2026-12-30: "the monorail track is flat ? but the item and hand placed ones are correct raised rail."
 *
 * <p>So for our four track blocks the ribbon's own pieces are taken as the ground plan (each a quarter of a block of
 * the curve, with where it lies across and along the picture) and the straight track's model is laid along them. The mod is
 * read by reflection: without it, or with one whose parts have other names, nothing here does anything.
 */
public final class SmoothTrack {

    private SmoothTrack() {
    }

    private static final Logger LOGGER = LogUtils.getLogger();
    /** How high over its block's floor the mod lays the ribbon: the height of a rail, and a hair. */
    private static final float RIBBON = 0.0625F + 0.001F;

    /** The parts of the mod that say which run a rail is of, and where the ribbon runs. */
    private record Runs(Method at, Method run, Method index, Method size, Method closed, Method pieces, Method x, Method y,
            Method z, Method u, Method v) {

        static Runs find() throws ReflectiveOperationException {
            Class<?> runs = Class.forName("com.slashrails.client.ClientRuns");
            Class<?> slot = Class.forName("com.slashrails.client.ClientRuns$Slot");
            Class<?> run = Class.forName("com.slashrails.run.SmoothRun");
            Class<?> quad = Class.forName("com.slashrails.client.render.TrackMesh$Quad");
            return new Runs(runs.getMethod("at", BlockPos.class), slot.getMethod("run"), slot.getMethod("index"),
                    run.getMethod("size"), run.getMethod("closed"),
                    Class.forName("com.slashrails.client.render.TrackMesh").getMethod("forRail", run, int.class),
                    quad.getMethod("x"), quad.getMethod("y"), quad.getMethod("z"), quad.getMethod("u"), quad.getMethod("v"));
        }
    }

    /** Puts our track's models over the mod's, once it has put its own over everybody's. */
    public static void register(IEventBus modBus) {
        if (!ModList.get().isLoaded("slashrails"))
            return;
        Runs runs;
        try {
            runs = Runs.find();
        } catch (ReflectiveOperationException | LinkageError e) {
            LOGGER.info("This Slash Rails is not one CityWorld: Cyberpunk knows ({}): smoothed track is drawn flat", e.toString());
            return;
        }
        Map<BlockState, BlockStateModel> plain = new HashMap<>();
        modBus.addListener(EventPriority.HIGHEST, ModelEvent.ModifyBakingResult.class, event -> {
            plain.clear();
            for (var track : List.of(RailBlocks.MAGLEV_RAIL, RailBlocks.MAGLEV_BOOSTER, RailBlocks.MONORAIL, RailBlocks.MONORAIL_BOOSTER))
                for (BlockState state : track.get().getStateDefinition().getPossibleStates()) {
                    BlockStateModel model = event.getBakingResult().blockStateModels().get(state);
                    if (model != null)
                        plain.put(state, model);
                }
        });
        modBus.addListener(EventPriority.LOWEST, ModelEvent.ModifyBakingResult.class, event -> {
            for (BlockState state : plain.keySet()) {
                BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
                event.getBakingResult().blockStateModels().computeIfPresent(state,
                        (s, model) -> new Bent(model, plain.get(along), runs));
            }
        });
    }

    /** One of our tracks: the straight model bent along its run's curve, or whatever it was where there is no run. */
    private static final class Bent extends DelegateBlockStateModel {

        private final BlockStateModel straight;
        private final Runs runs;
        private volatile boolean failed;

        Bent(BlockStateModel delegate, BlockStateModel straight, Runs runs) {
            super(delegate);
            this.straight = straight;
            this.runs = runs;
        }

        @Override
        public void collectParts(BlockAndTintGetter level, BlockPos pos, BlockState state, RandomSource random,
                List<BlockStateModelPart> parts) {
            BlockStateModelPart bent = failed ? null : bent(pos, random);
            if (bent == null)
                super.collectParts(level, pos, state, random, parts);
            else
                parts.add(bent);
        }

        private @Nullable BlockStateModelPart bent(BlockPos pos, RandomSource random) {
            try {
                Object slot = runs.at().invoke(null, pos);
                if (slot == null)
                    return null;
                Object run = runs.run().invoke(slot);
                int index = (Integer) runs.index().invoke(slot);
                List<Piece> pieces = new ArrayList<>();
                for (Object quad : (List<?>) runs.pieces().invoke(null, run, index)) {
                    Piece piece = Piece.of(runs, quad);
                    if (piece != null)
                        pieces.add(piece);
                }
                boolean open = !(Boolean) runs.closed().invoke(run);
                boolean first = open && index == 0, last = open && index == (Integer) runs.size().invoke(run) - 1;
                List<BakedQuad> out = new ArrayList<>();
                List<BlockStateModelPart> plain = new ArrayList<>();
                straight.collectParts(random, plain);
                for (BlockStateModelPart part : plain) {
                    List<BakedQuad> quads = new ArrayList<>(part.getQuads(null));
                    for (Direction side : Direction.values())
                        quads.addAll(part.getQuads(side));
                    for (int i = 0; i < pieces.size(); i++) {
                        Piece piece = pieces.get(i);
                        for (BakedQuad quad : quads)
                            // the beam's two ends are seen only where the run ends
                            if (quad.direction() == Direction.NORTH ? first && i == 0
                                    : quad.direction() != Direction.SOUTH || last && i == pieces.size() - 1)
                                out.add(piece.lay(quad));
                    }
                }
                return new Track(out, straight.particleMaterial(), straight.materialFlags());
            } catch (ReflectiveOperationException | RuntimeException e) {
                failed = true;
                LOGGER.warn("Slash Rails would not say how the track at {} runs: it is drawn flat", pos, e);
                return null;
            }
        }
    }

    private record Track(List<BakedQuad> quads, Material.Baked particleMaterial, int materialFlags) implements BlockStateModelPart {

        @Override
        public List<BakedQuad> getQuads(@Nullable Direction side) {
            return side == null ? quads : List.of();
        }

        @Override
        public boolean useAmbientOcclusion() {
            return false;
        }
    }

    /**
     * A piece of the ribbon as a plan to lay a model on. {@code at} is its corners, in the model's terms: left and right
     * where it begins, left and right where it ends; {@code from} and {@code to} are how far along the block's picture it
     * begins and ends.
     */
    private record Piece(Vector3f[] at, float from, float to) {

        /** A quad of the ribbon as a piece, or null for one of no length (the mod cuts one now and then where a rail ends). */
        static @Nullable Piece of(Runs runs, Object quad) throws ReflectiveOperationException {
            float[] x = (float[]) runs.x().invoke(quad), y = (float[]) runs.y().invoke(quad), z = (float[]) runs.z().invoke(quad);
            float[] u = (float[]) runs.u().invoke(quad), v = (float[]) runs.v().invoke(quad);
            float from = Math.min(Math.min(v[0], v[1]), Math.min(v[2], v[3]));
            float to = Math.max(Math.max(v[0], v[1]), Math.max(v[2], v[3]));
            if (to - from < 1.0E-4F)
                return null;
            Vector3f[] at = new Vector3f[4];
            for (int i = 0; i < 4; i++)
                at[(u[i] > 0.5F ? 1 : 0) + (v[i] > (from + to) / 2 ? 2 : 0)] = new Vector3f(x[i], y[i] - RIBBON, z[i]);
            return new Piece(at, from, to);
        }

        private Vector3f point(Vector3fc model) {
            Vector3f begins = at[0].lerp(at[1], model.x(), new Vector3f());
            return begins.lerp(at[2].lerp(at[3], model.x(), new Vector3f()), model.z()).add(0, model.y(), 0);
        }

        BakedQuad lay(BakedQuad quad) {
            Vector3f across = at[1].sub(at[0], new Vector3f()), along = at[2].sub(at[0], new Vector3f());
            // the mod counts its ribbon's picture from the other side: a mirrored model shows its faces' backs
            boolean mirrored = across.x * along.z - across.z * along.x < 0;
            Vector3f[] p = new Vector3f[4];
            long[] uv = new long[4];
            for (int i = 0; i < 4; i++) {
                int to = mirrored ? 3 - i : i;
                p[to] = point(quad.position(i));
                uv[to] = picture(quad, i);
            }
            Direction side = quad.direction();
            if (side.getAxis().isHorizontal()) {
                Vector3f out = side.getAxis() == Direction.Axis.X ? across : along;
                float way = side.getAxisDirection().getStep();
                side = Direction.getApproximateNearest(out.x * way, 0, out.z * way);
            }
            return new BakedQuad(p[0], p[1], p[2], p[3], uv[0], uv[1], uv[2], uv[3], side, quad.materialInfo(),
                    quad.bakedNormals(), quad.bakedColors());
        }

        /** Corner {@code i}'s place in the picture: this piece's share of the way from the block's one end to its other. */
        private long picture(BakedQuad quad, int i) {
            Vector3fc me = quad.position(i);
            for (int j = 0; j < 4; j++) {
                Vector3fc far = quad.position(j);
                if (Math.abs(far.x() - me.x()) < 1.0E-4F && Math.abs(far.y() - me.y()) < 1.0E-4F && Math.abs(far.z() - me.z()) > 0.5F) {
                    float t = me.z() < far.z() ? from : 1 - to; // how far from this corner's end toward the other's
                    long a = quad.packedUV(i), b = quad.packedUV(j);
                    return UVPair.pack(UVPair.unpackU(a) + (UVPair.unpackU(b) - UVPair.unpackU(a)) * t,
                            UVPair.unpackV(a) + (UVPair.unpackV(b) - UVPair.unpackV(a)) * t);
                }
            }
            return quad.packedUV(i);
        }
    }
}
