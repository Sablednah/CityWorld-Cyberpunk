package com.sablednah.cityworldcyberpunk.client;

import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FontDescription;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.SignText;

/**
 * The neon font (assets/cityworld_cyberpunk/font/neon.json: a tube-lettered bitmap, the default font behind it for
 * anything it lacks), put on a sign's lines as they are drawn. Text a player or a datapack gave a font of its own
 * keeps it; the stored text is never changed.
 */
public final class NeonFont {

    private NeonFont() {
    }

    public static final FontDescription FONT = new FontDescription.Resource(
            Identifier.fromNamespaceAndPath(CyberpunkMod.MODID, "neon"));

    /** One restyled copy per sign text (a sign's text object lives as long as the text does). */
    private static final Map<SignText, SignText> STYLED = Collections.synchronizedMap(new WeakHashMap<>());

    public static SignText styled(SignText text) {
        if (text == null)
            return null;
        SignText done = STYLED.get(text);
        if (done == null) {
            done = text;
            for (int i = 0; i < SignText.LINES; i++)
                done = done.setMessage(i, neon(text.getMessage(i, false)), neon(text.getMessage(i, true)));
            STYLED.put(text, done);
        }
        return done;
    }

    private static Component neon(Component line) {
        return FontDescription.DEFAULT.equals(line.getStyle().getFont())
                ? line.copy().withStyle(style -> style.withFont(FONT))
                : line;
    }
}
