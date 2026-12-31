package com.sablednah.cityworldcyberpunk.platform;

/** The step after everything is registered. */
public final class FMLCommonSetupEvent {

    /** (NeoForge starts its mods side by side, and this is the work that must not be: Fabric starts them one by one.) */
    public void enqueueWork(Runnable work) {
        work.run();
    }
}
