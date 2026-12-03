// Made with Blockbench 5.2.4
// Exported for Minecraft version 1.17 or later with Mojang mappings
// Paste this class into your mod and generate all required imports


public class HoverExecutiveModel<T extends Entity> extends EntityModel<T> {
	// This layer location should be baked with EntityRendererProvider.Context in the entity renderer and passed into this model's constructor
	public static final ModelLayerLocation LAYER_LOCATION = new ModelLayerLocation(new ResourceLocation("modid", "hoverexecutivemodel"), "main");
	private final ModelPart body;
	private final ModelPart long_sloped_bonnet_slope;
	private final ModelPart left_shoulder_slope;
	private final ModelPart left_front_fender_slope;
	private final ModelPart right_shoulder_slope;
	private final ModelPart right_front_fender_slope;
	private final ModelPart sloped_boot_slope;
	private final ModelPart steering_column_slope;
	private final ModelPart left_a_pillar_slope;
	private final ModelPart left_c_pillar_slope;
	private final ModelPart right_a_pillar_slope;
	private final ModelPart right_c_pillar_slope;

	public HoverExecutiveModel(ModelPart root) {
		this.body = root.getChild("body");
		this.long_sloped_bonnet_slope = this.body.getChild("long_sloped_bonnet_slope");
		this.left_shoulder_slope = this.body.getChild("left_shoulder_slope");
		this.left_front_fender_slope = this.body.getChild("left_front_fender_slope");
		this.right_shoulder_slope = this.body.getChild("right_shoulder_slope");
		this.right_front_fender_slope = this.body.getChild("right_front_fender_slope");
		this.sloped_boot_slope = this.body.getChild("sloped_boot_slope");
		this.steering_column_slope = this.body.getChild("steering_column_slope");
		this.left_a_pillar_slope = this.body.getChild("left_a_pillar_slope");
		this.left_c_pillar_slope = this.body.getChild("left_c_pillar_slope");
		this.right_a_pillar_slope = this.body.getChild("right_a_pillar_slope");
		this.right_c_pillar_slope = this.body.getChild("right_c_pillar_slope");
	}

