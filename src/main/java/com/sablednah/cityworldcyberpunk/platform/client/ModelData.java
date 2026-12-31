package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.IdentityHashMap;
import java.util.Map;

import org.jetbrains.annotations.Nullable;

/** What a model has found out about its place before it gives its faces. */
public final class ModelData {

    public static final ModelData EMPTY = new ModelData(Map.of());

    private final Map<ModelProperty<?>, Object> known;

    private ModelData(Map<ModelProperty<?>, Object> known) {
        this.known = known;
    }

    public boolean has(ModelProperty<?> property) {
        return known.containsKey(property);
    }

    @SuppressWarnings("unchecked")
    public <T> @Nullable T get(ModelProperty<T> property) {
        return (T) known.get(property);
    }

    public Builder derive() {
        return new Builder(known);
    }

    /** One thing more is known. */
    public static final class Builder {

        private final Map<ModelProperty<?>, Object> known = new IdentityHashMap<>();

        private Builder(Map<ModelProperty<?>, Object> before) {
            known.putAll(before);
        }

        public <T> Builder with(ModelProperty<T> property, T value) {
            known.put(property, value);
            return this;
        }

        public ModelData build() {
            return new ModelData(known);
        }
    }
}
