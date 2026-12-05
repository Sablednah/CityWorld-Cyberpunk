package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import com.sablednah.cityworldcyberpunk.entity.RatEntity;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** A rat: a body, a head with two ears, four feet and a tail that sways as it runs. */
public class RatModel extends HierarchicalModel<RatEntity> {

    public static final ModelLayerLocation LAYER = new ModelLayerLocation(
            ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "rat"), "main");

    private final ModelPart root, body, head, tail;
    private final ModelPart[] feet = new ModelPart[4];

    public RatModel(ModelPart root) {
        this.root = root;
        body = root.getChild("body");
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
    public ModelPart root() {
        return root;
    }

    // 1.21.1: a model is posed from the creature itself on this line (there are no render states): what the later
    // lines read from the rat's state is read here from the rat and from what the renderer hands over. The names
    // below are the state's, so the pose reads as it does there.
    @Override
    public void setupAnim(RatEntity rat, float walkAnimationPos, float walkAnimationSpeed, float ageInTicks, float yRot,
            float xRot) {
        root.getAllParts().forEach(ModelPart::resetPose);
        boolean curled = rat.isCurled(), standing = rat.isStanding();
        for (ModelPart foot : feet)
            foot.visible = !curled;
        if (curled) {
            // curled up asleep: its nose tucked round to one side, its tail wrapped round to meet it, its feet under it
            head.yRot = 1.35F;
            head.xRot = 0.25F;
            head.x = 1.2F;
            head.z = -2.2F;
            head.y = 21.8F;
            tail.yRot = 2.5F;
            tail.x = 1.0F;
            return;
        }
        if (standing) {
            // up on its hind legs: the body tipped up about its haunches, the head on top of it, the front paws held up
            body.xRot = -1.2F;
            body.y = 19.3F;
            head.y = 15.4F;
            head.z = 0.4F;
            head.yRot = yRot * Mth.DEG_TO_RAD * 0.8F;
            head.xRot = xRot * Mth.DEG_TO_RAD * 0.6F + 0.15F;
            tail.yRot = Mth.cos(ageInTicks * 0.08F) * 0.15F;
            feet[0].y = feet[1].y = 17.6F;
            feet[0].z = feet[1].z = -1.4F;
            feet[0].xRot = feet[1].xRot = -0.6F + Mth.cos(ageInTicks * 0.2F) * 0.1F;
            return;
        }
        head.yRot = yRot * Mth.DEG_TO_RAD * 0.6F;
        head.xRot = xRot * Mth.DEG_TO_RAD * 0.6F;
        float run = walkAnimationPos * 1.6F, speed = Math.min(1.0F, walkAnimationSpeed);
        tail.yRot = Mth.cos(run * 0.6F) * 0.5F * speed + Mth.cos(ageInTicks * 0.08F) * 0.08F;
        for (int i = 0; i < 4; i++)
            feet[i].xRot = Mth.cos(run + (i == 0 || i == 3 ? 0 : Mth.PI)) * 0.9F * speed;
    }
}
