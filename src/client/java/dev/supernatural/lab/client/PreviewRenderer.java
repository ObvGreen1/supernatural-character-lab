package dev.supernatural.lab.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.supernatural.lab.Lab;
import dev.supernatural.lab.PreviewEntity;
import dev.supernatural.lab.animation.PoseLibrary;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.AssetBounds;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.client.render.RenderCache;
import dev.supernatural.lab.model.Model;
import dev.supernatural.lab.model.material.Material;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

public class PreviewRenderer extends EntityRenderer<PreviewEntity, PreviewRenderer.State> {
    public static class State extends EntityRenderState {
        String asset, variant, pose, animation;
        float animationTime;
        Map<String, String> states;
        float yaw;
    }

    private record NodeTransform(Matrix4f position, Matrix3f normal) {}

    public PreviewRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public void extractRenderState(PreviewEntity entity, State state, float partialTick) {
        super.extractRenderState(entity, state, partialTick);
        state.asset = entity.get(PreviewEntity.ASSET);
        state.variant = entity.get(PreviewEntity.VARIANT);
        state.pose = entity.get(PreviewEntity.POSE_NAME);
        state.animation = entity.animationController().animation();
        state.animationTime = entity.animationController().time();
        state.states = Lab.states(entity.get(PreviewEntity.STATES));
        state.yaw = entity.getYRot();
    }

    /** Large or animated parts reach outside the collision box, so cull against metadata bounds. */
    @Override
    protected AABB getBoundingBoxForCulling(PreviewEntity entity, float partialTick) {
        Asset asset = Assets.all().get(entity.get(PreviewEntity.ASSET));
        if (asset == null) return super.getBoundingBoxForCulling(entity, partialTick);
        Assets.Loaded loaded = Assets.peek(asset.id(), entity.get(PreviewEntity.VARIANT));
        AssetBounds bounds = (loaded == null ? asset.bounds(null) : loaded.bounds()).centered();
        // Use the horizontal radius (half diagonal) so any entity yaw keeps the whole model in the
        // culling box, plus a margin for animated parts that swing beyond the rest pose.
        double reach = bounds.radiusXZ() + 2;
        return new AABB(entity.getX() - reach, entity.getY() + bounds.minY() - 2, entity.getZ() - reach,
                entity.getX() + reach, entity.getY() + bounds.maxY() + 2, entity.getZ() + reach);
    }

    private static Model.Motion motion(Asset asset, State state, Model.Node node) {
        Model.Motion pose = PoseLibrary.sample(state.pose, node.role(), state.ageInTicks);
        Vector3f rotation = new Vector3f(pose.rotation());
        Vector3f position = new Vector3f(pose.position());
        Vector3f scale = new Vector3f(pose.scale());
        if (asset != null) {
            String chosen = state.states.get(node.id());
            Model.Motion fixed = chosen == null ? null : asset.state(node.id(), chosen);
            Model.Motion moving = state.animation.isEmpty() ? null
                    : asset.animate(state.animation, node.id(), state.animationTime);
            for (Model.Motion extra : new Model.Motion[]{fixed, moving}) {
                if (extra == null) continue;
                rotation.add(extra.rotation());
                position.add(extra.position());
                scale.mul(extra.scale());
            }
        }
        return new Model.Motion(rotation, position, scale);
    }

    @Override
    public void submit(State state, PoseStack stack, SubmitNodeCollector collector, CameraRenderState camera) {
        RenderCache.Prepared prepared = RenderCache.prepare(state.asset, state.variant);
        if (prepared == null) {
            super.submit(state, stack, collector, camera);
            return;
        }
        Asset asset = Assets.all().get(state.asset);
        Map<Model.Node, Matrix4f> matrices = new HashMap<>();
        for (Model.Node node : prepared.model().nodes.values()) {
            Model.transform(node, n -> motion(asset, state, n), matrices);
        }
        Map<Model.Node, NodeTransform> transforms = new HashMap<>();
        for (var entry : matrices.entrySet()) {
            transforms.put(entry.getKey(), new NodeTransform(entry.getValue(), Model.normalMatrix(entry.getValue())));
        }
        stack.pushPose();
        // Blockbench models face north (-Z); turn them to the entity yaw.
        stack.rotateDegrees(Axis.YP, 180 - state.yaw);
        // Entity origin is the bottom-centre of the bounded model, matching getDimensions().
        Vector3f shift = prepared.bounds().centeringShift();
        stack.translate(shift.x, shift.y, shift.z);
        Vector3f modelScale = asset == null ? new Vector3f(1) : asset.scaleVector();
        float unit = asset == null ? 1f / 16f : asset.unitsPerBlock();
        if (asset != null) {
            stack.translate(asset.offset().x, asset.offset().y, asset.offset().z);
            if (asset.rotation().z != 0) stack.rotateDegrees(Axis.ZP, asset.rotation().z);
            if (asset.rotation().y != 0) stack.rotateDegrees(Axis.YP, asset.rotation().y);
            if (asset.rotation().x != 0) stack.rotateDegrees(Axis.XP, asset.rotation().x);
        }
        stack.scale(modelScale.x / unit, modelScale.y / unit, modelScale.z / unit);
        Matrix4f identity = new Matrix4f();
        Matrix3f identityNormal = new Matrix3f();
        for (RenderCache.Batch batch : prepared.batches()) {
            int textureIndex = batch.texture();
            Material material = batch.material();
            var texture = RenderCache.texture(prepared, textureIndex);
            RenderType type = RenderCache.renderType(material, texture);
            int light = material.lit() ? 0xF000F0 : state.lightCoords;
            collector.submitCustomGeometry(stack, type, (pose, buffer) -> {
                Vector3f p = new Vector3f(), n = new Vector3f();
                for (Model.Face face : batch.faces()) {
                    NodeTransform transform = face.node() == null ? null : transforms.get(face.node());
                    Matrix4f m = transform == null ? identity : transform.position();
                    Matrix3f normalMatrix = transform == null ? identityNormal : transform.normal();
                    normalMatrix.transform(face.normal(), n).normalize();
                    // The entity shader still applies directional shading to full-bright faces; an
                    // up normal gets the maximum of it, so lamps read equally bright from any side.
                    if (material.lit()) n.set(0, 1, 0);
                    int color = material.tint(face.color());
                    // The buffer takes quads, so a triangle repeats its last corner.
                    for (int i = 0; i < 4; i++) {
                        int k = Math.min(i, face.corners().length - 1);
                        m.transformPosition(face.corners()[k], p);
                        buffer.addVertex(pose, p.x, p.y, p.z)
                                .setColor(color)
                                .setUv(face.uv()[k][0], face.uv()[k][1])
                                .setOverlay(OverlayTexture.NO_OVERLAY)
                                .setLight(light)
                                .setNormal(pose, n.x, n.y, n.z);
                    }
                }
            });
        }
        stack.popPose();
        super.submit(state, stack, collector, camera);
    }
}
