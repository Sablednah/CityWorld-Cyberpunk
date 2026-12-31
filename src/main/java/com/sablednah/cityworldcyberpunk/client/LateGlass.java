package com.sablednah.cityworldcyberpunk.client;

import java.util.ArrayList;
import java.util.List;

import org.joml.Matrix3f;
import org.joml.Matrix4f;

import com.mojang.blaze3d.vertex.PoseStack;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import com.sablednah.cityworldcyberpunk.platform.client.RenderLevelStageEvent;

/**
 * 1.21.1: a vehicle's windows, drawn after everything solid. Nothing on this Minecraft line draws one model after the
 * others for the asking (the later lines' {@code order(1)}): what an entity draws is drawn as it is met, and a rider
 * met after their car would be cut out by its glass. So the glass is only noted down, where and how it is to be drawn,
 * and the notes are drawn once every entity has been (the level renderer's "after entities" stage). As CityWorld:
 * Cyberpunk does it on this line.
 */
public final class LateGlass {

    private LateGlass() {
    }

    /** One vehicle's glass, waiting: the model, what poses it, its picture, and where the vehicle stood in the picture. */
    private record Pane(EntityModel<?> model, Runnable posed, ResourceLocation texture, Matrix4f pose, Matrix3f normal, int light,
            int overlay) {
    }

    private static final List<Pane> LATER = new ArrayList<>();

    /** Notes a vehicle's glass down (or draws it now, with a shader pack in use: {@link Shaders}). */
    static void add(EntityModel<?> model, Runnable posed, ResourceLocation texture, PoseStack pose, MultiBufferSource buffers,
            int light, int overlay) {
        if (Shaders.active()) {
            // a shader pack draws see-through things in a pass of its own, after the solid ones, and draws every entity
            // again for its shadows with another camera: a pane noted then lands in the sky, so it is drawn now
            posed.run();
            model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityTranslucent(texture)), light, overlay, 1.0F, 1.0F, 1.0F, 1.0F);
            return;
        }
        LATER.add(new Pane(model, posed, texture, new Matrix4f(pose.last().pose()), new Matrix3f(pose.last().normal()), light, overlay));
    }

    /** Every pane noted down this frame, drawn over the entities already drawn (CyberpunkClient listens). */
    static void draw(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES || LATER.isEmpty())
            return;
        MultiBufferSource.BufferSource buffers = Minecraft.getInstance().renderBuffers().bufferSource();
        PoseStack pose = new PoseStack();
        // (this pass of the game's because it writes no depth: the level's water, ice and stained glass are drawn after this
        // stage, and with entityTranslucent none of them was to be seen through a window)
        for (Pane pane : LATER) {
            pane.posed().run();
            pose.last().pose().set(pane.pose());
            pose.last().normal().set(pane.normal());
            pane.model().renderToBuffer(pose, buffers.getBuffer(RenderType.entityNoOutline(pane.texture())), pane.light(),
                    pane.overlay(), 1.0F, 1.0F, 1.0F, 1.0F);
        }
        LATER.clear();
        buffers.endLastBatch();
    }

    /** To be told each stage of the level's drawing. */
    public static void listen() {
        com.sablednah.cityworldcyberpunk.platform.MinecraftForge.EVENT_BUS.addListener(com.sablednah.cityworldcyberpunk.platform.EventPriority.NORMAL, false, RenderLevelStageEvent.class, LateGlass::draw);
    }
}
