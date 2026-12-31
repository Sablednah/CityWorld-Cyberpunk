package com.sablednah.cityworldcyberpunk.platform.client;

import com.mojang.blaze3d.opengl.GlTexture;
import com.mojang.blaze3d.textures.TextureFormat;

/** An OpenGL texture that belongs to somebody else (a video player), as one of the game's: it is never deleted from here. */
public final class ExternalTexture extends GlTexture {

    public ExternalTexture(int usage, String label, TextureFormat format, int width, int height, int depth, int mipLevels, int name) {
        super(usage, label, format, width, height, depth, mipLevels, name);
    }

    @Override
    public void close() {
        closed = true;
    }

    // (the game's deletes a closed texture as its last view goes)
    @Override
    public void addViews() {
    }

    @Override
    public void removeViews() {
    }
}
