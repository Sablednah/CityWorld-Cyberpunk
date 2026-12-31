package com.sablednah.cityworldcyberpunk.client;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;
import org.slf4j.Logger;

import com.mojang.logging.LogUtils;
import com.sablednah.cityworldcyberpunk.RailBlocks;

import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.BaseRailBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RailShape;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.client.ForgeHooksClient;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;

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
 *
 * <p>1.21.1 and older: a model is not told where it stands as it gives its quads. It is asked first for what it wants to
 * know of its place ({@code getModelData}, as the mod's own model does it), and the plan is what is handed on.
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
        Map<BlockState, BakedModel> plain = new HashMap<>();
        modBus.addListener(EventPriority.HIGHEST, false, ModelEvent.ModifyBakingResult.class, event -> {
            plain.clear();
            for (var track : List.of(RailBlocks.MAGLEV_RAIL, RailBlocks.MAGLEV_BOOSTER, RailBlocks.MONORAIL, RailBlocks.MONORAIL_BOOSTER))
                for (BlockState state : track.get().getStateDefinition().getPossibleStates()) {
                    BakedModel model = event.getModels().get(BlockModelShaper.stateToModelLocation(state));
                    if (model != null)
                        plain.put(state, model);
                }
        });
        modBus.addListener(EventPriority.LOWEST, false, ModelEvent.ModifyBakingResult.class, event -> {
            for (BlockState state : plain.keySet()) {
                BlockState along = state.setValue(((BaseRailBlock) state.getBlock()).getShapeProperty(), RailShape.NORTH_SOUTH);
                ModelResourceLocation name = BlockModelShaper.stateToModelLocation(state);
                event.getModels().computeIfPresent(name, (n, model) -> new Bent(model, along, plain.get(along), runs));
            }
        });
    }

    /** The ribbon under one rail, and whether its run begins or ends there. */
    private record Plan(List<Piece> pieces, boolean first, boolean last) {
    }

    private static final ModelProperty<Plan> PLAN = new ModelProperty<>();

    /** One of our tracks: the straight model bent along its run's curve, or whatever it was where there is no run. */
    private static final class Bent extends BakedModelWrapper<BakedModel> {

        private final BlockState along;
        private final BakedModel straight;
        private final Runs runs;
        private volatile boolean failed;

        Bent(BakedModel model, BlockState along, BakedModel straight, Runs runs) {
            super(model);
            this.along = along;
            this.straight = straight;
            this.runs = runs;
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter level, BlockPos pos, BlockState state, ModelData data) {
            Plan plan = failed ? null : plan(pos);
            return plan == null ? super.getModelData(level, pos, state, data) : data.derive().with(PLAN, plan).build();
        }

        private @Nullable Plan plan(BlockPos pos) {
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
                return new Plan(pieces, open && index == 0, open && index == (Integer) runs.size().invoke(run) - 1);
            } catch (ReflectiveOperationException | RuntimeException e) {
                failed = true;
                LOGGER.warn("Slash Rails would not say how the track at {} runs: it is drawn flat", pos, e);
                return null;
            }
        }

        @Override
        public List<BakedQuad> getQuads(@Nullable BlockState state, @Nullable Direction side, RandomSource random, ModelData data,
                @Nullable RenderType type) {
            Plan plan = data.get(PLAN);
            if (plan == null)
                return super.getQuads(state, side, random, data, type);
            if (side != null)
                return List.of();
            List<BakedQuad> quads = new ArrayList<>(straight.getQuads(along, null, random, ModelData.EMPTY, type));
            for (Direction each : Direction.values())
                quads.addAll(straight.getQuads(along, each, random, ModelData.EMPTY, type));
            List<BakedQuad> out = new ArrayList<>();
            for (int i = 0; i < plan.pieces().size(); i++) {
                Piece piece = plan.pieces().get(i);
                for (BakedQuad quad : quads)
                    // the beam's two ends are seen only where the run ends
                    if (quad.getDirection() == Direction.NORTH ? plan.first() && i == 0
                            : quad.getDirection() != Direction.SOUTH || plan.last() && i == plan.pieces().size() - 1)
                        out.add(piece.lay(quad));
            }
            return out;
        }

        /** 1.20.1: asked without a word of the place, so for a track that is not bent too: its model's own answer is no. */
        @Override
        public boolean useAmbientOcclusion(BlockState state, RenderType type) {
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

        private Vector3f point(Vector3f model) {
            Vector3f begins = at[0].lerp(at[1], model.x(), new Vector3f());
            return begins.lerp(at[2].lerp(at[3], model.x(), new Vector3f()), model.z()).add(0, model.y(), 0);
        }

        /** A corner of a quad takes this many numbers: its place, its colour, its place in the picture, its light, its normal. */
        private static final int CORNER = 8, PICTURE = 4;

        private static Vector3f corner(int[] quad, int i) {
            return new Vector3f(Float.intBitsToFloat(quad[i * CORNER]), Float.intBitsToFloat(quad[i * CORNER + 1]),
                    Float.intBitsToFloat(quad[i * CORNER + 2]));
        }

        BakedQuad lay(BakedQuad quad) {
            Vector3f across = at[1].sub(at[0], new Vector3f()), along = at[2].sub(at[0], new Vector3f());
            // the mod counts its ribbon's picture from the other side: a mirrored model shows its faces' backs
            boolean mirrored = across.x * along.z - across.z * along.x < 0;
            int[] was = quad.getVertices(), is = new int[was.length];
            for (int i = 0; i < 4; i++) {
                int to = (mirrored ? 3 - i : i) * CORNER;
                System.arraycopy(was, i * CORNER, is, to, CORNER); // (its colour and its glow with it)
                Vector3f place = point(corner(was, i));
                is[to] = Float.floatToRawIntBits(place.x);
                is[to + 1] = Float.floatToRawIntBits(place.y);
                is[to + 2] = Float.floatToRawIntBits(place.z);
                picture(was, i, is, to + PICTURE);
            }
            Direction side = quad.getDirection();
            if (side.getAxis().isHorizontal()) {
                Vector3f out = side.getAxis() == Direction.Axis.X ? across : along;
                float way = side.getAxisDirection().getStep();
                side = Direction.getNearest(out.x * way, 0, out.z * way);
            }
            ForgeHooksClient.fillNormal(is, side);
            return new BakedQuad(is, quad.getTintIndex(), side, quad.getSprite(), quad.isShade(), quad.hasAmbientOcclusion());
        }

        /** Corner {@code i}'s place in the picture: this piece's share of the way from the block's one end to its other. */
        private void picture(int[] quad, int i, int[] into, int at) {
            Vector3f me = corner(quad, i);
            for (int j = 0; j < 4; j++) {
                Vector3f far = corner(quad, j);
                if (Math.abs(far.x() - me.x()) < 1.0E-4F && Math.abs(far.y() - me.y()) < 1.0E-4F && Math.abs(far.z() - me.z()) > 0.5F) {
                    float t = me.z() < far.z() ? from : 1 - to; // how far from this corner's end toward the other's
                    for (int k = 0; k < 2; k++) {
                        float a = Float.intBitsToFloat(quad[i * CORNER + PICTURE + k]), b = Float.intBitsToFloat(quad[j * CORNER + PICTURE + k]);
                        into[at + k] = Float.floatToRawIntBits(a + (b - a) * t);
                    }
                    return;
                }
            }
        }
    }
}
