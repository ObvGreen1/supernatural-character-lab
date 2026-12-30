package dev.supernatural.lab.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.supernatural.lab.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.IOException;
import java.nio.file.Files;
import java.util.*;

public class PreviewRenderer extends EntityRenderer<PreviewEntity, PreviewRenderer.State> {
    public static class State extends EntityRenderState {
        String asset, variant, pose;
        float yaw;
    }

    private record Loaded(Model model, List<Identifier> textures) {}

    private static final Map<String, Loaded> CACHE = new HashMap<>();
    private static final List<Identifier> REGISTERED = new ArrayList<>();
    private static int generation;
    private static int nextTexture;
    private static Identifier white;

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
        state.asset = entity.getEntityData().get(PreviewEntity.ASSET);
        state.variant = entity.getEntityData().get(PreviewEntity.VARIANT);
        state.pose = entity.getEntityData().get(PreviewEntity.POSE_NAME);
        state.yaw = entity.getYRot();
    }

    private static Identifier register(NativeImage image) {
        Identifier id = Identifier.fromNamespaceAndPath(Lab.MOD_ID, "preview/" + nextTexture++);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(id::toString, image));
        return id;
    }

    private static Loaded load(String asset, String variant) {
        if (generation != Slots.generation) {
            REGISTERED.forEach(Minecraft.getInstance().getTextureManager()::release);
            REGISTERED.clear();
            CACHE.clear();
            generation = Slots.generation;
        }
        return CACHE.computeIfAbsent(asset + "/" + variant, key -> {
            if (white == null) {
                NativeImage image = new NativeImage(1, 1, false);
                image.setPixel(0, 0, -1);
                white = register(image);
            }
            var file = Slots.file(asset, variant);
            try {
                if (Files.exists(file)) {
                    Model model = Model.load(file);
                    List<Identifier> textures = new ArrayList<>();
                    for (byte[] png : model.textures) {
                        Identifier id = register(NativeImage.read(png));
                        textures.add(id);
                        REGISTERED.add(id);
                    }
                    return new Loaded(model, textures);
                }
            } catch (IOException e) {
                Lab.LOG.error("Could not load {}: {}", file, e.getMessage());
            }
            return new Loaded(Model.placeholder(), List.of());
        });
    }

    /** Extra rotation per part. Positive Z swings a hanging limb toward +X, the model's right. */
    private static Vector3f poseRotation(String role, String pose, float age) {
        float side = role.equals("arm_right") ? 1 : role.equals("arm_left") ? -1 : 0;
        if (pose.equals("tpose")) return new Vector3f(0, 0, side * 90);
        if (side != 0) return new Vector3f(0, 0, side * (3 + 2 * (float) Math.sin(age * 0.08)));
        if (role.equals("head")) return new Vector3f(0, 6 * (float) Math.sin(age * 0.04), 0);
        return new Vector3f();
    }

    @Override
    public void submit(State state, PoseStack stack, SubmitNodeCollector collector, CameraRenderState camera) {
        Loaded loaded = load(state.asset, state.variant);
        stack.pushPose();
        // Blockbench models face north (-Z); turn them to the entity's yaw.
        stack.rotateDegrees(Axis.YP, 180 - state.yaw);
        float scale = loaded.model().scale / 16f;
        stack.scale(scale, scale, scale);
        for (int t = -1; t < loaded.textures().size(); t++) {
            final int texture = t;
            var quads = loaded.model().quads.stream().filter(q -> q.texture() == texture).toList();
            if (quads.isEmpty()) continue;
            Identifier id = texture < 0 ? white : loaded.textures().get(texture);
            collector.submitCustomGeometry(stack, RenderTypes.entityCutout(id), (pose, buffer) -> {
                Vector3f p = new Vector3f();
                for (Model.Quad quad : quads) {
                    Matrix4f m = Model.transform(quad.bones(), role -> poseRotation(role, state.pose, state.ageInTicks));
                    Vector3f n = m.transformDirection(new Vector3f(quad.normal())).normalize();
                    for (int i = 0; i < 4; i++) {
                        m.transformPosition(quad.corners()[i], p);
                        buffer.addVertex(pose, p.x, p.y, p.z)
                                .setColor(quad.color())
                                .setUv(quad.uv()[i][0], quad.uv()[i][1])
                                .setOverlay(OverlayTexture.NO_OVERLAY)
                                .setLight(state.lightCoords)
                                .setNormal(pose, n.x, n.y, n.z);
                    }
                }
            });
        }
        stack.popPose();
        super.submit(state, stack, collector, camera);
    }
}