	public static LayerDefinition createBodyLayer() {
		MeshDefinition meshdefinition = new MeshDefinition();
		PartDefinition partdefinition = meshdefinition.getRoot();

		PartDefinition body = partdefinition.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-17.0F, -6.0F, -32.0F, 34.0F, 2.0F, 64.0F, new CubeDeformation(0.0F))
		.texOffs(204, 25).addBox(10.0F, -4.0F, -28.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(204, 25).addBox(10.0F, -4.0F, 16.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(204, 25).addBox(-16.0F, -4.0F, -28.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(204, 25).addBox(-16.0F, -4.0F, 16.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(0, 66).addBox(-16.0F, -11.0F, -33.0F, 32.0F, 5.0F, 24.0F, new CubeDeformation(0.0F))
		.texOffs(168, 155).addBox(-17.0F, -9.0F, -34.0F, 34.0F, 3.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(186, 141).addBox(-17.0F, -12.0F, -34.0F, 34.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(0, 122).addBox(-18.0F, -17.0F, -8.0F, 2.0F, 10.0F, 32.0F, new CubeDeformation(0.0F))
		.texOffs(106, 157).addBox(-18.0F, -9.0F, -7.0F, 1.0F, 2.0F, 30.0F, new CubeDeformation(0.0F))
		.texOffs(0, 122).addBox(16.0F, -17.0F, -8.0F, 2.0F, 10.0F, 32.0F, new CubeDeformation(0.0F))
		.texOffs(106, 157).addBox(17.0F, -9.0F, -7.0F, 1.0F, 2.0F, 30.0F, new CubeDeformation(0.0F))
		.texOffs(138, 129).addBox(-15.0F, -16.0F, -9.0F, 30.0F, 9.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(168, 116).addBox(-15.0F, -17.0F, 22.0F, 30.0F, 11.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(168, 85).addBox(-16.0F, -16.0F, 24.0F, 32.0F, 10.0F, 10.0F, new CubeDeformation(0.0F))
		.texOffs(186, 144).addBox(-17.0F, -17.0F, 33.0F, 34.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(168, 160).addBox(-17.0F, -9.0F, 32.0F, 34.0F, 3.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(0, 164).addBox(-16.0F, -31.0F, -1.0F, 32.0F, 2.0F, 21.0F, new CubeDeformation(0.0F))
		.texOffs(112, 66).addBox(-14.0F, -32.0F, 0.0F, 28.0F, 1.0F, 18.0F, new CubeDeformation(0.0F))
		.texOffs(138, 141).addBox(-14.0F, -8.0F, 2.0F, 12.0F, 2.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(138, 113).addBox(-14.0F, -20.0F, 13.0F, 12.0F, 12.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(68, 157).addBox(-12.0F, -24.0F, 13.0F, 8.0F, 4.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(138, 141).addBox(2.0F, -8.0F, 2.0F, 12.0F, 2.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(138, 113).addBox(2.0F, -20.0F, 13.0F, 12.0F, 12.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(68, 157).addBox(4.0F, -24.0F, 13.0F, 8.0F, 4.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(0, 189).addBox(-11.0F, -15.0F, -8.0F, 6.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(204, 0).addBox(-2.0F, -11.0F, -6.0F, 4.0F, 5.0F, 20.0F, new CubeDeformation(0.0F)), PartPose.offset(0.0F, 24.0F, 0.0F));

		PartDefinition long_sloped_bonnet_slope = body.addOrReplaceChild("long_sloped_bonnet_slope", CubeListBuilder.create().texOffs(0, 95).addBox(-16.0F, 0.0F, -25.0F, 32.0F, 2.0F, 25.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -14.0F, -8.0F, 0.0873F, 0.0F, 0.0F));

		PartDefinition left_shoulder_slope = body.addOrReplaceChild("left_shoulder_slope", CubeListBuilder.create().texOffs(68, 122).addBox(-3.0F, 0.0F, -16.0F, 3.0F, 3.0F, 32.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.0F, -17.0F, 8.0F, 0.0F, 0.0F, -0.2618F));

		PartDefinition left_front_fender_slope = body.addOrReplaceChild("left_front_fender_slope", CubeListBuilder.create().texOffs(114, 85).addBox(-17.0F, 0.0F, -25.0F, 2.0F, 3.0F, 25.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -14.0F, -8.0F, 0.0873F, 0.0F, 0.0F));

		PartDefinition right_shoulder_slope = body.addOrReplaceChild("right_shoulder_slope", CubeListBuilder.create().texOffs(68, 122).addBox(0.0F, 0.0F, -16.0F, 3.0F, 3.0F, 32.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.0F, -17.0F, 8.0F, 0.0F, 0.0F, 0.2618F));

		PartDefinition right_front_fender_slope = body.addOrReplaceChild("right_front_fender_slope", CubeListBuilder.create().texOffs(114, 85).addBox(15.0F, 0.0F, -25.0F, 2.0F, 3.0F, 25.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -14.0F, -8.0F, 0.0873F, 0.0F, 0.0F));

		PartDefinition sloped_boot_slope = body.addOrReplaceChild("sloped_boot_slope", CubeListBuilder.create().texOffs(168, 105).addBox(-16.0F, 0.0F, 0.0F, 32.0F, 2.0F, 9.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -18.0F, 24.0F, -0.1396F, 0.0F, 0.0F));

		PartDefinition steering_column_slope = body.addOrReplaceChild("steering_column_slope", CubeListBuilder.create().texOffs(90, 157).addBox(-1.0F, -5.0F, 0.0F, 2.0F, 5.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-8.0F, -10.0F, -10.0F, -0.3142F, 0.0F, 0.0F));

		PartDefinition left_a_pillar_slope = body.addOrReplaceChild("left_a_pillar_slope", CubeListBuilder.create().texOffs(196, 0).addBox(-1.0F, -16.0F, -1.0F, 2.0F, 16.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.5F, -16.0F, -9.0F, -0.5236F, 0.0F, 0.0F));

		PartDefinition left_c_pillar_slope = body.addOrReplaceChild("left_c_pillar_slope", CubeListBuilder.create().texOffs(196, 18).addBox(-1.0F, -14.0F, -1.0F, 2.0F, 14.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.5F, -16.0F, 24.0F, 0.3142F, 0.0F, 0.0F));

		PartDefinition right_a_pillar_slope = body.addOrReplaceChild("right_a_pillar_slope", CubeListBuilder.create().texOffs(196, 0).addBox(-1.0F, -16.0F, -1.0F, 2.0F, 16.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.5F, -16.0F, -9.0F, -0.5236F, 0.0F, 0.0F));

		PartDefinition right_c_pillar_slope = body.addOrReplaceChild("right_c_pillar_slope", CubeListBuilder.create().texOffs(196, 18).addBox(-1.0F, -14.0F, -1.0F, 2.0F, 14.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.5F, -16.0F, 24.0F, 0.3142F, 0.0F, 0.0F));

		return LayerDefinition.create(meshdefinition, 256, 256);
	}

	@Override
	public void setupAnim(Entity entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {

	}

	@Override
	public void renderToBuffer(PoseStack poseStack, VertexConsumer vertexConsumer, int packedLight, int packedOverlay, float red, float green, float blue, float alpha) {
		body.render(poseStack, vertexConsumer, packedLight, packedOverlay, red, green, blue, alpha);
	}
}