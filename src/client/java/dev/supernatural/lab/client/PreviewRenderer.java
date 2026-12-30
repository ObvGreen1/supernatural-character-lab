package dev.supernatural.lab.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.supernatural.lab.*;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.IOException;
import java.util.*;

public class PreviewRenderer extends EntityRenderer<PreviewEntity, PreviewRenderer.State> {
    public static class State extends EntityRenderState {
        String asset, variant, pose, animation;
        Map<String, String> states;
        float yaw;
    }

    private record Batch(int texture, List<Model.Face> faces) {}
    private record Prepared(Model model, List<Identifier> textures, List<Batch> batches) {}

    private static final Map<String, Prepared> CACHE = new HashMap<>();
    private static final List<Identifier> REGISTERED = new ArrayList<>();
    private static int generation, nextTexture;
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
        state.asset = entity.get(PreviewEntity.ASSET);
        state.variant = entity.get(PreviewEntity.VARIANT);
        state.pose = entity.get(PreviewEntity.POSE_NAME);
        state.animation = entity.get(PreviewEntity.ANIMATION);
        state.states = Lab.states(entity.get(PreviewEntity.STATES));
        state.yaw = entity.getYRot();
    }

    /** Large or swinging parts reach outside the collision box, so cull against a generous box. */
    @Override
    protected AABB getBoundingBoxForCulling(PreviewEntity entity, float partialTick) {
        Asset asset = Assets.all().get(entity.get(PreviewEntity.ASSET));
        if (asset == null) return super.getBoundingBoxForCulling(entity, partialTick);
        Model m = Assets.model(asset.id(), entity.get(PreviewEntity.VARIANT)).model();
        double unit = asset.scale() / 16;
        double reach = Math.hypot(Math.max(-m.min.x, m.max.x), Math.max(-m.min.z, m.max.z)) * unit + 2;
        return new AABB(entity.getX() - reach, entity.getY() + Math.min(0, m.min.y * unit) - 2, entity.getZ() - reach,
                entity.getX() + reach, entity.getY() + m.max.y * unit + 2, entity.getZ() + reach);
    }

    private static Identifier register(NativeImage image) {
        Identifier id = Identifier.fromNamespaceAndPath(Lab.MOD_ID, "preview/" + nextTexture++);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(id::toString, image));
        return id;
    }

    private static Prepared prepare(String asset, String variant) {
        if (generation != Assets.generation) {
            REGISTERED.forEach(Minecraft.getInstance().getTextureManager()::release);
            REGISTERED.clear();
            CACHE.clear();
            generation = Assets.generation;
        }
        return CACHE.computeIfAbsent(asset + "/" + variant, key -> {
            if (white == null) {
                NativeImage image = new NativeImage(1, 1, false);
                image.setPixel(0, 0, -1);
                white = register(image);
            }
            Model model = Assets.model(asset, variant).model();
            List<Identifier> textures = new ArrayList<>();
            for (Model.Texture texture : model.textures) {
                Identifier id = white;
                if (texture.png() != null) {
                    try {
                        id = register(NativeImage.read(texture.png()));
                        REGISTERED.add(id);
                    } catch (IOException e) {
                        Lab.LOG.error("{}: could not decode texture {}: {}", key, texture.name(), e.getMessage());
                    }
                }
                textures.add(id);
            }
            Map<Integer, List<Model.Face>> grouped = new TreeMap<>();
            for (Model.Face f : model.faces) grouped.computeIfAbsent(f.texture(), t -> new ArrayList<>()).add(f);
            return new Prepared(model, textures, grouped.entrySet().stream()
                    .map(e -> new Batch(e.getKey(), e.getValue())).toList());
        });
    }

    private static Vector3f poseRotation(String role, String pose, float age) {
        float side = role.equals("arm_right") ? 1 : role.equals("arm_left") ? -1 : 0;
        float leg = role.equals("leg_right") ? 1 : role.equals("leg_left") ? -1 : 0;
        float swing = 35 * (float) Math.sin(age * 0.25);
        return switch (pose) {
            case "tpose" -> new Vector3f(0, 0, side * 90);
            case "walk" -> new Vector3f((leg - side) * swing, 0, 0);
            case "sit" -> new Vector3f(Math.abs(leg) * 90 + Math.abs(side) * 25, 0, 0);
            default -> role.equals("head") ? new Vector3f(0, 6 * (float) Math.sin(age * 0.04), 0)
                    : new Vector3f(0, 0, side * (3 + 2 * (float) Math.sin(age * 0.08)));
        };
    }

    private static Model.Motion motion(Asset asset, State state, Model.Node node) {
        Vector3f rotation = poseRotation(node.role(), state.pose, state.ageInTicks);
        Vector3f position = new Vector3f(), scale = new Vector3f(1);
        if (asset != null) {
            String chosen = state.states.get(node.id());
            Model.Motion fixed = chosen == null ? null : asset.state(node.id(), chosen);
            Model.Motion moving = state.animation.isEmpty() ? null
                    : asset.animate(state.animation, node.id(), state.ageInTicks / 20);
            for (Model.Motion m : new Model.Motion[]{fixed, moving}) {
                if (m == null) continue;
                rotation.add(m.rotation());
                position.add(m.position());
                scale.mul(m.scale());
            }
        }
        return new Model.Motion(rotation, position, scale);
    }

    @Override
    public void submit(State state, PoseStack stack, SubmitNodeCollector collector, CameraRenderState camera) {
        Prepared prepared = prepare(state.asset, state.variant);
        Asset asset = Assets.all().get(state.asset);
        Map<Model.Node, Matrix4f> matrices = new HashMap<>();
        for (Model.Node node : prepared.model().nodes.values()) {
            Model.transform(node, n -> motion(asset, state, n), matrices);
        }
        stack.pushPose();
        // Blockbench models face north (-Z); turn them to the entity yaw.
        stack.rotateDegrees(Axis.YP, 180 - state.yaw);
        float unit = (asset == null ? 1 : asset.scale()) / 16f;
        stack.scale(unit, unit, unit);
        Matrix4f identity = new Matrix4f();
        for (Batch batch : prepared.batches()) {
            int t = batch.texture();
            Identifier id = t < 0 ? white : prepared.textures().get(t);
            String material = t < 0 || asset == null ? "cutout" : asset.material(prepared.model().textures.get(t).name());
            RenderType type = switch (material) {
                case "opaque" -> RenderTypes.entitySolid(id);
                case "translucent" -> RenderTypes.entityTranslucent(id);
                // Emissive draws in the solid pass at full light, so it stays visible behind glass.
                default -> RenderTypes.entityCutout(id);
            };
            int light = material.equals("emissive") ? 0xF000F0 : state.lightCoords;
            collector.submitCustomGeometry(stack, type, (pose, buffer) -> {
                Vector3f p = new Vector3f(), n = new Vector3f();
                for (Model.Face face : batch.faces()) {
                    Matrix4f m = face.node() == null ? identity : matrices.get(face.node());
                    m.transformDirection(n.set(face.normal())).normalize();
                    // The buffer takes quads, so a triangle repeats its last corner.
                    for (int i = 0; i < 4; i++) {
                        int k = Math.min(i, face.corners().length - 1);
                        m.transformPosition(face.corners()[k], p);
                        buffer.addVertex(pose, p.x, p.y, p.z)
                                .setColor(face.color())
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
