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
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/** A rat: a body, a head with two ears, four feet and a tail that sways as it runs. */
public class RatModel extends EntityModel<LivingEntityRenderState> {

    public static final ModelLayerLocation LAYER = new ModelLayerLocation(
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "rat"), "main");

    private final ModelPart head, tail;
    private final ModelPart[] feet = new ModelPart[4];

    public RatModel(ModelPart root) {
        super(root);
        head = root.getChild("head");
        tail = root.getChild("tail");
        for (int i = 0; i < 4; i++)
            feet[i] = root.getChild("foot" + i);
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        // a model's y runs down from 24 at the ground; its front is -z
        root.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-2.0F, -3.5F, -3.0F, 4.0F, 3.5F, 7.0F),
                PartPose.offset(0.0F, 23.0F, 0.0F));
        root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 11).addBox(-1.5F, -1.5F, -3.0F, 3.0F, 2.5F, 3.0F)
                .texOffs(12, 11).addBox(-2.5F, -3.0F, -1.0F, 2.0F, 2.0F, 0.5F)
                .texOffs(12, 14).addBox(0.5F, -3.0F, -1.0F, 2.0F, 2.0F, 0.5F)
                .texOffs(18, 11).addBox(-0.5F, -0.2F, -4.0F, 1.0F, 1.0F, 1.0F), PartPose.offset(0.0F, 21.0F, -3.0F));
        root.addOrReplaceChild("tail", CubeListBuilder.create().texOffs(22, 0).addBox(-0.5F, -0.5F, 0.0F, 1.0F, 1.0F, 7.0F),
                PartPose.offset(0.0F, 22.0F, 4.0F));
        float[][] at = { { -1.5F, -2.0F }, { 1.5F, -2.0F }, { -1.5F, 3.0F }, { 1.5F, 3.0F } };
        for (int i = 0; i < 4; i++)
            root.addOrReplaceChild("foot" + i, CubeListBuilder.create().texOffs(0, 17).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 1.0F, 1.0F),
                    PartPose.offset(at[i][0], 23.0F, at[i][1]));
        return LayerDefinition.create(mesh, 64, 32);
    }

    @Override
    public void setupAnim(LivingEntityRenderState state) {
        super.setupAnim(state);
        head.yRot = state.yRot * Mth.DEG_TO_RAD * 0.6F;
        head.xRot = state.xRot * Mth.DEG_TO_RAD * 0.6F;
        float run = state.walkAnimationPos * 1.6F, speed = Math.min(1.0F, state.walkAnimationSpeed);
        tail.yRot = Mth.cos(run * 0.6F) * 0.5F * speed + Mth.cos(state.ageInTicks * 0.08F) * 0.08F;
        for (int i = 0; i < 4; i++)
            feet[i].xRot = Mth.cos(run + (i == 0 || i == 3 ? 0 : Mth.PI)) * 0.9F * speed;
    }
}
