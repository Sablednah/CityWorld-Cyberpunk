package com.sablednah.cityworldcyberpunk.platform.client;

import org.joml.Vector3f;
import org.joml.Vector4f;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.core.Vec3i;

/** A face of a model drawn fainter than solid: the game's own way to draw one has no word for that on this line, and Forge's has. */
public final class Quads {

    /** A corner of a face takes this many numbers: its place, its colour, its place in the picture, its light, which way it looks. */
    private static final int CORNER = 8, PICTURE = 4;

    private Quads() {
    }

    public static void put(VertexConsumer to, PoseStack.Pose pose, BakedQuad quad, float red, float green, float blue, float alpha, int light, int overlay) {
        int[] corners = quad.getVertices();
        Vec3i side = quad.getDirection().getNormal();
        Vector3f looks = pose.normal().transform(new Vector3f(side.getX(), side.getY(), side.getZ()));
        for (int at = 0; at < corners.length; at += CORNER) {
            Vector4f place = pose.pose().transform(new Vector4f(number(corners, at), number(corners, at + 1), number(corners, at + 2), 1));
            to.vertex(place.x(), place.y(), place.z(), red, green, blue, alpha, number(corners, at + PICTURE), number(corners, at + PICTURE + 1),
                    overlay, light, looks.x(), looks.y(), looks.z());
        }
    }

    private static float number(int[] corners, int at) {
        return Float.intBitsToFloat(corners[at]);
    }
}
