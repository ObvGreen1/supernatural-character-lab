package dev.supernatural.lab.asset;

import dev.supernatural.lab.model.Model;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Discovers assets and caches parsed models. CHR-001 to CHR-025 keep working from the old models
 * folder. Models are parsed and textures decoded on background threads after a reload; renderers
 * use {@link #peek} so the render thread never touches the filesystem.
 */
public final class Assets {
    public static final Map<String, String> CATEGORIES = Map.of("CHR", "characters", "CRE", "creatures",
            "VEH", "vehicles", "WPN", "weapons", "PROP", "props", "FUR", "furniture",
            "ENV", "environment", "BLD", "buildings");

    public record Loaded(Model model, AssetBounds bounds, List<String> problems, boolean placeholder) {
        public Loaded(Model model, List<String> problems, boolean placeholder) {
            this(model, AssetBounds.FALLBACK, problems, placeholder);
        }
    }

    private static Path root;
    private static volatile Map<String, Asset> assets = Map.of();
    private static final Map<String, Loaded> CACHE = new ConcurrentHashMap<>();
    private static final Set<String> LOADING = ConcurrentHashMap.newKeySet();
    private static final AtomicInteger THREAD_ID = new AtomicInteger();
    private static final ExecutorService LOADER = Executors.newFixedThreadPool(
            Math.max(1, Math.min(4, Runtime.getRuntime().availableProcessors() / 2)),
            runnable -> {
                Thread thread = new Thread(runnable, "supernatural-asset-loader-" + THREAD_ID.incrementAndGet());
                thread.setDaemon(true);
                return thread;
            });
    public static volatile int generation;

    public static void init(Path configRoot) {
        root = configRoot;
        try {
            for (int i = 1; i <= 25; i++) Files.createDirectories(root.resolve(String.format("models/CHR-%03d", i)));
            for (String folder : CATEGORIES.values()) Files.createDirectories(root.resolve("assets/" + folder));
        } catch (IOException e) {
            throw new IllegalStateException("Could not create asset folders in " + root, e);
        }
        reload();
    }

    public static void reload() {
        Map<String, Asset> scanned = scan(root);
        synchronized (CACHE) {
            generation++;
            CACHE.clear();
            LOADING.clear();
            assets = scanned;
        }
        prefetchAll();
    }

    public static Map<String, Asset> scan(Path root) {
        Map<String, Asset> found = new TreeMap<>();
        for (int i = 1; i <= 25; i++) {
            String id = String.format("CHR-%03d", i);
            found.put(id, Asset.read(id, root.resolve("models/" + id)));
        }
        for (var category : CATEGORIES.entrySet()) {
            Path dir = root.resolve("assets/" + category.getValue());
            if (!Files.isDirectory(dir)) continue;
            try (var folders = Files.list(dir)) {
                folders.filter(Files::isDirectory).forEach(folder -> {
                    String id = folder.getFileName().toString();
                    // A new-style CHR folder takes over from the old one only if it holds a model.
                    if (id.matches(category.getKey() + "-\\d{3}")) {
                        Asset candidate = Asset.read(id, folder);
                        if (!found.containsKey(id) || !candidate.defaultVariant().equals("placeholder")) {
                            found.put(id, candidate);
                        }
                    }
                });
            } catch (IOException e) {
                throw new IllegalStateException("Could not list " + dir, e);
            }
        }
        return found;
    }

    public static Map<String, Asset> all() {
        return assets;
    }

    public static Loaded load(Asset asset, String variant) {
        Path file = asset.folder().resolve(variant + ".bbmodel");
        if (Files.exists(file)) {
            try {
                Model model = Model.load(file);
                List<String> problems = asset.validate(model);
                return new Loaded(model, asset.bounds(model), problems, false);
            } catch (IOException | RuntimeException e) {
                List<String> problems = new ArrayList<>(asset.problems());
                problems.add("could not load " + file.getFileName() + ": " + e.getMessage());
                return new Loaded(Model.placeholder(), asset.bounds(Model.placeholder()), problems, true);
            }
        }
        List<String> problems = new ArrayList<>(asset.problems());
        problems.add("model file not found: " + file.getFileName());
        return new Loaded(Model.placeholder(), asset.bounds(Model.placeholder()), problems, true);
    }

    private static String key(String id, String variant) {
        return id + "/" + variant;
    }

    /** Blocking load for commands and validation; safe to call off the render thread. */
    public static Loaded model(String id, String variant) {
        String key = key(id, variant);
        Loaded hit = CACHE.get(key);
        if (hit != null) return hit;
        int expectedGeneration = generation;
        Asset asset = assets.get(id);
        Loaded missing = asset == null
                ? new Loaded(Model.placeholder(), AssetBounds.FALLBACK, List.of("unknown asset " + id), true)
                : load(asset, variant);
        synchronized (CACHE) {
            if (expectedGeneration != generation) return missing;
            Loaded existing = CACHE.putIfAbsent(key, missing);
            return existing == null ? missing : existing;
        }
    }

    /** Non-blocking cache lookup for the renderer and entity bounds. */
    public static Loaded peek(String id, String variant) {
        String key = key(id, variant);
        Loaded hit = CACHE.get(key);
        if (hit != null) return hit;
        Asset asset = assets.get(id);
        if (asset != null) prefetch(asset, variant);
        return null;
    }

    public static void prefetchAll() {
        for (Asset asset : assets.values()) {
            for (String variant : asset.variants()) prefetch(asset, variant);
        }
    }

    public static void prefetch(String id, String variant) {
        Asset asset = assets.get(id);
        if (asset != null) prefetch(asset, variant);
    }

    private static void prefetch(Asset asset, String variant) {
        String key = key(asset.id(), variant);
        if (CACHE.containsKey(key) || !LOADING.add(key)) return;
        int expectedGeneration = generation;
        try {
            LOADER.execute(() -> {
                try {
                    Loaded loaded = load(asset, variant);
                    synchronized (CACHE) {
                        if (expectedGeneration == generation && assets.get(asset.id()) == asset) {
                            CACHE.putIfAbsent(key, loaded);
                        }
                    }
                } catch (RuntimeException e) {
                    synchronized (CACHE) {
                        if (expectedGeneration == generation && assets.get(asset.id()) == asset) {
                            CACHE.putIfAbsent(key, new Loaded(Model.placeholder(), AssetBounds.FALLBACK,
                                    List.of("asset load failed: " + e.getMessage()), true));
                        }
                    }
                } finally {
                    synchronized (CACHE) {
                        if (expectedGeneration == generation) LOADING.remove(key);
                    }
                }
            });
        } catch (RuntimeException rejected) {
            LOADING.remove(key);
        }
    }
}
