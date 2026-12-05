package com.sablednah.cityworldcyberpunk.client;

import java.util.List;
import java.util.function.Supplier;

import com.sablednah.cityworldcyberpunk.CyberpunkMod;
import com.sablednah.cityworldcyberpunk.entity.HoverCarEntity;

import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.resources.ResourceLocation;

/**
 * A hover car, in one of three designs (owner, 2026-12-03, in place of the box it began as): the Commuter, the
 * Executive and the Outrider, whose front wheel housings stand out on arms. Each is the size of a car (two and a
 * quarter blocks wide, four and a quarter long, two high), with a hollow cabin: a floor, two seats, a roof whose
 * underside is 29 pixels up. Its glass is a second model drawn see-through over the first, so its riders are seen
 * through it and not cut out by it. The meshes are the designs' Blockbench exports (HoverCarMeshes, written by
 * scripts/cars.py from art/models); its front is -z.
 */
public class HoverCarModel extends HierarchicalModel<HoverCarEntity> {

    /** One design's layers: the body's and the glass's, and what builds each. */
    public record Layers(ModelLayerLocation body, Supplier<LayerDefinition> bodyMesh, ModelLayerLocation glass,
            Supplier<LayerDefinition> glassMesh) {
    }

    private static Layers layers(String design, Supplier<LayerDefinition> body, Supplier<LayerDefinition> glass) {
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath(CyberpunkMod.MODID, "hover_car_" + design);
        return new Layers(new ModelLayerLocation(id, "main"), body, new ModelLayerLocation(id, "glass"), glass);
    }

    /** In the order of {@link HoverCarEntity#DESIGNS}. */
    public static final List<Layers> DESIGNS = List.of(
            layers("commuter", HoverCarMeshes::commuterBody, HoverCarMeshes::commuterGlass),
            layers("executive", HoverCarMeshes::executiveBody, HoverCarMeshes::executiveGlass),
            layers("outrider", HoverCarMeshes::outriderBody, HoverCarMeshes::outriderGlass));

    /**
     * The same three the other way about, the steering wheel on the left: for a world that drives on the right
     * (HoverCarEntity.wheelLeft). Meshes of their own, not the others drawn through a mirror, which the game
     * lights as if every face were turned away.
     */
    public static final List<Layers> MIRRORED = List.of(
            layers("commuter_mirrored", HoverCarMeshes::commuterBodyMirrored, HoverCarMeshes::commuterGlassMirrored),
            layers("executive_mirrored", HoverCarMeshes::executiveBodyMirrored, HoverCarMeshes::executiveGlassMirrored),
            layers("outrider_mirrored", HoverCarMeshes::outriderBodyMirrored, HoverCarMeshes::outriderGlassMirrored));

    private final ModelPart root;

    public HoverCarModel(ModelPart root) {
        this.root = root;
    }

    @Override
    public ModelPart root() {
        return root;
    }

    // 1.21.1: every model is asked to pose itself on this line; a car has no moving part
    @Override
    public void setupAnim(HoverCarEntity car, float limbSwing, float limbSwingAmount, float ageInTicks, float headYaw,
            float headPitch) {
    }
}
