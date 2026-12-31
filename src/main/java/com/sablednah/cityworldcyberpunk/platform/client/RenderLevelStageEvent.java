package com.sablednah.cityworldcyberpunk.platform.client;

/** That the drawing of the world has come so far. */
public record RenderLevelStageEvent(Stage stage) {

    /** The one the mod waits for: every entity is drawn, what they hold and the block entities are not. */
    public enum Stage {
        AFTER_ENTITIES
    }

    public Stage getStage() {
        return stage;
    }
}
