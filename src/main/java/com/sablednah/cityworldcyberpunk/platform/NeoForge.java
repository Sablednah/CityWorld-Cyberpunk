package com.sablednah.cityworldcyberpunk.platform;

/** What goes on while the game runs: told to whoever listens by the entry points, from Fabric's own events. */
public final class NeoForge {

    private NeoForge() {
    }

    public static final IEventBus EVENT_BUS = new IEventBus();
}
