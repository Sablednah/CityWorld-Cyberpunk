package com.sablednah.cityworldcyberpunk.platform.client;

import org.joml.Vector3f;

import net.minecraft.core.Direction;

/** What Forge has at hand for whoever makes faces of a model himself. */
public final class ForgeHooksClient {

    /** A corner of a face takes this many numbers, and the last of them is which way it looks. */
    private static final int CORNER = 8, NORMAL = 7;

    private ForgeHooksClient() {
    }

    /** Writes into a face's four corners which way it looks, by where they stand (across its two diagonals). */
    public static void fillNormal(int[] face, Direction side) {
        Vector3f one = corner(face, 3).sub(corner(face, 1)), other = corner(face, 2).sub(corner(face, 0));
        Vector3f looks = other.cross(one).normalize();
        int packed = part(looks.x()) | part(looks.y()) << 8 | part(looks.z()) << 16;
        for (int i = 0; i < 4; i++)
            face[i * CORNER + NORMAL] = packed;
    }

    private static int part(float share) {
        return (byte) Math.round(share * 127) & 0xFF;
    }

    private static Vector3f corner(int[] face, int i) {
        return new Vector3f(Float.intBitsToFloat(face[i * CORNER]), Float.intBitsToFloat(face[i * CORNER + 1]),
                Float.intBitsToFloat(face[i * CORNER + 2]));
    }
}
