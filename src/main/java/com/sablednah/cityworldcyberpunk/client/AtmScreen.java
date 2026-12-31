package com.sablednah.cityworldcyberpunk.client;

// From CityWorld: City Kit (same owner, GPL-3.0-only): only the package and the names of the mod differ, so a fix made
// there can be carried here by copying the file again.

import com.sablednah.cityworldcyberpunk.atm.Atm;
import com.sablednah.cityworldcyberpunk.atm.AtmPayloads;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;

/**
 * A cash machine's screen: the balance (or that there is no bank here), a button that buys an emerald where the
 * server sells one, and Done. It shows what the server last said and decides nothing: the button only asks, and
 * the server's answer comes back as this screen again with the new balance and what happened.
 */
public class AtmScreen extends Screen {

    private final AtmPayloads.Open said;

    public AtmScreen(AtmPayloads.Open said) {
        super(Component.translatable("screen.cityworld_cyberpunk.atm"));
        this.said = said;
    }

    /** The server's message: put up the screen, or a fresh one over the last. */
    public static void open(AtmPayloads.Open said) {
        Minecraft.getInstance().setScreen(new AtmScreen(said));
    }

    @Override
    protected void init() {
        int y = height / 2 - 50;
        line(title, y);
        line(said.bank() ? Component.translatable("screen.cityworld_cyberpunk.atm.balance", said.balance())
                : Component.translatable("screen.cityworld_cyberpunk.atm.no_bank"), y + 22);
        Component result = switch (said.result()) {
            case AtmPayloads.PAID -> Component.translatable("screen.cityworld_cyberpunk.atm.paid", said.price());
            case AtmPayloads.TOO_POOR -> Component.translatable("screen.cityworld_cyberpunk.atm.too_poor", said.price());
            case AtmPayloads.REFUSED -> Component.translatable("screen.cityworld_cyberpunk.atm.refused");
            default -> null;
        };
        if (result != null)
            line(result, y + 36);
        if (said.withdraw())
            addRenderableWidget(Button.builder(Component.translatable("screen.cityworld_cyberpunk.atm.withdraw", said.price()),
                    button -> Atm.askWithdraw(said.pos()))
                    .bounds(width / 2 - 100, y + 54, 200, 20).build());
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, button -> onClose())
                .bounds(width / 2 - 100, y + 80, 200, 20).build());
    }

    /** A line of text across the middle of the screen. */
    private void line(Component text, int y) {
        int wide = font.width(text);
        addRenderableWidget(new StringWidget(width / 2 - wide / 2, y, wide, 9, text, font));
    }

    /** (1.20.1 leaves the darkened world behind a screen to the screen itself) */
    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partial) {
        renderBackground(graphics);
        super.render(graphics, mouseX, mouseY, partial);
    }

    @Override
    public boolean isPauseScreen() {
        return false; // the world goes on behind a cash machine
    }
}
