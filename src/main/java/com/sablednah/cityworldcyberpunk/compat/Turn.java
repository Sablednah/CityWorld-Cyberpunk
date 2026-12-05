package com.sablednah.cityworldcyberpunk.compat;

import net.minecraft.commands.arguments.EntityAnchorArgument;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * 1.21.1: turning a player to face a way, the pitch left as it is. Later lines have a packet for it
 * ({@code ServerPlayer.forceSetRotation}); this one does not, and a teleport would take a rider out of their seat.
 * What it has is "look at that point", which the client answers by turning: so the player is told to look at a
 * point a long way off the way they are to face, as high or low as they were already looking. (A long way, so that
 * the little the client's place for the player differs from the server's does not show in the angle.)
 */
public final class Turn {

    private Turn() {
    }

    public static void face(ServerPlayer player, float yaw) {
        float pitch = Mth.clamp(player.getXRot(), -89.0F, 89.0F);
        Vec3 eye = player.getEyePosition();
        player.lookAt(EntityAnchorArgument.Anchor.EYES, eye.add(Vec3.directionFromRotation(pitch, yaw).scale(1000)));
    }
}
