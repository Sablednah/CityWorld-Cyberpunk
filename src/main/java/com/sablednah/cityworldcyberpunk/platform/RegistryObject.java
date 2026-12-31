package com.sablednah.cityworldcyberpunk.platform;

import java.util.function.Supplier;

import net.minecraft.resources.ResourceLocation;

/** Something that will be registered: asked for ({@link #get}) only once it has been. */
public final class RegistryObject<T> implements Supplier<T> {

    private final ResourceLocation id;
    private T value;

    RegistryObject(ResourceLocation id) {
        this.id = id;
    }

    void set(T value) {
        this.value = value;
    }

    public ResourceLocation getId() {
        return id;
    }

    public boolean isPresent() {
        return value != null;
    }

    @Override
    public T get() {
        if (value == null)
            throw new NullPointerException(id + " was asked for before it was registered");
        return value;
    }
}
