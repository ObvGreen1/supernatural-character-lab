package dev.supernatural.lab.test;

import dev.supernatural.lab.PreviewEntity;
import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.AssetBounds;
import dev.supernatural.lab.asset.AssetPlacement;
import dev.supernatural.lab.asset.Assets;
import dev.supernatural.lab.client.render.RenderCache;
import dev.supernatural.lab.model.Model;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.file.*;
import java.nio.file.StandardCopyOption;
import java.util.*;

/** Builds original demo assets, spawns them and saves screenshots. */
public class LabTest implements FabricClientGameTest {
    @Override
    public void runTest(ClientGameTestContext context) {
        Path configRoot = FabricLoader.getInstance().getConfigDir().resolve("supernatural_character_lab");
        try {
            writeDemos(configRoot.resolve("assets"));
            copyLegacyModels(configRoot.resolve("models"));
        } catch (IOException e) {
            throw new AssertionError(e);
        }
        Assets.reload();
        verifyDemos();
        try (var world = context.worldBuilder().create()) {
            context.waitTicks(60);
            TestServerContext server = world.getServer();
            String run = "execute as @p at @p rotated 0 0 run ";
            server.runCommand("gamemode spectator @p");
            server.runCommand("time set noon");
            server.runCommand("tp @p ~ ~2 ~ 0 15");

            server.runCommand(run + "spasset spawn VEH-900");
            require(previewCount(server) == 1, "spasset spawn VEH-900 should spawn one preview");
            assertEntityBounds(server, "VEH-900", "default");
            server.runCommand(run + "spasset info VEH-900");
            server.runCommand(run + "spasset component list VEH-900");
            shot(context, "vehicle_closed");
            for (String part : new String[]{"door_left", "door_right", "hood"}) {
                server.runCommand(run + "spasset component set VEH-900 " + part + " open");
            }
            server.runCommand(run + "spasset animation VEH-900 roll");
            server.runCommand(run + "spasset animation speed VEH-900 2");
            shot(context, "vehicle_open");
            server.runCommand(run + "spasset animation pause VEH-900");
            shot(context, "vehicle_paused");
            server.runCommand(run + "spasset animation reset VEH-900");
            server.runCommand(run + "spasset animation resume VEH-900");
            server.runCommand(run + "spasset animation speed VEH-900 1");
            server.runCommand("tp @p ~7 ~ ~7 90 15");
            shot(context, "vehicle_side_a");
            context.waitTicks(7);
            context.takeScreenshot("vehicle_side_b");
            server.runCommand("time set midnight");
            shot(context, "vehicle_night");
            server.runCommand("time set noon");
            server.runCommand("tp @p ~-7 ~ ~-7 0 15");
            server.runCommand(run + "spasset remove");
            require(previewCount(server) == 0, "spasset remove should remove nearby previews");

            server.runCommand(run + "spasset spawn PROP-900");
            require(previewCount(server) == 1, "spasset spawn PROP-900 should spawn one preview");
            server.runCommand(run + "spasset list props");
            server.runCommand(run + "spasset animation PROP-900 spin");
            server.runCommand(run + "spasset info PROP-900");
            server.runCommand(run + "spasset component list PROP-900");
            server.runCommand(run + "spasset component set PROP-900 band rest");
            shot(context, "prop_frame_a");
            context.waitTicks(13);
            context.takeScreenshot("prop_frame_b");
            server.runCommand(run + "spasset animation stop PROP-900");
            shot(context, "prop_stopped");
            server.runCommand(run + "spasset animation PROP-900 spin");
            server.runCommand("time set midnight");
            shot(context, "prop_night");
            server.runCommand("time set noon");
            server.runCommand(run + "spasset remove all");
            require(previewCount(server) == 0, "spasset remove all should clear previews");

            server.runCommand(run + "spasset spawn BLD-900");
            server.runCommand(run + "spasset info BLD-900");
            shot(context, "building");
            // Look past the entity origin: large geometry must stay visible.
            server.runCommand("tp @p ~ ~ ~ 60 10");
            shot(context, "building_edge");
            server.runCommand("tp @p ~ ~ ~ 0 15");
            server.runCommand(run + "spasset remove all");
            // VEH-900, PROP-900 and BLD-900 each embed six identical 16x16 solid-colour textures;
            // content hashing must upload only those six distinct images, not eighteen.
            context.runOnClient(minecraft -> require(RenderCache.registeredTextureCount() == 6,
                    "expected 6 deduplicated textures after demo renders, got "
                            + RenderCache.registeredTextureCount()));

            server.runCommand(run + "spasset showcase");
            int expectedAll = Assets.all().values().stream().mapToInt(a -> a.variants().size()).sum();
            require(previewCount(server) == expectedAll,
                    "spasset showcase count " + previewCount(server) + " != " + expectedAll);
            server.runCommand("tp @p ~ ~10 ~ 0 65");
            context.waitTicks(80);
            context.takeScreenshot("showcase_all");
            server.runCommand("tp @p ~ ~ ~ 0 15");
            server.runCommand(run + "spasset remove all");

            server.runCommand(run + "spchar showcase");
            int expectedChars = Assets.all().values().stream()
                    .filter(a -> a.id().startsWith("CHR-"))
                    .mapToInt(a -> a.variants().size()).sum();
            require(previewCount(server) == expectedChars,
                    "spchar showcase count " + previewCount(server) + " != " + expectedChars);
            server.runCommand("tp @p ~ ~8 ~ 0 45");
            context.waitTicks(80);
            context.takeScreenshot("legacy_showcase");
            server.runCommand("tp @p ~ ~ ~ 0 15");
            server.runCommand(run + "spchar remove");
            require(previewCount(server) == 0, "spchar remove should clear previews");

            server.runCommand(run + "spchar spawn CHR-001 3");
            server.runCommand(run + "spchar list");
            server.runCommand(run + "spchar info CHR-001");
            require(previewCount(server) == 3, "spchar spawn CHR-001 3 should spawn three previews");
            server.runCommand(run + "spchar pose CHR-001 walk");
            shot(context, "mannequin_walk");
            server.runCommand(run + "spchar pose CHR-001 tpose");
            int generationBefore = Assets.generation;
            server.runCommand(run + "spchar reload");
            require(Assets.generation > generationBefore, "spchar reload should reload assets");
            require(previewCount(server) == 3, "reload should keep existing previews");
            String legacyModels = System.getenv("LAB_MODELS");
            if (legacyModels != null && !legacyModels.isBlank()) {
                Assets.Loaded reloadedChr = Assets.model("CHR-001", "default");
                require(!reloadedChr.placeholder() && reloadedChr.problems().isEmpty(),
                        "CHR-001 should reload cleanly: " + reloadedChr.problems());
                assertEntityBounds(server, "CHR-001", "default");
            }
            shot(context, "mannequin_tpose_after_reload");
            server.runCommand(run + "spchar remove");

            // One close-up screenshot per legacy character variant (including multi-variant
            // CHR-019/023/024/025) so every character asset has a rendered preview.
            if (legacyModels != null && !legacyModels.isBlank()) {
                for (Asset a : Assets.all().values()) {
                    if (!a.id().startsWith("CHR-")) continue;
                    for (String variant : a.variants()) {
                        server.runCommand("execute as @p at @p run tp @s 0.5 -60 0.5 0 0");
                        server.runCommand(run + "spchar spawn " + a.id() + " " + variant);
                        context.waitTicks(25);
                        context.takeScreenshot("character_" + a.id() + "_" + variant);
                        server.runCommand(run + "spchar remove");
                    }
                }
            }
        }
    }

