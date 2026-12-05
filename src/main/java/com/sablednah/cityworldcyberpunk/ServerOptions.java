package com.sablednah.cityworldcyberpunk;

import net.minecraftforge.common.ForgeConfigSpec;

/** The world's choices (config/cityworld_cyberpunk-common.toml), named for what they do. */
public final class ServerOptions {

    private ServerOptions() {
    }

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue PLAYER_STATUES;
    public static final ForgeConfigSpec.DoubleValue STATUE_SIZE;
    public static final ForgeConfigSpec.DoubleValue HOLOGRAPHIC_STATUES;
    public static final ForgeConfigSpec.ConfigValue<java.util.List<? extends String>> STATUE_PLAYERS;
    /** The mod's own two: who ported CityWorld and who wrote it. */
    private static final java.util.List<String> FOUNDERS = java.util.List.of("Sablednah", "echurchill");
    static {
        ForgeConfigSpec.Builder builder = new ForgeConfigSpec.Builder();
        PLAYER_STATUES = builder
                .comment("Player statues: a statue plinth in the city carries a giant figure of someone who has played in this world,",
                        "wearing their skin and named for them. Off: plinths stand empty.")
                .translation("cityworld_cyberpunk.configuration.playerStatues")
                .define("playerStatues", true);
        STATUE_SIZE = builder.comment("How many times life size a statue stands.")
                .translation("cityworld_cyberpunk.configuration.statueSize")
                .defineInRange("statueSize", 6.0, 1.0, 16.0);
        HOLOGRAPHIC_STATUES = builder.comment("The share of statues that are holograms (a figure of blue light) rather than solid.")
                .translation("cityworld_cyberpunk.configuration.holographicStatues")
                .defineInRange("holographicStatues", 0.6, 0.0, 1.0);
        STATUE_PLAYERS = builder
                .comment("Players who have statues here besides those who have played in this world, by Minecraft name.",
                        "(So a new world's statues are not all of its one player.)")
                .translation("cityworld_cyberpunk.configuration.statuePlayers")
                .defineListAllowEmpty("statuePlayers", FOUNDERS, name -> name instanceof String s
                        && s.matches("[A-Za-z0-9_]{1,16}"));
        SPEC = builder.build();
    }

    public static boolean playerStatues() {
        try {
            return PLAYER_STATUES.get();
        } catch (IllegalStateException notYet) {
            return true;
        }
    }

    public static double holographicStatues() {
        try {
            return HOLOGRAPHIC_STATUES.get();
        } catch (IllegalStateException notYet) {
            return 0.6;
        }
    }

    public static java.util.List<String> statuePlayers() {
        try {
            return java.util.List.copyOf(STATUE_PLAYERS.get());
        } catch (IllegalStateException notYet) {
            return FOUNDERS;
        }
    }

    public static double statueSize() {
        try {
            return STATUE_SIZE.get();
        } catch (IllegalStateException notYet) {
            return 6.0;
        }
    }
}
