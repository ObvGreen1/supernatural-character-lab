package dev.supernatural.lab.client.render;

import com.mojang.blaze3d.platform.NativeImage;
import dev.supernatural.lab.Lab;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import dev.supernatural.lab.model.material.Material;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.Identifier;

import java.io.IOException;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Render-thread GPU resource ownership. Model parsing and PNG decoding happen on worker threads;
 * native images are uploaded and registered here on the render thread. All registered textures are
 * released when {@link Assets#generation} changes.
 */
public final class RenderCache {
    public record Batch(int texture, Material material, List<Model.Face> faces) {}
    public record Prepared(Model model, List<Identifier> textures, List<Batch> batches) {}
    private record BatchKey(int texture, String materialKey) {}

    private static final int MAX_TEXTURES = 4;
    private static final AtomicInteger THREAD_ID = new AtomicInteger();
    private static final ExecutorService DECODER = Executors.newFixedThreadPool(
            Math.max(1, Math.min(MAX_TEXTURES, Runtime.getRuntime().availableProcessors() / 2)),
            runnable -> {
                Thread thread = new Thread(runnable, "supernatural-render-decode-" + THREAD_ID.incrementAndGet());
                thread.setDaemon(true);
                return thread;
            });

    private static final class Decoded {
        final Model model;
        final List<NativeImage> images;
        final List<Batch> batches;
        private boolean closed;

        Decoded(Model model, List<NativeImage> images, List<Batch> batches) {
            this.model = model;
            this.images = images;
            this.batches = batches;
        }

        synchronized void close() {
            if (closed) return;
            closed = true;
            for (int i = 0; i < images.size(); i++) {
                NativeImage image = images.get(i);
                if (image != null) {
                    image.close();
                    images.set(i, null);
                }
            }
        }

        synchronized NativeImage take(int index) {
            if (closed || index < 0 || index >= images.size()) return null;
            NativeImage image = images.get(index);
            images.set(index, null);
            return image;
        }
    }

    private static final class Entry {
        final int generation;
        final CompletableFuture<Decoded> future;
        volatile boolean active = true;
        volatile Prepared prepared;

        Entry(String id, String variant, int expectedGeneration) {
            this.generation = expectedGeneration;
            this.future = CompletableFuture.supplyAsync(() -> decode(id, variant, expectedGeneration), DECODER);
            this.future.whenComplete((decoded, error) -> {
                if (decoded != null && (!active || RenderCache.generation != expectedGeneration)) decoded.close();
            });
        }
    }

    private static final Map<String, Entry> ENTRIES = new HashMap<>();
    private static final List<Identifier> REGISTERED = new ArrayList<>();
    private static int generation = -1;
    private static int nextTexture;
    private static Identifier white;

    private RenderCache() {}

    /** Called on client tick and before rendering to release GPU resources after a reload. */
    public static void cleanupIfStale() {
        if (generation == Assets.generation) return;
        if (generation != -1) {
            for (Entry entry : ENTRIES.values()) {
                entry.active = false;
                if (entry.future.isDone()) {
                    try {
                        Decoded decoded = entry.future.join();
                        if (decoded != null) decoded.close();
                    } catch (RuntimeException ignored) {
                    }
                }
            }
            for (Identifier id : REGISTERED) {
                Minecraft.getInstance().getTextureManager().release(id);
            }
            REGISTERED.clear();
        }
        ENTRIES.clear();
        generation = Assets.generation;
    }

    /** Returns the uploaded model, or null while its worker task is still decoding. */
    public static Prepared prepare(String assetId, String variant) {
        cleanupIfStale();
        if (Assets.all().get(assetId) == null) return null;
        String key = assetId + "/" + variant;
        Entry entry = ENTRIES.get(key);
        if (entry == null) {
            entry = new Entry(assetId, variant, generation);
            ENTRIES.put(key, entry);
        }
        Prepared ready = entry.prepared;
        if (ready != null) return ready;
        if (!entry.future.isDone()) return null;
        Decoded decoded;
        try {
            decoded = entry.future.join();
        } catch (RuntimeException e) {
            Lab.LOG.error("{}: could not prepare render data: {}", key, e.getMessage());
            decoded = new Decoded(Model.placeholder(), new ArrayList<>(), new ArrayList<>());
        }
        if (decoded == null || !entry.active) {
            if (decoded != null) decoded.close();
            return null;
        }
        Prepared prepared = upload(decoded, key);
        entry.prepared = prepared;
        return prepared;
    }

    private static Decoded decode(String id, String variant, int expectedGeneration) {
        Assets.Loaded loaded = Assets.model(id, variant);
        Model model = loaded.model();
        List<NativeImage> images = new ArrayList<>(model.textures.size());
        for (Model.Texture texture : model.textures) {
            NativeImage image = null;
            if (texture.png() != null) {
                try {
                    image = NativeImage.read(texture.png());
                } catch (IOException | RuntimeException e) {
                    Lab.LOG.error("{}: could not decode texture {}: {}", id + "/" + variant, texture.name(), e.getMessage());
                }
            }
            images.add(image);
        }
        Asset asset = Assets.all().get(id);
        Map<BatchKey, List<Model.Face>> grouped = new LinkedHashMap<>();
        for (Model.Face face : model.faces) {
            if (!visible(asset, face.node())) continue;
            int texture = face.texture();
            String textureName = texture >= 0 && texture < model.textures.size()
                    ? model.textures.get(texture).name() : "";
            String override = asset == null ? "" : asset.materialOverride(face.node());
            String materialKey = override.isEmpty() ? textureName : override;
            grouped.computeIfAbsent(new BatchKey(texture, materialKey), ignored -> new ArrayList<>()).add(face);
        }
        List<Batch> batches = new ArrayList<>(grouped.size());
        for (var entry : grouped.entrySet()) {
            String materialKey = entry.getKey().materialKey();
            Material material = asset == null
                    ? Material.DEFAULT
                    : asset.materials().getOrDefault(materialKey, asset.materialDef(materialKey));
            batches.add(new Batch(entry.getKey().texture(), material, List.copyOf(entry.getValue())));
        }
        if (expectedGeneration != Assets.generation) {
            // The caller's generation check discards and closes this result; avoid extra work above.
            for (NativeImage image : images) if (image != null) image.close();
            images.clear();
        }
        return new Decoded(model, images, List.copyOf(batches));
    }

    private static boolean visible(Asset asset, Model.Node node) {
        if (asset != null) return asset.isComponentVisible(node);
        for (Model.Node current = node; current != null; current = current.parent()) {
            if (!current.visible()) return false;
        }
        return true;
    }

    private static Prepared upload(Decoded decoded, String key) {
        Model model = decoded.model;
        List<Identifier> textures = new ArrayList<>(model.textures.size());
        for (int i = 0; i < model.textures.size(); i++) {
            NativeImage image = decoded.take(i);
            Identifier id;
            if (image == null) {
                id = whiteTexture();
            } else {
                try {
                    id = Identifier.fromNamespaceAndPath(Lab.MOD_ID, "preview/" + nextTexture++);
                    Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(id::toString, image));
                    REGISTERED.add(id);
                } catch (RuntimeException e) {
                    image.close();
                    Lab.LOG.error("{}: could not register texture {}: {}", key, model.textures.get(i).name(), e.getMessage());
                    id = whiteTexture();
                }
            }
            textures.add(id);
        }
        decoded.close();
        return new Prepared(model, List.copyOf(textures), decoded.batches);
    }

    private static Identifier whiteTexture() {
        if (white == null) {
            NativeImage image = new NativeImage(1, 1, false);
            image.setPixel(0, 0, -1);
            white = Identifier.fromNamespaceAndPath(Lab.MOD_ID, "preview/white");
            Minecraft.getInstance().getTextureManager().register(white, new DynamicTexture(white::toString, image));
        }
        return white;
    }

    public static Identifier whiteTextureId() {
        return whiteTexture();
    }

    public static Identifier texture(Prepared prepared, int index) {
        if (index < 0 || index >= prepared.textures().size()) return whiteTexture();
        return prepared.textures().get(index);
    }

    public static RenderType renderType(Material material, Identifier texture) {
        return switch (material.type()) {
            case "opaque" -> material.doubleSided() ? RenderTypes.entityCutout(texture) : RenderTypes.entitySolid(texture);
            case "translucent" -> material.doubleSided()
                    ? RenderTypes.entityTranslucent(texture) : RenderTypes.entityTranslucentCull(texture);
            case "emissive" -> material.transparent()
                    ? RenderTypes.entityTranslucent(texture)
                    : material.doubleSided() ? RenderTypes.entityCutout(texture) : RenderTypes.entityCutoutCull(texture);
            default -> material.doubleSided() ? RenderTypes.entityCutout(texture) : RenderTypes.entityCutoutCull(texture);
        };
    }
}
