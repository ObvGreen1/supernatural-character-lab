package dev.supernatural.lab;

import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

/** The 25 neutral asset slots and the user-supplied files inside them. */
public final class Slots {
    public static final int COUNT = 25;
    public static final Path ROOT = FabricLoader.getInstance().getConfigDir().resolve("supernatural_character_lab/models");
    /** Bumped by /spchar reload; the client drops its model cache when this changes. */
    public static volatile int generation;

    public static List<String> ids() {
        List<String> ids = new ArrayList<>();
        for (int i = 1; i <= COUNT; i++) ids.add(String.format("CHR-%03d", i));
        return ids;
    }

    public static void createFolders() {
        try {
            for (String id : ids()) Files.createDirectories(ROOT.resolve(id));
        } catch (IOException e) {
            Lab.LOG.error("Could not create model folders in {}", ROOT, e);
        }
    }

    /** Variant names are the .bbmodel file names. An empty slot has one "placeholder" variant. */
    public static List<String> variants(String id) {
        try (Stream<Path> files = Files.list(ROOT.resolve(id))) {
            List<String> found = files.map(p -> p.getFileName().toString())
                    .filter(n -> n.matches("[a-z0-9_]+\\.bbmodel"))
                    .map(n -> n.substring(0, n.length() - ".bbmodel".length()))
                    .sorted().toList();
            return found.isEmpty() ? List.of("placeholder") : found;
        } catch (IOException e) {
            return List.of("placeholder");
        }
    }

    public static Path file(String id, String variant) {
        return ROOT.resolve(id).resolve(variant + ".bbmodel");
    }
}
