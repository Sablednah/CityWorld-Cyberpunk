package com.sablednah.cityworldcyberpunk.compat;

import java.util.function.Supplier;

import net.minecraft.resources.ResourceLocation;
import com.sablednah.cityworldcyberpunk.platform.RegistryObject;

/**
 * 1.20.1: NeoForge's registered-object handle as the rest of the mod calls it, over Forge's {@link RegistryObject}.
 * The mod's code (written for NeoForge) names DeferredHolder, DeferredBlock and DeferredItem throughout; on this line
 * they are these small wrappers, so every registration reads as it does on the other lines.
 */
public class DeferredHolder<R, T extends R> implements Supplier<T> {

    protected final RegistryObject<T> object;

    public DeferredHolder(RegistryObject<T> object) {
        this.object = object;
    }

    @Override
    public T get() {
        return object.get();
    }

    public T value() {
        return object.get();
    }

    public ResourceLocation getId() {
        return object.getId();
    }

    public boolean isBound() {
        return object.isPresent();
    }
}