    private static void verifyDemos() {
        // Vehicle: dimensions, nested components, door pivot, materials, animation and attachments.
        Asset vehicleAsset = Assets.all().get("VEH-900");
        require(vehicleAsset != null, "VEH-900 missing");
        Assets.Loaded vehicle = Assets.model("VEH-900", "default");
        require(!vehicle.placeholder() && vehicle.problems().isEmpty(), "VEH-900 invalid: " + vehicle.problems());
        AssetBounds vb = vehicle.bounds();
        require(vb.width() >= 2.0f && vb.height() >= 1.5f && vb.depth() >= 3.5f,
                "VEH-900 dimensions too small: " + vb);
        Model vm = vehicle.model();
        for (String part : new String[]{"body", "hood", "door_left", "door_right",
                "wheel_1", "wheel_2", "wheel_3", "wheel_4", "spare"}) {
            require(vm.nodes.containsKey(part), "VEH-900 missing component " + part);
        }
        for (String child : new String[]{"hood", "door_left", "door_right",
                "wheel_1", "wheel_2", "wheel_3", "wheel_4", "spare"}) {
            require(vm.nodes.get(child).parent() == vm.nodes.get("body"), child + " should be parented to body");
        }
        require("translucent".equals(vehicleAsset.material("glass"))
                        && !vehicleAsset.materialDef("glass").doubleSided(), "glass should be translucent single-sided");
        require(vehicleAsset.materialDef("lamp").lit(), "lamp should be emissive");
        require(!vehicleAsset.componentVisible("spare"), "spare component should be hidden");
        var roll = vehicleAsset.animate("roll", "wheel_1", 1f);
        require(roll != null && Math.abs(Math.abs(roll.rotation().x) - 180f) < 0.01f, "wheel roll sample wrong");
        var doorOpen = vehicleAsset.state("door_left", "open");
        require(doorOpen != null && doorOpen.rotation().y != 0, "door open state missing");
        Model.Node door = vm.nodes.get("door_left");
        Matrix4f doorRest = Model.transform(door, n -> null, new HashMap<>());
        Matrix4f doorPosed = Model.transform(door,
                n -> n == door ? doorOpen : null, new HashMap<>());
        Vector3f pivot = new Vector3f(door.origin());
        require(doorRest.transformPosition(new Vector3f(pivot)).distance(doorPosed.transformPosition(new Vector3f(pivot))) < 1e-4f,
                "door rotation should preserve its pivot");
        Vector3f doorPoint = new Vector3f(pivot).add(0, 0, 8);
        require(doorRest.transformPosition(new Vector3f(doorPoint)).distance(doorPosed.transformPosition(new Vector3f(doorPoint))) > 1e-3f,
                "door state should rotate its geometry");
        var driver = vehicleAsset.attachment("vehicle_driver");
        require(driver != null, "vehicle_driver attachment missing");
        AssetPlacement placement = AssetPlacement.of(vehicleAsset, vb, new Vector3f(3, 4, 5), 90);
        Vector3f mount = driver.worldTransform(vm, n -> null, placement).transformPosition(new Vector3f());
        require(Float.isFinite(mount.x) && Float.isFinite(mount.y) && Float.isFinite(mount.z),
                "vehicle_driver world transform is not finite");
        require(mount.distance(new Vector3f(3, 4, 5)) > 0.5f, "vehicle_driver world transform ignored local position");

        // Prop: mesh parsing, material override, animation and world attachment.
        Asset propAsset = Assets.all().get("PROP-900");
        require(propAsset != null, "PROP-900 missing");
        Assets.Loaded prop = Assets.model("PROP-900", "default");
        require(!prop.placeholder() && prop.problems().isEmpty(), "PROP-900 invalid: " + prop.problems());
        require(prop.model().meshes > 0 && prop.bounds().height() >= 2f, "PROP-900 mesh/bounds missing");
        require("lamp".equals(propAsset.materialOverride(prop.model().nodes.get("band"))),
                "PROP-900 band should override material to lamp");
        require(propAsset.animate("spin", "core", 1f).rotation().y != 0, "PROP-900 spin animation missing");
        var propMount = propAsset.attachment("lampshade_mount");
        require(propMount != null, "PROP-900 lampshade_mount attachment missing");
        Vector3f propPoint = propMount.worldTransform(prop.model(), n -> null,
                AssetPlacement.of(propAsset, prop.bounds(), new Vector3f(1, 2, 3), 0))
                .transformPosition(new Vector3f());
        require(Float.isFinite(propPoint.x) && Float.isFinite(propPoint.y) && Float.isFinite(propPoint.z),
                "PROP-900 attachment world transform is not finite");

        // Building: large bounds must be reported by the shared bounds system.
        Assets.Loaded building = Assets.model("BLD-900", "default");
        require(!building.placeholder() && building.problems().isEmpty(), "BLD-900 invalid: " + building.problems());
        AssetBounds bb = building.bounds();
        require(bb.width() >= 7.9f && bb.depth() >= 5.9f && bb.height() >= 3.9f,
                "BLD-900 bounds too small: " + bb);
    }

