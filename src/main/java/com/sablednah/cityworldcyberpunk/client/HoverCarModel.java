package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.Identifier;

/**
 * A hover car, the size of a car: two and a quarter blocks wide, four and a quarter long, not quite two high, a
 * hand's width off the ground on four lift pads. Its cabin is hollow (a floor, doors to the sill, a dash, two
 * seats, four pillars and a roof), so its riders sit inside it and look out through the glass, which is a second
 * model drawn see-through over this one (owner, 2026-11-27: "little small ... your head pokes out - you're not
 * 'inside' it. might need windows"). Boxes only: the owner means to remodel it, and wanted its size and its
 * inside right first. Its skins (scripts/creatures.py) are laid out for these boxes; its front is -z.
 */
public class HoverCarModel extends EntityModel<HoverCarRenderer.State> {

    public static final ModelLayerLocation LAYER = new ModelLayerLocation(
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "hover_car"), "main");
    public static final ModelLayerLocation GLASS = new ModelLayerLocation(
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "hover_car"), "glass");

    public HoverCarModel(ModelPart root) {
        super(root);
    }

    /** A box by its low corner, {@code y} measured UP from the ground in sixteenths (a model's own y runs down from 24). */
    private static void box(PartDefinition root, String name, int u, int v, float x, float y, float z, float w, float h,
            float d) {
        root.addOrReplaceChild(name, CubeListBuilder.create().texOffs(u, v).addBox(x, 24 - y - h, z, w, h, d), PartPose.ZERO);
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        box(root, "pan", 0, 0, -18, 4, -34, 36, 2, 68);
        box(root, "nose", 0, 72, -18, 6, -34, 36, 7, 22);
        box(root, "tail", 120, 72, -18, 6, 22, 36, 9, 12);
        box(root, "roof", 0, 104, -17, 28, -12, 34, 2, 34);
        box(root, "door_left", 140, 104, -18, 6, -12, 2, 9, 34);
        box(root, "door_right", 140, 104, 16, 6, -12, 2, 9, 34);
        box(root, "dash", 0, 142, -16, 6, -12, 32, 9, 2);
        box(root, "bulkhead", 0, 142, -16, 6, 20, 32, 9, 2);
        int pillar = 0;
        for (float x : new float[] { -17, 15 })
            for (float z : new float[] { -12, 20 })
                box(root, "pillar" + pillar++, 72, 142, x, 15, z, 2, 13, 2);
        box(root, "seat_left", 84, 142, -14, 6, 2, 12, 2, 12);
        box(root, "seat_right", 84, 142, 2, 6, 2, 12, 2, 12);
        box(root, "back_left", 0, 156, -14, 8, 13, 12, 11, 2);
        box(root, "back_right", 0, 156, 2, 8, 13, 12, 11, 2);
        box(root, "yoke", 32, 156, -10, 13, -9, 4, 2, 1);
        int pad = 0;
        for (float x : new float[] { -16, 10 })
            for (float z : new float[] { -28, 16 })
                box(root, "pad" + pad++, 48, 158, x, 1, z, 6, 3, 12);
        return LayerDefinition.create(mesh, 256, 256);
    }

    /** The glass: a windscreen on the dash, a rear window, one long pane each side, between the sills and the roof. */
    public static LayerDefinition createGlassLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        box(root, "windscreen", 0, 0, -15, 15, -11.5F, 30, 13, 1);
        box(root, "rear", 0, 0, -15, 15, 20.5F, 30, 13, 1);
        box(root, "side_left", 0, 16, -17.5F, 15, -10, 1, 13, 30);
        box(root, "side_right", 0, 16, 16.5F, 15, -10, 1, 13, 30);
        return LayerDefinition.create(mesh, 128, 64);
    }
}
