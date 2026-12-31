package com.sablednah.cityworldcyberpunk.mixin.client;

import java.util.LinkedHashSet;
import java.util.Set;

import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import com.sablednah.cityworldcyberpunk.platform.client.SteadyLights;

import net.minecraft.client.resources.ClientPackSource;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.server.packs.repository.RepositorySource;

/** Where the game looks for resource packs: also in {@link SteadyLights}. */
@Mixin(PackRepository.class)
abstract class PackRepositoryMixin {

    @Shadow
    @Final
    @Mutable
    private Set<RepositorySource> sources;

    @Inject(method = "<init>", at = @At("RETURN"))
    private void cyberpunk$steadyLights(RepositorySource[] given, CallbackInfo ci) {
        for (RepositorySource source : given)
            if (source instanceof ClientPackSource) { // (the one for resource packs: a world's data packs have another)
                sources = new LinkedHashSet<>(sources);
                sources.add(new SteadyLights());
                return;
            }
    }
}
