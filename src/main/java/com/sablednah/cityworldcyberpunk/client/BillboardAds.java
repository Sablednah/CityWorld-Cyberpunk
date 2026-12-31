package com.sablednah.cityworldcyberpunk.client;

import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.stream.Stream;

import javax.imageio.ImageIO;
import javax.imageio.ImageReader;
import javax.imageio.metadata.IIOMetadataNode;
import javax.imageio.stream.ImageInputStream;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.NativeImage;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.profiling.ProfilerFiller;
import com.sablednah.cityworldcyberpunk.platform.FMLPaths;

/**
 * The pictures a billboard can show, read when resources load (F3+T reads them again):
 * <ul>
 * <li><b>Drawn animations</b>: {@code assets/<namespace>/billboards/<name>.json} names a texture that holds the
 * frames in a grid ({@code texture}, {@code frame_width}, {@code frame_height}, {@code columns}, {@code frames},
 * {@code frame_ms}). The mod's own are written by scripts/billboards.py; a resource pack adds more.</li>
 * <li><b>GIFs and stills</b>: any {@code .gif}, {@code .png} or {@code .jpg} under a resource pack's
 * {@code assets/<namespace>/billboards/}, and any dropped in the game's
 * {@code config/cityworld_cyberpunk/billboards/} folder. Each is read here, scaled down and laid out as a grid of
 * frames on a texture of its own; a long one keeps every n-th frame.</li>
 * </ul>
 * A screen takes a picture close to its own shape (a wide board a wide picture) and shows the middle of it.
 */
public final class BillboardAds extends SimplePreparableReloadListener<List<BillboardAds.Loaded>> {

    /** One picture: its texture, a grid of frames each frameW by frameH, shown frameMs each. */
    public record Ad(String name, ResourceLocation texture, int frameW, int frameH, int columns, int rows, int frames, int frameMs) {
        public float aspect() {
            return frameW / (float) frameH;
        }
    }

    /** A picture read off the render thread: an ad, and the image still to become its texture (null: a resource's own). */
    record Loaded(Ad ad, NativeImage image) {
    }

    private static final int MAX_FRAME = 256, MAX_GRID = 2048, MAX_FRAMES = 64, MAX_FILES = 48;
    private static volatile List<Ad> ads = List.of();
    private static final List<ResourceLocation> OWNED = new ArrayList<>();

    public static List<Ad> ads() {
        return ads;
    }

    /**
     * How many times a picture is shown on a screen {@code wide} by {@code high}: so many side by side, so many one
     * above another (one of the two is 1). A long screen shows its advert twice over rather than a strip out of
     * the middle of it: whole copies of whole cells, as near the picture's own shape as the screen divides.
     */
    public static int[] copies(Ad ad, int wide, int high) {
        double shape = wide / (double) high;
        boolean across = shape > ad.aspect();
        int length = across ? wide : high, best = 1;
        double least = Double.MAX_VALUE;
        for (int n = 1; n <= length; n++) {
            if (length % n != 0)
                continue;
            double off = Math.abs(Math.log((across ? shape / n : shape * n) / ad.aspect()));
            if (off < least - 1e-9) {
                least = off;
                best = n;
            }
        }
        return across ? new int[] { best, 1 } : new int[] { 1, best };
    }

    /** How far a picture's shape is from the part of the screen one copy of it gets (0: the same shape). */
    private static double misfit(Ad ad, int wide, int high) {
        int[] n = copies(ad, wide, high);
        return Math.abs(Math.log((wide / (double) n[0]) / (high / (double) n[1]) / ad.aspect()));
    }

