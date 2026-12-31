package com.sablednah.cityworldcyberpunk.client;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

import org.joml.Matrix4f;
import org.joml.Vector3f;

import com.google.gson.JsonDeserializationContext;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.mojang.math.Transformation;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.renderer.block.model.BlockElement;
import net.minecraft.client.renderer.block.model.BlockElementRotation;
import net.minecraft.client.renderer.block.model.BlockModel;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.IModelBuilder;
import net.neoforged.neoforge.client.model.geometry.IGeometryBakingContext;
import net.neoforged.neoforge.client.model.geometry.IGeometryLoader;
import net.neoforged.neoforge.client.model.geometry.SimpleUnbakedGeometry;

/**
 * 1.21.1 and older: a block model whose boxes are turned freely. The game's own reader of models takes a box turned about
 * one axis, by 22.5 or 45 degrees; 1.21.11 takes any turn about all three, and the car shells (models/block/car: parked and
 * wrecked) are made of such boxes. scripts/dialect.py puts those models' boxes under "turned_elements", each written as
 * 1.21.11 writes it, and names this loader. A box is read by the game without its turn, and the turn is put into the
 * model's own rotation as its faces are baked, in the order 1.21.11 applies the two: so the picture on it, its shading and
 * its glow are the game's own work.
 */
public final class TurnedModel extends SimpleUnbakedGeometry<TurnedModel> {

    /** The key the boxes are under, and this loader's name (the same two in scripts/dialect.py). */
    private static final String BOXES = "turned_elements", NAME = "turned";
    /** What a model is turned about by the game: the middle of its block. */
    private static final float MIDDLE = 0.5F;
    /** No turn at all, for a box whose turn is in the model's: the game then leaves the order of its corners as it is. */
    private static final BlockElementRotation STILL = new BlockElementRotation(new Vector3f(), Direction.Axis.Y, 0.0F, false);

    /** One box, and its turn about the block's middle (null: it stands straight). */
    private record Box(BlockElement element, Matrix4f turn) {
    }

    private final List<Box> boxes;

    private TurnedModel(List<Box> boxes) {
        this.boxes = boxes;
    }

    public static void register(ModelEvent.RegisterGeometryLoaders event) {
        event.register(ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, NAME), (IGeometryLoader<TurnedModel>) TurnedModel::read);
    }

    private static TurnedModel read(JsonObject model, JsonDeserializationContext context) throws JsonParseException {
        List<Box> boxes = new ArrayList<>();
        for (JsonElement one : GsonHelper.getAsJsonArray(model, BOXES)) {
            JsonObject box = one.getAsJsonObject().deepCopy();
            Matrix4f turn = box.has("rotation") ? turn(GsonHelper.getAsJsonObject(box, "rotation")) : null;
            box.remove("rotation");
            BlockElement read = context.deserialize(box, BlockElement.class);
            boxes.add(new Box(turn == null ? read
                    : new BlockElement(read.from, read.to, read.faces, STILL, read.shade, read.getFaceData()), turn));
        }
        return new TurnedModel(boxes);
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

    @Override
    protected void addQuads(IGeometryBakingContext owner, IModelBuilder<?> builder, ModelBaker baker,
            Function<Material, TextureAtlasSprite> sprites, ModelState state) {
        for (Box box : boxes) {
            ModelState turned = box.turn == null ? state : with(state, box.turn);
            box.element.faces.forEach((side, face) -> {
                var quad = BlockModel.bakeFace(box.element, face, sprites.apply(owner.getMaterial(face.texture())), side, turned);
                if (face.cullForDirection() == null)
                    builder.addUnculledFace(quad);
                else
                    builder.addCulledFace(Direction.rotate(state.getRotation().getMatrix(), face.cullForDirection()), quad);
            });
        }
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
