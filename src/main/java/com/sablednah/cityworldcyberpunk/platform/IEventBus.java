package com.sablednah.cityworldcyberpunk.platform;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * The mod's own start, in steps: what listens to a step is told when the entry point posts it. Forge posts its steps
 * itself; here CyberpunkMod and CyberpunkClient do, in the same order.
 */
public final class IEventBus {

    private final Map<Class<?>, List<Consumer<Object>>> listeners = new HashMap<>();

    @SuppressWarnings("unchecked")
    public <T> void addListener(EventPriority when, boolean cancelledToo, Class<T> step, Consumer<T> listener) {
        listeners.computeIfAbsent(step, key -> new ArrayList<>()).add((Consumer<Object>) listener);
    }

    public <T> void addListener(Class<T> step, Consumer<T> listener) {
        addListener(EventPriority.NORMAL, false, step, listener);
    }

    public <T> T post(T step) {
        listeners.getOrDefault(step.getClass(), List.of()).forEach(listener -> listener.accept(step));
        return step;
    }
}