    /**
     * The picture for a screen {@code wide} by {@code high}: one of those nearest its shape (shown once, or
     * several times over on a long screen: {@link #copies}), chosen by {@code seed} (the screen's place) and
     * stepped on by {@code step}. Null when there are none.
     */
    public static Ad pick(int wide, int high, long seed, int step) {
        List<Ad> all = ads;
        if (all.isEmpty())
            return null;
        double best = Double.MAX_VALUE;
        for (Ad ad : all)
            best = Math.min(best, misfit(ad, wide, high));
        // everything within a fifth of the nearest's fit: a 4x2 board takes any wide picture, not one alone
        List<Ad> fits = new ArrayList<>();
        for (Ad ad : all)
            if (misfit(ad, wide, high) <= best + 0.2)
                fits.add(ad);
        long h = seed * 0x9E3779B97F4A7C15L;
        h ^= h >>> 29;
        return fits.get((int) Math.floorMod(h + step, (long) fits.size()));
    }

    public static Path folder() {
        return FMLPaths.CONFIGDIR.get().resolve(CyberpunkMod.MODID).resolve("billboards");
    }

    @Override
    protected List<Loaded> prepare(ResourceManager resources, ProfilerFiller profiler) {
        List<Loaded> out = new ArrayList<>();
        VideoScreens.reload();
        resources.listResources("billboards", id -> id.getPath().endsWith(".json")).forEach((id, resource) -> {
            try (var reader = new InputStreamReader(resource.open(), StandardCharsets.UTF_8)) {
                JsonObject json = JsonParser.parseReader(reader).getAsJsonObject();
                int frames = Math.max(1, GsonHelper.getAsInt(json, "frames", 1));
                int columns = Math.max(1, GsonHelper.getAsInt(json, "columns", 1));
                ResourceLocation texture = ResourceLocation.parse(GsonHelper.getAsString(json, "texture"));
                out.add(new Loaded(new Ad(id.toString(), texture, GsonHelper.getAsInt(json, "frame_width"),
                        GsonHelper.getAsInt(json, "frame_height"), columns, (frames + columns - 1) / columns, frames,
                        Math.max(50, GsonHelper.getAsInt(json, "frame_ms", 100))), null));
            } catch (RuntimeException | IOException e) {
                CyberpunkMod.LOGGER.warn("Billboards: could not read {}: {}", id, e.toString());
            }
        });
        int[] files = { 0 };
        resources.listResources("billboards", id -> picture(id.getPath())).forEach((id, resource) -> {
            // a drawn animation's own texture lives under textures/, so anything here is a picture to read
            if (files[0]++ < MAX_FILES)
                try (InputStream in = resource.open()) {
                    Loaded one = read(in, id.toString());
                    if (one != null)
                        out.add(one);
                } catch (RuntimeException | IOException e) {
                    CyberpunkMod.LOGGER.warn("Billboards: could not read {}: {}", id, e.toString());
                }
        });
        Path folder = folder();
        try {
            Files.createDirectories(folder);
            Path readme = folder.resolve("README.txt");
            if (!Files.exists(readme))
                Files.writeString(readme, "Pictures for CityWorld: Cyberpunk's billboards.\n\n"
                        + "Drop .gif, .png or .jpg files in this folder and press F3+T in the game (or restart it).\n"
                        + "Every billboard picks from the mod's own animations and these, taking one close to its own\n"
                        + "shape: a wide board a wide picture, a tall one a tall picture. Right-click a billboard to\n"
                        + "step it to the next (sneak to step back).\n\n"
                        + "A GIF is scaled to fit 256 pixels and keeps at most 64 frames. These are yours alone: on a\n"
                        + "server each player sees the pictures in their own folder.\n\n"
                        + "videos.txt (one address a line: a URL, or a file under the game folder) lists videos, played\n"
                        + "only when the WATERMeDIA mod and its binaries are installed. A video that is not 16:9 says\n"
                        + "its shape after its address (video/noodles.mp4 1:1): it plays on screens near that shape.\n");
            try (Stream<Path> list = Files.list(folder)) {
                for (Path file : list.filter(p -> picture(p.getFileName().toString())).sorted(Comparator.naturalOrder()).toList()) {
                    if (files[0]++ >= MAX_FILES)
                        break;
                    try (InputStream in = Files.newInputStream(file)) {
                        Loaded one = read(in, "config:" + file.getFileName());
                        if (one != null)
                            out.add(one);
                    } catch (RuntimeException | IOException e) {
                        CyberpunkMod.LOGGER.warn("Billboards: could not read {}: {}", file, e.toString());
                    }
                }
            }
        } catch (IOException | RuntimeException e) {
            CyberpunkMod.LOGGER.warn("Billboards: could not read {}: {}", folder, e.toString());
        }
        out.sort(Comparator.comparing(l -> l.ad().name()));
        return out;
    }

