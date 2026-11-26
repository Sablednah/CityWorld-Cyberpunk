package com.sablednah.cityworldcyberpunk.client;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.block.BillboardBlockEntity;

import net.minecraft.core.BlockPos;
import net.neoforged.fml.ModList;

/**
 * Video on a billboard, through a media mod when the player has one installed (WATERMeDIA): the seam the renderer
 * asks. With no media mod it answers no and the screen shows a picture as any other does; nothing here names the
 * media mod's classes (client/WaterMediaVideo does, and is only loaded when the mod is there).
 *
 * <p>What a screen plays: the address its bottom-left panel holds (a player sets it by using a book on the screen:
 * the first page is the address), or, for a screen at least three panels wide, one in six takes an address from
 * {@code config/cityworld_cyberpunk/billboards/videos.txt} (one a line: a URL, or a file under the game folder).
 */
public final class VideoScreens {

    private VideoScreens() {
    }

    private static Boolean media;
    private static volatile List<String> listed = List.of();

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
            listed = Files.readAllLines(file, StandardCharsets.UTF_8).stream().map(String::trim)
                    .filter(line -> !line.isEmpty() && !line.startsWith("#")).toList();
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
            List<String> all = listed;
            long h = origin.asLong() * 0xC2B2AE3D27D4EB4FL;
            h ^= h >>> 31;
            if (all.isEmpty() || wide < 3 || Math.floorMod(h, 6) != 0)
                return false;
            address = all.get((int) Math.floorMod(h >>> 8, (long) all.size()));
        }
        try {
            WaterMediaVideo.Playing playing = WaterMediaVideo.playing(address);
            if (playing == null)
                return false;
            // the middle of the picture, as much as the screen's shape shows
            float shape = wide / (float) high, aspect = playing.width() / (float) Math.max(1, playing.height());
            float cu = Math.min(1, shape / aspect), cv = Math.min(1, aspect / shape);
            state.texture = playing.texture();
            state.u0 = 0.5F - cu / 2 + cu * left / wide;
            state.u1 = 0.5F - cu / 2 + cu * (left + 1) / wide;
            state.v0 = 0.5F - cv / 2 + cv * (high - 1 - down) / high;
            state.v1 = 0.5F - cv / 2 + cv * (high - down) / high;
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
