package com.sablednah.cityworldcyberpunk.client;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity;

import net.minecraft.core.BlockPos;
import com.sablednah.cityworldcyberpunk.platform.ModList;

/**
 * Video on a billboard, through a media mod when the player has one installed (WATERMeDIA): the seam the renderer
 * asks. With no media mod it answers no and the screen shows a picture as any other does; nothing here names the
 * media mod's classes (client/WaterMediaVideo does, and is only loaded when the mod is there).
 *
 * <p>What a screen plays: the address its bottom-left panel holds (a player sets it by using a book on the screen:
 * the first page is the address), or, for a screen of six panels or more and at least two each way, one in six
 * takes an address from {@code config/cityworld_cyberpunk/billboards/videos.txt} (one a line: a URL, or a file
 * under the game folder, and after it the clip's shape if that is not 16:9), choosing among the clips near the
 * screen's own shape: a tall clip on a tall screen.
 */
public final class VideoScreens {

    private VideoScreens() {
    }

    private static Boolean media;
    private static volatile List<String> listed = List.of();
    /** Each listed video's shape (width over height), by its address: 16:9 unless its line says otherwise. */
    private static volatile java.util.Map<String, Float> shapes = java.util.Map.of();
    private static final java.util.regex.Pattern SHAPE = java.util.regex.Pattern
            .compile("^(.*\\S)\\s+(\\d+(?:\\.\\d+)?):(\\d+(?:\\.\\d+)?)$");
    /** How far a screen's shape may be from a video's for it to play there: about a third. */
    private static final double NEAR = 0.3;

    private static boolean media() {
        if (media == null)
            media = ModList.get().isLoaded("watermedia");
        return media;
    }

    /** Whether a media mod is installed: video can play at all. */
    static boolean available() {
        return media();
    }

    /** Reads videos.txt again (with the pictures, when resources load). */
    static void reload() {
        Path file = BillboardAds.folder().resolve("videos.txt");
        try {
            if (!Files.exists(file)) {
                listed = List.of();
                return;
            }
            // a line is an address, and after it (if it is not 16:9) its shape: "video/noodles.mp4 1:1"
            java.util.List<String> addresses = new java.util.ArrayList<>();
            java.util.Map<String, Float> known = new java.util.HashMap<>();
            for (String raw : Files.readAllLines(file, StandardCharsets.UTF_8)) {
                String line = raw.trim();
                if (line.isEmpty() || line.startsWith("#"))
                    continue;
                var m = SHAPE.matcher(line);
                if (m.matches() && Float.parseFloat(m.group(3)) > 0) {
                    line = m.group(1);
                    known.put(line, Float.parseFloat(m.group(2)) / Float.parseFloat(m.group(3)));
                }
                addresses.add(line);
            }
            shapes = java.util.Map.copyOf(known);
            listed = List.copyOf(addresses);
        } catch (Exception e) {
            CyberpunkMod.LOGGER.warn("Billboards: could not read {}: {}", file, e.toString());
            listed = List.of();
        }
    }

    /** Fills the render state with this panel's piece of its screen's video; false when the screen has none to show. */
    static boolean extract(BillboardBlockEntity panel, BlockPos origin, BillboardRenderer.State state, int left, int down,
            int wide, int high) {
        if (!media() || ClientOptions.steady() || panel.getLevel() == null)
            return false;
        String address = panel.getLevel().getBlockEntity(origin) instanceof BillboardBlockEntity first ? first.video() : "";
        if (address.isEmpty()) {
            long h = origin.asLong() * 0xC2B2AE3D27D4EB4FL;
            h ^= h >>> 31;
            if (listed.isEmpty() || wide < 2 || high < 2 || wide * high < 6 || Math.floorMod(h, 6) != 0)
                return false;
            // one of the videos near this screen's shape: a square clip on a square screen, a wide one on a wide
            double shape = Math.log(wide / (double) high);
            java.util.Map<String, Float> known = shapes;
            List<String> all = listed.stream()
                    .filter(a -> Math.abs(Math.log(known.getOrDefault(a, 16F / 9F)) - shape) <= NEAR).toList();
            if (all.isEmpty())
                return false;
            address = all.get((int) Math.floorMod(h >>> 8, (long) all.size()));
        }
        try {
            WaterMediaVideo.Playing playing = WaterMediaVideo.playing(address);
            if (playing == null)
                return false;
            // the whole picture, as a still advert is shown: stretched a little to fit, dark at two edges past that
            float aspect = playing.width() / (float) Math.max(1, playing.height());
            float[] part = BillboardRenderer.fit(state, left, high - 1 - down, wide, high, aspect);
            if (part == null)
                return true; // this panel is in the dark edge beside the video: no picture, and no advert either
            state.texture = playing.texture();
            state.u0 = part[0];
            state.u1 = part[1];
            state.v0 = part[2];
            state.v1 = part[3];
            state.red = state.green = state.blue = 1;
            state.torn = false;
            return true;
        } catch (Throwable t) {
            // a media mod that fails must cost a picture, never the game
            if (media) {
                CyberpunkMod.LOGGER.warn("Billboards: video is off for this session: {}", t.toString());
                media = false;
            }
            return false;
        }
    }

    /** Once a tick, on the client: players nobody is looking at are let go. */
    public static void tick() {
        if (media != null && media)
            try {
                WaterMediaVideo.tick();
            } catch (Throwable t) {
                CyberpunkMod.LOGGER.warn("Billboards: video is off for this session: {}", t.toString());
                media = false;
            }
    }

    /** Every player let go (leaving a world, reloading resources). */
    public static void releaseAll() {
        if (media != null && media)
            try {
                WaterMediaVideo.releaseAll();
            } catch (Throwable t) {
                media = false;
            }
    }
}
