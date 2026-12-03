// Made with Blockbench 5.2.4
// Exported for Minecraft version 1.17 or later with Mojang mappings
// Paste this class into your mod and generate all required imports


public class HoverSplitArmModel<T extends Entity> extends EntityModel<T> {
	// This layer location should be baked with EntityRendererProvider.Context in the entity renderer and passed into this model's constructor
	public static final ModelLayerLocation LAYER_LOCATION = new ModelLayerLocation(new ResourceLocation("modid", "hoversplitarmmodel"), "main");
	private final ModelPart body;
	private final ModelPart sloped_centre_bonnet_slope;
	private final ModelPart left_front_arm_slope;
	private final ModelPart left_pod_bevel_slope;
	private final ModelPart left_shoulder_slope;
	private final ModelPart right_front_arm_slope;
	private final ModelPart right_pod_bevel_slope;
	private final ModelPart right_shoulder_slope;
	private final ModelPart engine_cover_slope;
	private final ModelPart steering_column_slope;
	private final ModelPart left_a_pillar_slope;
	private final ModelPart left_c_pillar_slope;
	private final ModelPart right_a_pillar_slope;
	private final ModelPart right_c_pillar_slope;

	public HoverSplitArmModel(ModelPart root) {
		this.body = root.getChild("body");
		this.sloped_centre_bonnet_slope = this.body.getChild("sloped_centre_bonnet_slope");
		this.left_front_arm_slope = this.body.getChild("left_front_arm_slope");
		this.left_pod_bevel_slope = this.body.getChild("left_pod_bevel_slope");
		this.left_shoulder_slope = this.body.getChild("left_shoulder_slope");
		this.right_front_arm_slope = this.body.getChild("right_front_arm_slope");
		this.right_pod_bevel_slope = this.body.getChild("right_pod_bevel_slope");
		this.right_shoulder_slope = this.body.getChild("right_shoulder_slope");
		this.engine_cover_slope = this.body.getChild("engine_cover_slope");
		this.steering_column_slope = this.body.getChild("steering_column_slope");
		this.left_a_pillar_slope = this.body.getChild("left_a_pillar_slope");
		this.left_c_pillar_slope = this.body.getChild("left_c_pillar_slope");
		this.right_a_pillar_slope = this.body.getChild("right_a_pillar_slope");
		this.right_c_pillar_slope = this.body.getChild("right_c_pillar_slope");
	}

