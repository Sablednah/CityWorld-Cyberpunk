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
 * A hover car: a long low body a hand's width off the ground, a wedge of a nose, a glazed cabin set back on it and
 * four lift pads underneath. Its skin (scripts/creatures.py) is laid out for these boxes; its front is -z.
 */
public class HoverCarModel extends EntityModel<HoverCarRenderer.State> {

    public static final ModelLayerLocation LAYER = new ModelLayerLocation(
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "hover_car"), "main");

    public HoverCarModel(ModelPart root) {
        super(root);
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        // y runs down from 24 at the ground: the body's underside is four above it
        root.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-15.0F, -7.0F, -26.0F, 30.0F, 7.0F, 52.0F),
                PartPose.offset(0.0F, 20.0F, 0.0F));
        root.addOrReplaceChild("cabin", CubeListBuilder.create().texOffs(0, 60).addBox(-12.0F, -8.0F, -8.0F, 24.0F, 8.0F, 26.0F),
                PartPose.offset(0.0F, 13.0F, 0.0F));
        root.addOrReplaceChild("nose", CubeListBuilder.create().texOffs(110, 60).addBox(-13.0F, -3.0F, -14.0F, 26.0F, 3.0F, 14.0F),
                PartPose.offsetAndRotation(0.0F, 13.0F, -8.0F, 0.18F, 0.0F, 0.0F));
        float[][] pads = { { -13.0F, -19.0F }, { 13.0F, -19.0F }, { -13.0F, 19.0F }, { 13.0F, 19.0F } };
        for (int i = 0; i < 4; i++)
            root.addOrReplaceChild("pad" + i, CubeListBuilder.create().texOffs(0, 96).addBox(-3.0F, 0.0F, -6.0F, 6.0F, 3.0F, 12.0F),
                    PartPose.offset(pads[i][0], 20.0F, pads[i][1]));
        return LayerDefinition.create(mesh, 256, 128);
    }
}
