package com.sablednah.cityworldcyberpunk.client;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

import org.watermedia.api.player.MRL;
import org.watermedia.api.player.MediaPlayer;
import org.watermedia.api.player.PlayerAPI;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.GpuFormat;
import com.mojang.renderpearl.api.device.GpuDevice;
import com.mojang.renderpearl.api.textures.FilterMode;
import com.mojang.renderpearl.api.textures.GpuTexture;
import com.mojang.renderpearl.backend.opengl.FrameBufferCache;
import com.mojang.renderpearl.backend.opengl.GlTexture;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.Identifier;

/**
 * The one class that names WATERMeDIA (3.x: org.watermedia.api.player). Loaded only when that mod is installed
 * (VideoScreens guards every call). One player an address, shared by every screen showing it; at most
 * {@link #MOST} at once (the nearest-asked first); silent (no sound engine: a city of screens all talking would
 * be unbearable); let go a few seconds after the last screen showing it leaves view.
 *
 * <p>WATERMeDIA owns the OpenGL texture and may give a new one any frame, so each frame the current one is wrapped
 * as a texture Minecraft's renderer can bind (NeoForge's external texture: it never deletes the name).
 */
final class WaterMediaVideo {

    private WaterMediaVideo() {
    }

    /** What a screen draws this frame. */
    record Playing(Identifier texture, int width, int height) {
    }

    private static final int MOST = 3, IDLE_TICKS = 100;

    private static final class Video {
        final MRL mrl;
        final Identifier id;
        final Wrapped texture = new Wrapped();
        MediaPlayer player;
        boolean failed, registered;
        long lastAsked;

        Video(String address, int n) {
            mrl = PlayerAPI.mrl(address);
            id = Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "billboard_video/" + n);
        }
    }

    /** WATERMeDIA's current frame, as a texture of Minecraft's: adopted again whenever the GL name changes. */
    private static final class Wrapped extends AbstractTexture {
        private int adopted, width, height;

        Wrapped() {
            sampler = RenderSystem.getSamplerCache().getClampToEdge(FilterMode.LINEAR);
        }

        boolean update(MediaPlayer player) {
            int name = (int) player.texture();
            int w = player.width(), h = player.height();
            if (name <= 0 || w <= 0 || h <= 0)
                return false;
            if (name != adopted || w != width || h != height) {
                // 26.x: NeoForge's GlDevice.createExternalTexture is gone and the OpenGL device is no longer a public
                // class, so the wrapping is done here (External, below); only ever on the OpenGL backend.
                GpuDevice device = RenderSystem.getDevice();
                if (!"OpenGL".equals(device.getDeviceInfo().backendName()))
                    return false;
                if (textureView != null)
                    textureView.close();
                texture = new External(GpuTexture.USAGE_TEXTURE_BINDING, "billboard video " + name,
                        GpuFormat.RGBA8_UNORM, w, h, name);
                textureView = device.createTextureView(texture);
                adopted = name;
                width = w;
                height = h;
            }
            return true;
        }

        @Override
        public void close() {
            if (textureView != null)
                textureView.close();
            textureView = null;
            texture = null;
            adopted = 0;
        }
    }

    /**
     * 26.x: an OpenGL texture that is somebody else's (WATERMeDIA's), for Minecraft's renderer to bind. Closing it,
     * or the last view of it, never deletes the name: what NeoForge's external texture was on 1.21.x.
     */
    private static final class External extends GlTexture {
        External(int usage, String label, GpuFormat format, int width, int height, int name) {
            // never drawn into, so the frame buffer cache it must be given is one of its own and stays empty
            super(usage, label, format, width, height, 1, 1, name, new FrameBufferCache());
        }

        @Override
        public void close() {
            closed = true;
        }

        @Override
        public void addViews() {
        }

        @Override
        public void removeViews() {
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