    private static boolean picture(String path) {
        String p = path.toLowerCase(Locale.ROOT);
        return p.endsWith(".gif") || p.endsWith(".png") || p.endsWith(".jpg") || p.endsWith(".jpeg");
    }

    @Override
    protected void apply(List<Loaded> loaded, ResourceManager resources, ProfilerFiller profiler) {
        var textures = Minecraft.getInstance().getTextureManager();
        for (ResourceLocation old : OWNED)
            textures.release(old);
        OWNED.clear();
        List<Ad> out = new ArrayList<>();
        int n = 0;
        for (Loaded one : loaded) {
            Ad ad = one.ad();
            if (one.image() != null) {
                ResourceLocation id = ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "billboard_picture/" + n++);
                textures.register(id, new DynamicTexture(one.image()));
                OWNED.add(id);
                ad = new Ad(ad.name(), id, ad.frameW(), ad.frameH(), ad.columns(), ad.rows(), ad.frames(), ad.frameMs());
            }
            out.add(ad);
        }
        ads = List.copyOf(out);
        CyberpunkMod.LOGGER.info("Billboards: {} pictures ({} read from GIFs and stills)", out.size(), n);
    }

    /** A GIF's frames (or a still's one), each drawn whole, scaled to fit and laid out as a grid. */
    static Loaded read(InputStream in, String name) throws IOException {
        List<BufferedImage> frames = new ArrayList<>();
        int total = 0;
        try (ImageInputStream stream = ImageIO.createImageInputStream(in)) {
            var readers = ImageIO.getImageReaders(stream);
            if (!readers.hasNext())
                return null;
            ImageReader reader = readers.next();
            try {
                reader.setInput(stream);
                boolean gif = "gif".equalsIgnoreCase(reader.getFormatName());
                int width = 0, height = 0;
                if (gif && reader.getStreamMetadata() != null) {
                    var root = (IIOMetadataNode) reader.getStreamMetadata().getAsTree("javax_imageio_gif_stream_1.0");
                    var screen = root.getElementsByTagName("LogicalScreenDescriptor");
                    if (screen.getLength() > 0) {
                        width = intOf((IIOMetadataNode) screen.item(0), "logicalScreenWidth", 0);
                        height = intOf((IIOMetadataNode) screen.item(0), "logicalScreenHeight", 0);
                    }
                }
                BufferedImage canvas = null;
                for (int i = 0; i < 4096; i++) {
                    BufferedImage raw;
                    try {
                        raw = reader.read(i);
                    } catch (IndexOutOfBoundsException end) {
                        break;
                    }
                    int x = 0, y = 0, delay = 10;
                    String disposal = "none";
                    if (gif) {
                        var root = (IIOMetadataNode) reader.getImageMetadata(i).getAsTree("javax_imageio_gif_image_1.0");
                        var desc = root.getElementsByTagName("ImageDescriptor");
                        if (desc.getLength() > 0) {
                            x = intOf((IIOMetadataNode) desc.item(0), "imageLeftPosition", 0);
                            y = intOf((IIOMetadataNode) desc.item(0), "imageTopPosition", 0);
                        }
                        var control = root.getElementsByTagName("GraphicControlExtension");
                        if (control.getLength() > 0) {
                            delay = intOf((IIOMetadataNode) control.item(0), "delayTime", 10);
                            disposal = ((IIOMetadataNode) control.item(0)).getAttribute("disposalMethod");
                        }
                    }
                    if (canvas == null)
                        canvas = new BufferedImage(Math.max(width, x + raw.getWidth()), Math.max(height, y + raw.getHeight()),
                                BufferedImage.TYPE_INT_ARGB);
                    BufferedImage before = "restoreToPrevious".equals(disposal) ? copy(canvas) : null;
                    Graphics2D g = canvas.createGraphics();
                    g.drawImage(raw, x, y, null);
                    g.dispose();
                    frames.add(copy(canvas));
                    total += Math.max(2, delay) * 10;
                    if ("restoreToBackgroundColor".equals(disposal)) {
                        g = canvas.createGraphics();
                        g.setComposite(java.awt.AlphaComposite.Clear);
                        g.fillRect(x, y, raw.getWidth(), raw.getHeight());
                        g.dispose();
                    } else if (before != null)
                        canvas = before;
                    if (!gif)
                        break;
                }
            } finally {
                reader.dispose();
            }
        }
        if (frames.isEmpty())
            return null;
        // a long one keeps every n-th frame, each shown n times as long
        int keep = (frames.size() + MAX_FRAMES - 1) / MAX_FRAMES, count = (frames.size() + keep - 1) / keep;
        int frameMs = Math.max(50, total / Math.max(1, frames.size()) * keep);
        int w = frames.get(0).getWidth(), h = frames.get(0).getHeight();
        double scale = Math.min(1.0, Math.min(MAX_FRAME / (double) w, MAX_FRAME / (double) h));
        int fw = Math.max(1, (int) Math.round(w * scale)), fh = Math.max(1, (int) Math.round(h * scale));
        int columns = Math.max(1, Math.min(count, MAX_GRID / fw)), rows = (count + columns - 1) / columns;
        if (rows * fh > MAX_GRID) {
            rows = MAX_GRID / fh;
            count = rows * columns;
        }
        NativeImage image = new NativeImage(columns * fw, rows * fh, true);
        BufferedImage small = new BufferedImage(fw, fh, BufferedImage.TYPE_INT_ARGB);
        for (int i = 0; i < count; i++) {
            Graphics2D g = small.createGraphics();
            g.setComposite(java.awt.AlphaComposite.Src);
            g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
            g.drawImage(frames.get(i * keep), 0, 0, fw, fh, null);
            g.dispose();
            int ox = (i % columns) * fw, oy = (i / columns) * fh;
            for (int py = 0; py < fh; py++)
                for (int px = 0; px < fw; px++) {
                    int argb = small.getRGB(px, py);
                    // a screen is never see-through: what a GIF leaves clear is black
                    // (1.21.1: an image's pixels are set blue first on this line: red and blue change places)
                    int abgr = (argb & 0xFF00FF00) | ((argb >> 16) & 0xFF) | ((argb & 0xFF) << 16);
                    image.setPixelRGBA(ox + px, oy + py, (argb >>> 24) < 128 ? 0xFF000000 : abgr | 0xFF000000);
                }
        }
        return new Loaded(new Ad(name, null, fw, fh, columns, rows, count, frameMs), image);
    }

    private static int intOf(IIOMetadataNode node, String attribute, int otherwise) {
        try {
            return Integer.parseInt(node.getAttribute(attribute));
        } catch (RuntimeException e) {
            return otherwise;
        }
    }

    private static BufferedImage copy(BufferedImage image) {
        BufferedImage out = new BufferedImage(image.getWidth(), image.getHeight(), BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = out.createGraphics();
        g.setComposite(java.awt.AlphaComposite.Src);
        g.drawImage(image, 0, 0, null);
        g.dispose();
        return out;
    }
}
