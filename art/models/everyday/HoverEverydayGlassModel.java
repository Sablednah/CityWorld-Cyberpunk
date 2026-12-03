// Made with Blockbench 5.2.4
// Exported for Minecraft version 1.17 or later with Mojang mappings
// Paste this class into your mod and generate all required imports


public class HoverEverydayGlassModel<T extends Entity> extends EntityModel<T> {
	// This layer location should be baked with EntityRendererProvider.Context in the entity renderer and passed into this model's constructor
	public static final ModelLayerLocation LAYER_LOCATION = new ModelLayerLocation(new ResourceLocation("modid", "hovereverydayglassmodel"), "main");
	private final ModelPart glass;
	private final ModelPart windscreen_slope;
	private final ModelPart rear_glass_slope;

	public HoverEverydayGlassModel(ModelPart root) {
		this.glass = root.getChild("glass");
		this.windscreen_slope = this.glass.getChild("windscreen_slope");
		this.rear_glass_slope = this.glass.getChild("rear_glass_slope");
	}

	public static LayerDefinition createBodyLayer() {
		MeshDefinition meshdefinition = new MeshDefinition();
		PartDefinition partdefinition = meshdefinition.getRoot();

		PartDefinition glass = partdefinition.addOrReplaceChild("glass", CubeListBuilder.create().texOffs(0, 0).addBox(-16.5F, -20.0F, -11.0F, 1.0F, 4.0F, 32.0F, new CubeDeformation(0.0F))
		.texOffs(0, 0).addBox(-16.5F, -25.0F, -9.0F, 1.0F, 5.0F, 29.0F, new CubeDeformation(0.0F))
		.texOffs(0, 0).addBox(-16.5F, -29.0F, -6.0F, 1.0F, 4.0F, 25.0F, new CubeDeformation(0.0F))
		.texOffs(0, 0).addBox(15.5F, -20.0F, -11.0F, 1.0F, 4.0F, 32.0F, new CubeDeformation(0.0F))
		.texOffs(0, 0).addBox(15.5F, -25.0F, -9.0F, 1.0F, 5.0F, 29.0F, new CubeDeformation(0.0F))
		.texOffs(0, 0).addBox(15.5F, -29.0F, -6.0F, 1.0F, 4.0F, 25.0F, new CubeDeformation(0.0F)), PartPose.offset(0.0F, 24.0F, 0.0F));

		PartDefinition windscreen_slope = glass.addOrReplaceChild("windscreen_slope", CubeListBuilder.create().texOffs(0, 0).addBox(-14.5F, -16.0F, -0.5F, 29.0F, 16.0F, 1.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -15.0F, -11.75F, -0.4636F, 0.0F, 0.0F));

		PartDefinition rear_glass_slope = glass.addOrReplaceChild("rear_glass_slope", CubeListBuilder.create().texOffs(0, 0).addBox(-14.5F, -14.0F, -0.5F, 29.0F, 14.0F, 1.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -16.0F, 21.75F, 0.2094F, 0.0F, 0.0F));

		return LayerDefinition.create(meshdefinition, 128, 64);
	}

	@Override
	public void setupAnim(Entity entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {

	}

	@Override
	public void renderToBuffer(PoseStack poseStack, VertexConsumer vertexConsumer, int packedLight, int packedOverlay, float red, float green, float blue, float alpha) {
		glass.render(poseStack, vertexConsumer, packedLight, packedOverlay, red, green, blue, alpha);
	}
}