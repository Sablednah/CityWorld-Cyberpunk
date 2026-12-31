package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;

import net.fabricmc.fabric.api.resource.IdentifiableResourceReloadListener;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.PreparableReloadListener;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.profiling.ProfilerFiller;

/** What is read with the client's resources, by the name Fabric asks each of them for. */
public record Reloader(String name, PreparableReloadListener reads) implements IdentifiableResourceReloadListener {

    @Override
    public ResourceLocation getFabricId() {
        return ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, name);
    }

    @Override
    public CompletableFuture<Void> reload(PreparationBarrier barrier, ResourceManager resources, ProfilerFiller preparing,
            ProfilerFiller applying, Executor background, Executor game) {
        return reads.reload(barrier, resources, preparing, applying, background, game);
    }
}