    private static void assertEntityBounds(TestServerContext server, String id, String variant) {
        AssetBounds bounds = Assets.model(id, variant).bounds();
        server.runOnServer(minecraft -> {
            PreviewEntity preview = previews(minecraft).stream()
                    .filter(p -> p.get(PreviewEntity.ASSET).equals(id) && p.get(PreviewEntity.VARIANT).equals(variant))
                    .findFirst().orElse(null);
            require(preview != null, "no preview entity for " + id + "/" + variant);
            var box = preview.getBoundingBox();
            require(Math.abs(box.getYsize() - bounds.height()) < 0.01,
                    "entity height " + box.getYsize() + " != bounds height " + bounds.height());
            require(Math.abs(box.getXsize() - bounds.horizontalSize()) < 0.01,
                    "entity width " + box.getXsize() + " != bounds footprint " + bounds.horizontalSize());
            require(Math.abs(preview.getY() - box.minY) < 1e-6, "entity origin is not the bottom of its bounding box");
        });
    }

    private static List<PreviewEntity> previews(MinecraftServer server) {
        List<PreviewEntity> found = new ArrayList<>();
        for (ServerLevel level : server.getAllLevels()) {
            for (Entity entity : level.getAllEntities()) {
                if (entity instanceof PreviewEntity preview) found.add(preview);
            }
        }
        return found;
    }

