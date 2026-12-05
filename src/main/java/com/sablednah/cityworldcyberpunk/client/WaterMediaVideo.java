package com.sablednah.cityworldcyberpunk.client;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

import org.watermedia.api.player.MRL;
import org.watermedia.api.player.MediaPlayer;
import org.watermedia.api.player.PlayerAPI;

import com.mojang.blaze3d.platform.GlStateManager;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;

/**
 * The one class that names WATERMeDIA (3.x: org.watermedia.api.player). Loaded only when that mod is installed
 * (VideoScreens guards every call). One player an address, shared by every screen showing it; at most
 * {@link #MOST} at once (the nearest-asked first); silent (no sound engine: a city of screens all talking would
 * be unbearable); let go a few seconds after the last screen showing it leaves view.
 *
 * <p>WATERMeDIA owns the OpenGL texture and may give a new one any frame, so each frame the current one is wrapped
 * as a texture Minecraft's renderer can bind (NeoForge's external texture: it never deletes the name).
 *
 * <p><b>1.21.1:</b> a texture of Minecraft's is an OpenGL name and no more on this line, so the wrapping is a
 * texture that answers with WATERMeDIA's name for its own, and never makes or deletes one.</p>
 */
final class WaterMediaVideo {

    private WaterMediaVideo() {
    }

    /** What a screen draws this frame. */
    record Playing(ResourceLocation texture, int width, int height) {
    }

    private static final int MOST = 3, IDLE_TICKS = 100;

    private static final class Video {
        final MRL mrl;
        final ResourceLocation id;
        final Wrapped texture = new Wrapped();
        MediaPlayer player;
        boolean failed, registered;
        long lastAsked;

        Video(String address, int n) {
            mrl = PlayerAPI.mrl(address);
            id = ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "billboard_video/" + n);
        }
    }

    /** WATERMeDIA's current frame, as a texture of Minecraft's: adopted again whenever the GL name changes. */
    private static final class Wrapped extends AbstractTexture {
        private int adopted, width, height;

        boolean update(MediaPlayer player) {
            int name = (int) player.texture();
            int w = player.width(), h = player.height();
            if (name <= 0 || w <= 0 || h <= 0)
                return false;
            if (name != adopted || w != width || h != height) {
                adopted = name;
                width = w;
                height = h;
                // smooth, and its edge pixels held at the edge: as the later lines' sampler has it
                GlStateManager._bindTexture(name);
                GlStateManager._texParameter(3553, 10242, 33071); // GL_TEXTURE_2D, WRAP_S, CLAMP_TO_EDGE
                GlStateManager._texParameter(3553, 10243, 33071); // WRAP_T
                super.setFilter(true, false);
            }
            return true;
        }

        /** WATERMeDIA's name, which is never this texture's to delete (the id of its own stays unassigned). */
        @Override
        public int getId() {
            return adopted;
        }

        /** Smooth whatever is asked: the game asks every texture drawn as text to be sharp. */
        @Override
        public void setFilter(boolean blur, boolean mipmap) {
            if (adopted > 0)
                super.setFilter(true, false);
        }

        @Override
        public void load(ResourceManager resources) {
        }

        @Override
        public void close() {
            adopted = 0;
        }
    }

    private static final Map<String, Video> VIDEOS = new HashMap<>();
    private static long ticks;
    private static int made;

    /** This frame's picture of the video at an address, or null while it is not ready (or too many are playing). */
    static Playing playing(String address) {
        Video video = VIDEOS.get(address);
        if (video == null) {
            if (VIDEOS.size() >= MOST)
                return null;
            video = new Video(address, made++);
            VIDEOS.put(address, video);
        }
        video.lastAsked = ticks;
        if (video.failed)
            return null;
        if (video.player == null) {
            MRL.Status status = video.mrl.status();
            if (status.failed()) {
                video.failed = true;
                CyberpunkMod.LOGGER.warn("Billboards: cannot play {} ({})", address, status);
                return null;
            }
            if (!status.loaded())
                return null;
            Minecraft minecraft = Minecraft.getInstance();
            Thread renderThread = Thread.currentThread();
            video.player = PlayerAPI.player(video.mrl, () -> PlayerAPI.glEngine(renderThread, minecraft), () -> null);
            if (video.player == null) {
                video.failed = true;
                CyberpunkMod.LOGGER.warn("Billboards: no player for {} (a video needs WATERMeDIA's binaries)", address);
                return null;
            }
            video.player.repeat(true);
            video.player.scale(512, 512);
            video.player.start();
        }
        if (!video.player.canPlay() || !video.texture.update(video.player))
            return null;
        if (!video.registered) {
            Minecraft.getInstance().getTextureManager().register(video.id, video.texture);
            video.registered = true;
        }
        // The picture's own shape, not the texture's: the player fits each side to 512 by itself (scale above), so
        // a 640 by 360 clip arrives as 512 by 360 and a 1280 by 720 one as a square, with the whole frame in it.
        int w = video.player.sourceWidth(), h = video.player.sourceHeight();
        if (w <= 0 || h <= 0) {
            w = video.texture.width;
            h = video.texture.height;
        }
        return new Playing(video.id, w, h);
    }

    static void tick() {
        ticks++;
        for (Iterator<Video> i = VIDEOS.values().iterator(); i.hasNext();) {
            Video video = i.next();
            if (ticks - video.lastAsked > IDLE_TICKS) {
                release(video);
                i.remove();
            }
        }
    }

    static void releaseAll() {
        VIDEOS.values().forEach(WaterMediaVideo::release);
        VIDEOS.clear();
    }

    private static void release(Video video) {
        if (video.player != null)
            video.player.release();
        video.player = null;
        if (video.registered)
            Minecraft.getInstance().getTextureManager().release(video.id);
        else
            video.texture.close();
    }
}
