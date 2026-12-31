package com.sablednah.cityworldcyberpunk.platform.client;

import java.nio.file.Path;
import java.util.Optional;
import java.util.function.Consumer;

import com.sablednah.cityworldcyberpunk.CyberpunkClient;
import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.client.ClientOptions;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraft.server.packs.repository.RepositorySource;

/**
 * "Steady lights": the mod's flickering and blinking textures are swapped for still ones by a resource
 * pack inside this jar, laid over everything while the choice is on and gone when it is off. Asked afresh, the settings
 * file with it, each time the game loads its resources (F3+T does that by hand).
 */
public final class SteadyLights implements RepositorySource {

    @Override
    public void loadPacks(Consumer<Pack> packs) {
        CyberpunkClient.readOptions();
        if (!ClientOptions.steady())
            return;
        Optional<Path> inside = FabricLoader.getInstance().getModContainer(CyberpunkMod.MODID)
                .flatMap(mod -> mod.findPath("resourcepacks/steady_lights"));
        String id = "mod/" + CyberpunkMod.MODID + ":steady_lights";
        Component name = Component.literal("CityWorld: Cyberpunk steady lights");
        Pack pack = inside.isEmpty() ? null : Pack.readMetaAndCreate(id, name, true, given -> new PathPackResources(given, inside.get(), true),
                PackType.CLIENT_RESOURCES, Pack.Position.TOP, PackSource.BUILT_IN);
        if (pack == null)
            CyberpunkMod.LOGGER.warn("The steady-lights resource pack is missing from the jar");
        else
            packs.accept(pack);
    }
}
