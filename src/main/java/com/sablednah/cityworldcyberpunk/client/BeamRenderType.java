package com.sablednah.cityworldcyberpunk.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;

import net.minecraft.client.renderer.RenderType;

/**
 * 1.20.1: the searchlight's beam, drawn as the later lines' {@code RenderType.dragonRays()} draws: coloured light
 * added to what is behind it (so a fade is a fade, with nothing cut off under a tenth), no texture, both sides, and
 * no depth written. This line has no such render type of its own (its dragon's rays are drawn with lightning's,
 * which writes depth), so it is made here from the game's own pieces.
 */
public final class BeamRenderType extends RenderType {

    private BeamRenderType(String name, VertexFormat format, VertexFormat.Mode mode, int size, boolean crumbling, boolean sort,
            Runnable setup, Runnable clear) {
        super(name, format, mode, size, crumbling, sort, setup, clear);
    }

    public static final RenderType BEAM = create("cityworld_cyberpunk_beam", DefaultVertexFormat.POSITION_COLOR,
            VertexFormat.Mode.QUADS, 1536, false, true, CompositeState.builder()
                    .setShaderState(RENDERTYPE_LIGHTNING_SHADER)
                    .setTransparencyState(LIGHTNING_TRANSPARENCY)
                    .setWriteMaskState(COLOR_WRITE)
                    .setCullState(NO_CULL)
                    .createCompositeState(false));
}
