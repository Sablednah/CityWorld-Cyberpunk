package com.sablednah.cityworldcyberpunk.platform.client;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BiConsumer;

import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.world.entity.Entity;

/** What is to be noted of an entity as it is made ready to be drawn, by its kind of renderer (EntityRendererMixin asks). */
public final class RegisterRenderStateModifiersEvent {

    private record Modifier(Class<?> renderer, BiConsumer<Entity, EntityRenderState> notes) {
    }

    private static final List<Modifier> MODIFIERS = new ArrayList<>();

    @SuppressWarnings("unchecked")
    public <E extends Entity, S extends EntityRenderState> void registerEntityModifier(Class<? extends EntityRenderer<? extends E, ? extends S>> renderer,
            BiConsumer<E, S> notes) {
        MODIFIERS.add(new Modifier(renderer, (BiConsumer<Entity, EntityRenderState>) (BiConsumer<?, ?>) notes));
    }

    public static void note(EntityRenderer<?, ?> renderer, Entity entity, EntityRenderState state) {
        for (Modifier modifier : MODIFIERS)
            if (modifier.renderer.isInstance(renderer))
                modifier.notes.accept(entity, state);
    }
}
