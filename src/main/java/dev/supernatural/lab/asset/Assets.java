package dev.supernatural.lab.asset;

import dev.supernatural.lab.model.Model;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Discovers assets and caches parsed models. CHR-001 to CHR-025 keep working from the old models folder. */
public final class Assets {
    public static final Map<String, String> CATEGORIES = Map.of("CHR", "characters", "CRE", "creatures",
            "VEH", "vehicles", "WPN", "weapons", "PROP", "props", "FUR", "furniture",
            "ENV", "environment", "BLD", "buildings");

    public record Loaded(Model model, List<String> problems, boolean placeholder) {}

    private static Path root;
    private static volatile Map<String, Asset> assets = Map.of();
    private static final Map<String, Loaded> CACHE = new ConcurrentHashMap<>();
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
        assets = scan(root);
        CACHE.clear();
        generation++;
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
                    if (id.matches(category.getKey() + "-\\d{3}")
                            && (!found.containsKey(id) || !Asset.read(id, folder).defaultVariant().equals("placeholder"))) {
                        found.put(id, Asset.read(id, folder));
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
                return new Loaded(model, asset.validate(model), false);
            } catch (IOException e) {
                return new Loaded(Model.placeholder(), List.of(e.getMessage()), true);
            }
        }
        return new Loaded(Model.placeholder(), asset.problems(), true);
    }

    public static Loaded model(String id, String variant) {
        return CACHE.computeIfAbsent(id + "/" + variant, key -> {
            Asset asset = assets.get(id);
            return asset == null ? new Loaded(Model.placeholder(), List.of("unknown asset"), true) : load(asset, variant);
        });
    }
}
