package com.sablednah.cityworldcyberpunk.client;

import com.sablednah.cityworldcyberpunk.platform.ForgeConfigSpec;

/**
 * The client's own choices. One so far, named for what it does: steady lights. Some of the city's lights flicker and
 * blink (a failing tube, a crane's lamp, a faulty screen); with this on they hold still and screens show one frame,
 * for anyone a flashing light troubles.
 */
public final class ClientOptions {

    private ClientOptions() {
    }

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue STEADY_LIGHTS;
    public static final ForgeConfigSpec.DoubleValue CHEMICAL_SIGHT;
    static {
        ForgeConfigSpec.Builder builder = new ForgeConfigSpec.Builder();
        STEADY_LIGHTS = builder
                .comment("Steady lights: no flickering tubes, blinking lamps or faulty screens, and billboards hold one frame.",
                        "For anyone a flashing light troubles. Changing it reloads the game's resources.")
                .translation("cityworld_cyberpunk.configuration.steadyLights")
                .define("steadyLights", false);
        CHEMICAL_SIGHT = builder
                .comment("How far you see with your head under a chemical, in blocks.")
                .translation("cityworld_cyberpunk.configuration.chemicalSight")
                .defineInRange("chemicalSight", 8.0, 1.0, 256.0);
        SPEC = builder.build();
    }

    private static volatile Boolean loaded;

    /** Whether lights hold still. False until the config has been read. */
    public static boolean steady() {
        Boolean value = loaded;
        if (value == null) {
            try {
                value = loaded = STEADY_LIGHTS.get();
            } catch (IllegalStateException notYet) {
                return false;
            }
        }
        return value;
    }

    /** How far the eye reaches under a chemical, in blocks (asked once a frame there). */
    public static float chemicalSight() {
        try {
            return CHEMICAL_SIGHT.get().floatValue();
        } catch (IllegalStateException notYet) {
            return 8.0F;
        }
    }

    /** The config was read or changed: the answer above is read again. */
    public static void changed() {
        loaded = null;
    }
}
