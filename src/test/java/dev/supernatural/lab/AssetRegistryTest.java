package dev.supernatural.lab;

import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.model.Model;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

class AssetRegistryTest {
    private static final String PNG_BASE64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9ZQmcAAAAASUVORK5CYII=";
    @TempDir Path dir;

    private static String modelJson(int size) {
        return "{\"elements\":[{\"uuid\":\"a\",\"from\":[0,0,0],\"to\":[" + size + "," + size + "," + size + "],"
                + "\"faces\":{\"north\":{\"uv\":[0,0,16,16],\"texture\":0}}}],\"outliner\":[\"a\"],"
                + "\"textures\":[{\"name\":\"paint\",\"source\":\"data:image/png;base64," + PNG_BASE64 + "\"}]}";
    }

    @Test
    void initCreatesFoldersAndReloadInvalidatesCaches() throws IOException {
        Path root = dir.resolve("config");
        Assets.init(root);
        assertTrue(Files.isDirectory(root.resolve("models/CHR-025")));
        assertTrue(Files.isDirectory(root.resolve("assets/vehicles")));
        assertTrue(Assets.all().containsKey("CHR-001"));
        assertEquals(25, Assets.all().size(), "init starts with legacy character slots");
        assertTrue(Assets.model("CHR-001", "placeholder").placeholder(), "empty slot shows placeholder with report");
        assertFalse(Assets.model("CHR-001", "placeholder").problems().isEmpty());

        Path folder = Files.createDirectories(root.resolve("assets/vehicles/VEH-950"));
        Files.writeString(folder.resolve("default.bbmodel"), modelJson(16));
        Files.writeString(folder.resolve("asset.json"), "{\"name\":\"Cache test\",\"materials\":{\"paint\":\"opaque\"}}");
        int before = Assets.generation;
        Assets.reload();
        assertTrue(Assets.generation > before);
        assertTrue(Assets.all().containsKey("VEH-950"));
        Assets.Loaded first = Assets.model("VEH-950", "default");
        assertFalse(first.placeholder());
        assertEquals(1, first.model().faces.size());
        assertTrue(first.problems().isEmpty(), first.problems().toString());
        assertSame(first, Assets.model("VEH-950", "default"), "parsed model is cached");
        assertEquals(1, first.bounds().height(), 0.001);

        Files.writeString(folder.resolve("default.bbmodel"), modelJson(32));
        Assets.reload();
        Assets.Loaded second = Assets.model("VEH-950", "default");
        assertNotSame(first, second, "reload drops the parsed model cache");
        assertEquals(2, second.bounds().height(), 0.001);
    }

    @Test
    void brokenModelFallsBackToPlaceholderAndReportsProblems() throws IOException {
        Path root = dir.resolve("broken");
        Files.createDirectories(root.resolve("assets/props/PROP-951"));
        Files.writeString(root.resolve("assets/props/PROP-951/default.bbmodel"), "{ not valid");
        var asset = Assets.scan(root).get("PROP-951");
        Assets.Loaded loaded = Assets.load(asset, "default");
        assertTrue(loaded.placeholder());
        assertTrue(loaded.problems().stream().anyMatch(p -> p.contains("could not load")), loaded.problems().toString());
        Assets.Loaded missing = Assets.load(asset, "missing");
        assertTrue(missing.placeholder());
        assertTrue(missing.problems().stream().anyMatch(p -> p.contains("model file not found")), missing.problems().toString());
    }
}