	public static LayerDefinition createBodyLayer() {
		MeshDefinition meshdefinition = new MeshDefinition();
		PartDefinition partdefinition = meshdefinition.getRoot();

		PartDefinition body = partdefinition.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-17.0F, -6.0F, -10.0F, 34.0F, 2.0F, 43.0F, new CubeDeformation(0.0F))
		.texOffs(84, 75).addBox(-7.0F, -6.0F, -31.0F, 14.0F, 2.0F, 21.0F, new CubeDeformation(0.0F))
		.texOffs(0, 170).addBox(12.0F, -4.0F, -32.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(0, 170).addBox(10.0F, -4.0F, 16.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(0, 170).addBox(-18.0F, -4.0F, -32.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(0, 170).addBox(-16.0F, -4.0F, 16.0F, 6.0F, 3.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(0, 95).addBox(-7.0F, -11.0F, -30.0F, 14.0F, 5.0F, 18.0F, new CubeDeformation(0.0F))
		.texOffs(226, 53).addBox(-7.0F, -11.0F, -31.0F, 14.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(0, 118).addBox(-18.0F, -12.0F, -33.0F, 6.0F, 8.0F, 16.0F, new CubeDeformation(0.0F))
		.texOffs(112, 98).addBox(-18.0F, -10.0F, -34.0F, 6.0F, 3.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(154, 39).addBox(-18.0F, -15.0F, -10.0F, 2.0F, 8.0F, 34.0F, new CubeDeformation(0.0F))
		.texOffs(0, 118).addBox(12.0F, -12.0F, -33.0F, 6.0F, 8.0F, 16.0F, new CubeDeformation(0.0F))
		.texOffs(112, 98).addBox(12.0F, -10.0F, -34.0F, 6.0F, 3.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(154, 39).addBox(16.0F, -15.0F, -10.0F, 2.0F, 8.0F, 34.0F, new CubeDeformation(0.0F))
		.texOffs(0, 160).addBox(-15.0F, -14.0F, -12.0F, 30.0F, 7.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(44, 134).addBox(-15.0F, -16.0F, 22.0F, 30.0F, 10.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(0, 75).addBox(-16.0F, -16.0F, 24.0F, 32.0F, 10.0F, 10.0F, new CubeDeformation(0.0F))
		.texOffs(112, 120).addBox(-16.0F, -16.0F, 33.0F, 32.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(0, 185).addBox(-17.0F, -9.0F, 32.0F, 34.0F, 3.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(0, 45).addBox(-15.0F, -31.0F, -6.0F, 30.0F, 2.0F, 28.0F, new CubeDeformation(0.0F))
		.texOffs(0, 146).addBox(-10.0F, -33.0F, 9.0F, 20.0F, 2.0F, 10.0F, new CubeDeformation(0.0F))
		.texOffs(60, 146).addBox(-14.0F, -8.0F, 2.0F, 12.0F, 2.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(226, 39).addBox(-14.0F, -20.0F, 13.0F, 12.0F, 12.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(232, 0).addBox(-12.0F, -24.0F, 13.0F, 8.0F, 4.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(60, 146).addBox(2.0F, -8.0F, 2.0F, 12.0F, 2.0F, 12.0F, new CubeDeformation(0.0F))
		.texOffs(226, 39).addBox(2.0F, -20.0F, 13.0F, 12.0F, 12.0F, 2.0F, new CubeDeformation(0.0F))
		.texOffs(232, 0).addBox(4.0F, -24.0F, 13.0F, 8.0F, 4.0F, 3.0F, new CubeDeformation(0.0F))
		.texOffs(64, 95).addBox(-11.0F, -15.0F, -8.0F, 6.0F, 2.0F, 1.0F, new CubeDeformation(0.0F))
		.texOffs(64, 98).addBox(-2.0F, -11.0F, -6.0F, 4.0F, 5.0F, 20.0F, new CubeDeformation(0.0F)), PartPose.offset(0.0F, 24.0F, 0.0F));

		PartDefinition sloped_centre_bonnet_slope = body.addOrReplaceChild("sloped_centre_bonnet_slope", CubeListBuilder.create().texOffs(154, 81).addBox(-8.0F, 0.0F, -18.0F, 16.0F, 3.0F, 18.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -14.0F, -12.0F, 0.1745F, 0.0F, 0.0F));

		PartDefinition left_front_arm_slope = body.addOrReplaceChild("left_front_arm_slope", CubeListBuilder.create().texOffs(116, 45).addBox(-1.5F, -1.0F, -15.0F, 3.0F, 3.0F, 15.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-13.5F, -12.0F, -9.0F, 0.0F, 0.1745F, 0.0F));

		PartDefinition left_pod_bevel_slope = body.addOrReplaceChild("left_pod_bevel_slope", CubeListBuilder.create().texOffs(112, 102).addBox(-3.0F, 0.0F, -8.0F, 6.0F, 2.0F, 16.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.0F, -12.0F, -25.0F, 0.1745F, 0.0F, 0.0F));

		PartDefinition left_shoulder_slope = body.addOrReplaceChild("left_shoulder_slope", CubeListBuilder.create().texOffs(154, 0).addBox(-3.0F, 0.0F, -18.0F, 3.0F, 3.0F, 36.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.0F, -15.0F, 7.0F, 0.0F, 0.0F, -0.2618F));

		PartDefinition right_front_arm_slope = body.addOrReplaceChild("right_front_arm_slope", CubeListBuilder.create().texOffs(116, 45).addBox(-1.5F, -1.0F, -15.0F, 3.0F, 3.0F, 15.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(13.5F, -12.0F, -9.0F, 0.0F, -0.1745F, 0.0F));

		PartDefinition right_pod_bevel_slope = body.addOrReplaceChild("right_pod_bevel_slope", CubeListBuilder.create().texOffs(112, 102).addBox(-3.0F, 0.0F, -8.0F, 6.0F, 2.0F, 16.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.0F, -12.0F, -25.0F, 0.1745F, 0.0F, 0.0F));

		PartDefinition right_shoulder_slope = body.addOrReplaceChild("right_shoulder_slope", CubeListBuilder.create().texOffs(154, 0).addBox(0.0F, 0.0F, -18.0F, 3.0F, 3.0F, 36.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.0F, -15.0F, 7.0F, 0.0F, 0.0F, 0.2618F));

		PartDefinition engine_cover_slope = body.addOrReplaceChild("engine_cover_slope", CubeListBuilder.create().texOffs(44, 123).addBox(-14.0F, 0.0F, 0.0F, 28.0F, 2.0F, 9.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(0.0F, -18.0F, 24.0F, -0.1396F, 0.0F, 0.0F));

		PartDefinition steering_column_slope = body.addOrReplaceChild("steering_column_slope", CubeListBuilder.create().texOffs(108, 134).addBox(-1.0F, -5.0F, 0.0F, 2.0F, 5.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-8.0F, -10.0F, -10.0F, -0.3142F, 0.0F, 0.0F));

		PartDefinition left_a_pillar_slope = body.addOrReplaceChild("left_a_pillar_slope", CubeListBuilder.create().texOffs(118, 123).addBox(-1.0F, -17.0F, -1.0F, 2.0F, 17.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.5F, -14.0F, -12.0F, -0.384F, 0.0F, 0.0F));

		PartDefinition left_c_pillar_slope = body.addOrReplaceChild("left_c_pillar_slope", CubeListBuilder.create().texOffs(156, 102).addBox(-1.0F, -15.0F, -1.0F, 2.0F, 15.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(-15.5F, -15.0F, 24.0F, 0.1396F, 0.0F, 0.0F));

		PartDefinition right_a_pillar_slope = body.addOrReplaceChild("right_a_pillar_slope", CubeListBuilder.create().texOffs(118, 123).addBox(-1.0F, -17.0F, -1.0F, 2.0F, 17.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.5F, -14.0F, -12.0F, -0.384F, 0.0F, 0.0F));

		PartDefinition right_c_pillar_slope = body.addOrReplaceChild("right_c_pillar_slope", CubeListBuilder.create().texOffs(156, 102).addBox(-1.0F, -15.0F, -1.0F, 2.0F, 15.0F, 2.0F, new CubeDeformation(0.0F)), PartPose.offsetAndRotation(15.5F, -15.0F, 24.0F, 0.1396F, 0.0F, 0.0F));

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