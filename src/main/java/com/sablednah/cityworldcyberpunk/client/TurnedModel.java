package com.sablednah.cityworldcyberpunk.client;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.jetbrains.annotations.Nullable;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import com.google.gson.JsonArray;
import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.mojang.math.Transformation;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.BlockElement;
import net.minecraft.client.renderer.block.model.BlockElementFace;
import net.minecraft.client.renderer.block.model.BlockElementRotation;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.Direction;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.Mth;

/**
 * 1.21.1 and older, on Fabric (this line's own: the NeoForge line's is a model loader, which Fabric has not): what the mod's
 * models say that the game's own reader of models does not know. A box turned freely, as the car shells' are
 * (models/block/car: parked and wrecked): the game takes a box turned about one axis, by 22.5 or 45 degrees; 1.21.11 takes
 * any turn about all three. scripts/dialect.py puts those models' boxes under "turned_elements", each written as 1.21.11
 * writes it. And a box that glows ("neoforge_data", 1.21.11's "light_emission"). mixin/client/BlockModelReaderMixin has the
 * reader ask {@link #read}, and BlockModelMixin puts a box's turn into the model's own rotation as its faces are baked, in
 * the order 1.21.11 applies the two: so the picture on it and its shading are the game's own work.
 */
public final class TurnedModel {

    /** The key the turned boxes are under, and the one a box's glow is under (scripts/dialect.py writes both). */
    private static final String BOXES = "turned_elements", GLOW = "neoforge_data";
    /** The loader those models name on NeoForge: which mod's they are (CityWorld: City Kit reads its own, by this same way). */
    private static final String LOADER = CyberpunkMod.MODID + ":turned";
    /** What a model is turned about by the game: the middle of its block. */
    private static final float MIDDLE = 0.5F;
    /** No turn at all, for a box whose turn is in the model's: the game then leaves the order of its corners as it is. */
    private static final BlockElementRotation STILL = new BlockElementRotation(new Vector3f(), Direction.Axis.Y, 0.0F, false);
    /** Where a face's own light is among the numbers of each of its four corners, and how many those are. */
    private static final int LIGHT = 6, CORNER = 8;

    private TurnedModel() {
    }

    /** One box, its turn about the block's middle (null: it stands straight, or as the game turns it) and its own light. */
    private static final class Box extends BlockElement {

        private final @Nullable Matrix4f turn;
        private final int light;

        private Box(Vector3f from, Vector3f to, Map<Direction, BlockElementFace> faces, @Nullable BlockElementRotation rotation,
                boolean shade, @Nullable Matrix4f turn, int light) {
            super(from, to, faces, rotation, shade);
            this.turn = turn;
            this.light = light;
        }
    }

    /** The boxes of a model: those the game read ("elements"), and those only this reads. */
    public static List<BlockElement> read(JsonObject model, JsonDeserializationContext context, List<BlockElement> plain) {
        if (LOADER.equals(GsonHelper.getAsString(model, "loader", ""))) {
            List<BlockElement> boxes = new ArrayList<>(plain);
            for (JsonElement one : GsonHelper.getAsJsonArray(model, BOXES)) {
                JsonObject box = one.getAsJsonObject().deepCopy();
                Matrix4f turn = box.has("rotation") ? turn(GsonHelper.getAsJsonObject(box, "rotation")) : null;
                box.remove("rotation");
                boxes.add(box(context.deserialize(box, BlockElement.class), turn, light(box)));
            }
            return boxes;
        }
        if (!model.has("elements"))
            return plain;
        JsonArray written = GsonHelper.getAsJsonArray(model, "elements");
        List<BlockElement> boxes = plain;
        for (int i = 0; i < plain.size(); i++) {
            int light = light(written.get(i).getAsJsonObject());
            if (light == 0)
                continue;
            if (boxes == plain)
                boxes = new ArrayList<>(plain);
            boxes.set(i, box(plain.get(i), null, light));
        }
        return boxes;
    }

    private static BlockElement box(BlockElement read, @Nullable Matrix4f turn, int light) {
        return turn == null && light == 0 ? read
                : new Box(read.from, read.to, read.faces, turn == null ? read.rotation : STILL, read.shade, turn, light);
    }

    /** The light a box gives itself, as the game packs the two kinds; 0: none. */
    private static int light(JsonObject box) {
        if (!box.has(GLOW))
            return 0;
        JsonObject glow = GsonHelper.getAsJsonObject(box, GLOW);
        return LightTexture.pack(GsonHelper.getAsInt(glow, "block_light", 0), GsonHelper.getAsInt(glow, "sky_light", 0));
    }

    /** A box's turn as 1.21.11 reads it (about x, then y, then z; or about one axis), made one about the block's middle. */
    private static Matrix4f turn(JsonObject rotation) {
        float x = GsonHelper.getAsFloat(rotation, "x", 0.0F), y = GsonHelper.getAsFloat(rotation, "y", 0.0F),
                z = GsonHelper.getAsFloat(rotation, "z", 0.0F);
        if (rotation.has("axis")) {
            float angle = GsonHelper.getAsFloat(rotation, "angle");
            switch (GsonHelper.getAsString(rotation, "axis")) {
                case "x" -> x = angle;
                case "y" -> y = angle;
                case "z" -> z = angle;
                default -> throw new JsonParseException("Invalid rotation axis in " + rotation);
            }
        }
        if (GsonHelper.getAsBoolean(rotation, "rescale", false))
            throw new JsonParseException("A turned box is not rescaled: " + rotation);
        var origin = GsonHelper.getAsJsonArray(rotation, "origin");
        // from the block's middle to what it turns about
        Vector3f about = new Vector3f(origin.get(0).getAsFloat(), origin.get(1).getAsFloat(), origin.get(2).getAsFloat())
                .div(16.0F).sub(MIDDLE, MIDDLE, MIDDLE);
        return new Matrix4f().translate(about)
                .mul(new Matrix4f().rotationZYX(z * Mth.DEG_TO_RAD, y * Mth.DEG_TO_RAD, x * Mth.DEG_TO_RAD))
                .translate(about.negate(new Vector3f()));
    }

    /** How a box of that model is to be turned: as the model is, with the box's own turn before that. */
    public static ModelState state(BlockElement box, ModelState state) {
        return box instanceof Box ours && ours.turn != null ? with(state, ours.turn) : state;
    }

    /** A face of that box, with the light the box gives it. */
    public static BakedQuad lit(BlockElement box, BakedQuad face) {
        if (box instanceof Box ours && ours.light != 0)
            for (int corner = 0; corner < 4; corner++)
                face.getVertices()[corner * CORNER + LIGHT] = ours.light;
        return face;
    }

    /** Whether a face has a light of its own. (The game leaves none on those it bakes.) */
    public static boolean glows(BakedQuad face) {
        return face.getVertices()[LIGHT] != 0;
    }

    /** The model's own rotation with a box's turn before it. */
    private static ModelState with(ModelState state, Matrix4f turn) {
        Transformation both = new Transformation(new Matrix4f(state.getRotation().getMatrix()).mul(turn));
        return new ModelState() {
            @Override
            public Transformation getRotation() {
                return both;
            }
        };
    }
}