    private static int previewCount(TestServerContext server) {
        return server.computeOnServer(minecraft -> previews(minecraft).size());
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static void shot(ClientGameTestContext context, String name) {
        context.waitTicks(30);
        context.takeScreenshot(name);
    }

    /**
     * Optional compatibility check: when LAB_MODELS points at a legacy models folder, copy its
     * .bbmodel files into this disposable run config so CHR-001 (and others) render for real.
     * The source folder is only read, never modified.
     */
    private static void copyLegacyModels(Path destination) throws IOException {
        String models = System.getenv("LAB_MODELS");
        if (models == null || models.isBlank()) return;
        Path source = Path.of(models);
        if (!Files.isDirectory(source)) return;
        try (var walk = Files.walk(source)) {
            for (Path file : walk.filter(p -> p.toString().endsWith(".bbmodel")).toList()) {
                Path relative = source.relativize(file);
                if (relative.getNameCount() != 2) continue;
                String folder = relative.getName(0).toString();
                if (!folder.matches("CHR-\\d{3}")) continue;
                Path target = destination.resolve(relative);
                Files.createDirectories(target.getParent());
                Files.copy(file, target, StandardCopyOption.REPLACE_EXISTING);
            }
        }
    }

    // ---- demo asset generation ----

    private static final int[] COLORS = {0xFFD9772B, 0xFF222222, 0x6699CCEE, 0xFFFFF3B0, 0xFF3C8D5A, 0xFF8A6A4A};
    private static final String[] NAMES = {"paint", "rubber", "glass", "lamp", "wall", "floor"};
    private static final int PAINT = 0, RUBBER = 1, GLASS = 2, LAMP = 3, WALL = 4, FLOOR = 5;

    private static final class Builder {
        final List<String> elements = new ArrayList<>();
        final Map<String, List<String>> groups = new LinkedHashMap<>();
        final Map<String, String> pivots = new HashMap<>();
        final Map<String, String> parents = new HashMap<>();

        void group(String name, String pivot) {
            group(name, pivot, null);
        }

        /** Registers a group below an existing parent group, exercising nested hierarchies. */
        void group(String name, String pivot, String parent) {
            groups.put(name, new ArrayList<>());
            pivots.put(name, pivot);
            if (parent != null) parents.put(name, parent);
        }

        void box(String group, int texture, int x1, int y1, int z1, int x2, int y2, int z2) {
            String id = "e" + elements.size();
            StringJoiner faces = new StringJoiner(",");
            for (String side : new String[]{"north", "south", "east", "west", "up", "down"}) {
                faces.add("\"" + side + "\":{\"uv\":[0,0,16,16],\"texture\":" + texture + "}");
            }
            elements.add("{\"uuid\":\"" + id + "\",\"from\":[" + x1 + "," + y1 + "," + z1 + "],\"to\":[" + x2 + "," + y2
                    + "," + z2 + "],\"faces\":{" + faces + "}}");
            groups.get(group).add(id);
        }

        /** A four-sided pyramid as a Blockbench mesh: triangles plus one quad. */
        void pyramid(String group, int texture, int half, int base, int height) {
            String id = "e" + elements.size();
            StringJoiner faces = new StringJoiner(",");
            String[][] sides = {{"a", "t", "b"}, {"b", "t", "c"}, {"c", "t", "d"}, {"d", "t", "a"}, {"a", "b", "c", "d"}};
            for (int i = 0; i < sides.length; i++) {
                StringJoiner keys = new StringJoiner(",");
                StringJoiner uv = new StringJoiner(",");
                for (String k : sides[i]) {
                    keys.add("\"" + k + "\"");
                    uv.add("\"" + k + "\":[8,8]");
                }
                faces.add("\"f" + i + "\":{\"texture\":" + texture + ",\"vertices\":[" + keys + "],\"uv\":{" + uv + "}}");
            }
            elements.add("{\"uuid\":\"" + id + "\",\"type\":\"mesh\",\"origin\":[0," + base + ",0],\"vertices\":{"
                    + "\"a\":[-" + half + ",0,-" + half + "],\"b\":[" + half + ",0,-" + half + "],\"c\":[" + half + ",0," + half
                    + "],\"d\":[-" + half + ",0," + half + "],\"t\":[0," + height + ",0]},\"faces\":{" + faces + "}}");
            groups.get(group).add(id);
        }

        private String groupJson(String name) {
            List<String> children = new ArrayList<>();
            for (String id : groups.get(name)) children.add("\"" + id + "\"");
            for (var entry : groups.entrySet()) {
                if (name.equals(parents.get(entry.getKey()))) children.add(groupJson(entry.getKey()));
            }
            return "{\"name\":\"" + name + "\",\"origin\":[" + pivots.get(name) + "],\"children\":["
                    + String.join(",", children) + "]}";
        }

        void save(Path folder, String metadata) throws IOException {
            Files.createDirectories(folder);
            StringJoiner outliner = new StringJoiner(",");
            for (String name : groups.keySet()) if (!parents.containsKey(name)) outliner.add(groupJson(name));
            StringJoiner textures = new StringJoiner(",");
            for (int i = 0; i < COLORS.length; i++) {
                var image = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
                for (int x = 0; x < 16; x++) for (int y = 0; y < 16; y++) image.setRGB(x, y, COLORS[i]);
                var png = new ByteArrayOutputStream();
                ImageIO.write(image, "png", png);
                textures.add("{\"name\":\"" + NAMES[i] + "\",\"source\":\"data:image/png;base64,"
                        + Base64.getEncoder().encodeToString(png.toByteArray()) + "\"}");
            }
            Files.writeString(folder.resolve("default.bbmodel"), "{\"resolution\":{\"width\":16,\"height\":16},\"elements\":["
                    + String.join(",", elements) + "],\"outliner\":[" + outliner + "],\"textures\":[" + textures + "]}");
            Files.writeString(folder.resolve("asset.json"), metadata);
        }
    }

    private static final String MATERIALS = "\"materials\":{"
            + "\"paint\":{\"type\":\"opaque\",\"roughness\":0.6,\"doubleSided\":true},"
            + "\"rubber\":{\"type\":\"cutout\"},"
            + "\"glass\":{\"type\":\"translucent\",\"color\":\"#99CCEE99\",\"doubleSided\":false},"
            + "\"lamp\":{\"type\":\"emissive\",\"color\":\"#FFF3B0\"},"
            + "\"wall\":\"opaque\",\"floor\":\"opaque\"}";

    private static void writeDemos(Path assets) throws IOException {
        Builder v = new Builder();
        v.group("body", "0,0,0");
        v.box("body", PAINT, -16, 8, -32, 16, 14, 32);
        v.box("body", PAINT, -16, 14, 10, 16, 24, 32);
        v.box("body", PAINT, -16, 30, -10, 16, 32, 10);
        v.box("body", GLASS, -15, 14, -11, 15, 30, -10);
        v.box("body", RUBBER, -6, 14, 0, 6, 24, 3);
        v.box("body", LAMP, -13, 9, -33, -8, 13, -32);
        v.box("body", LAMP, 8, 9, -33, 13, 13, -32);
        v.group("hood", "0,16,-10", "body");
        v.box("hood", PAINT, -15, 14, -32, 15, 16, -10);
        for (String side : new String[]{"left", "right"}) {
            int x = side.equals("right") ? 16 : -17;
            v.group("door_" + side, (x + (x > 0 ? 0 : 1)) + ",14,-10", "body");
            v.box("door_" + side, PAINT, x, 10, -10, x + 1, 20, 10);
            v.box("door_" + side, GLASS, x, 20, -10, x + 1, 30, 10);
        }
        int w = 0;
        for (int[] at : new int[][]{{-20, -22}, {16, -22}, {-20, 22}, {16, 22}}) {
            String name = "wheel_" + (++w);
            v.group(name, (at[0] + 2) + ",7," + at[1], "body");
            v.box(name, RUBBER, at[0], 0, at[1] - 7, at[0] + 4, 14, at[1] + 7);
            v.box(name, PAINT, at[0] - 1, 5, at[1] - 2, at[0] + 5, 9, at[1] + 2);
        }
        v.group("spare", "0,32,0", "body");
        v.box("spare", LAMP, -4, 32, -4, 4, 34, 4);
        StringJoiner roll = new StringJoiner(",");
        for (int i = 1; i <= 4; i++) roll.add("\"wheel_" + i + "\":{\"rotation\":[[0,0,0,0],[2,360,0,0]]}");
        v.save(assets.resolve("vehicles/VEH-900"), "{\"name\":\"Demo truck\"," + MATERIALS
                + ",\"animations\":{\"roll\":{\"length\":2,\"tracks\":{" + roll + "}}},\"components\":{"
                + "\"spare\":{\"visible\":false},"
                + "\"door_left\":{\"states\":{\"open\":{\"rotation\":[0,-65,0]}}},"
                + "\"door_right\":{\"states\":{\"open\":{\"rotation\":[0,65,0]}}},"
                + "\"hood\":{\"states\":{\"open\":{\"rotation\":[50,0,0]}}}},"
                + "\"attachments\":{\"vehicle_driver\":{\"component\":\"body\",\"position\":[0,14,0]},"
                + "\"vehicle_passenger\":{\"component\":\"body\",\"position\":[0,14,0],\"rotation\":[0,90,0]}}}");

        Builder p = new Builder();
        p.group("base", "0,0,0");
        p.box("base", FLOOR, -8, 0, -8, 8, 4, 8);
        p.group("case", "0,4,0", "base");
        p.box("case", GLASS, -6, 4, -6, 6, 20, 6);
        p.group("core", "0,12,0", "case");
        p.box("core", LAMP, -2, 10, -2, 2, 14, 2);
        p.box("core", PAINT, -5, 11, -1, 5, 13, 1);
        p.group("cap", "0,20,0", "base");
        p.pyramid("cap", PAINT, 8, 20, 8);
        p.group("band", "0,4,0", "base");
        p.box("band", PAINT, -7, 4, -7, 7, 6, 7);
        p.save(assets.resolve("props/PROP-900"), "{\"name\":\"Demo lamp\",\"scale\":1.5," + MATERIALS
                + ",\"components\":{\"band\":{\"material\":\"lamp\"}},"
                + "\"animations\":{\"spin\":{\"length\":2,\"tracks\":{\"core\":{\"rotation\":[[0,0,0,0],[2,0,360,0]]}}}},"
                + "\"attachments\":{\"lampshade_mount\":{\"component\":\"cap\",\"position\":[0,0,0]}}}");

        Builder b = new Builder();
        b.group("shell", "0,0,0");
        b.box("shell", FLOOR, -64, 0, -48, 64, 2, 48);
        b.box("shell", WALL, -64, 2, 46, 64, 64, 48);
        b.box("shell", WALL, -64, 2, -48, -62, 64, 48);
        b.box("shell", WALL, 62, 2, -48, 64, 64, 48);
        b.box("shell", GLASS, -40, 20, 45, -12, 48, 46);
        b.box("shell", LAMP, -4, 56, 44, 4, 60, 46);
        b.save(assets.resolve("buildings/BLD-900"), "{\"name\":\"Demo room\"," + MATERIALS + "}");
    }
}

