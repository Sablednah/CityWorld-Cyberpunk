package com.sablednah.cityworldcyberpunk.platform;

import java.util.function.Supplier;

import net.minecraft.resources.ResourceLocation;

/** Something that will be registered: asked for ({@link #get}) only once it has been. */
public class DeferredHolder<R, T extends R> implements Supplier<T> {

    private final ResourceLocation id;
    private T value;

    protected DeferredHolder(ResourceLocation id) {
        this.id = id;
    }

    void set(T value) {
        this.value = value;
    }

    public ResourceLocation getId() {
        return id;
    }

    @Override
    public T get() {
        if (value == null)
            throw new NullPointerException(id + " was asked for before it was registered");
        return value;
    }
}
