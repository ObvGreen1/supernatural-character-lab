package dev.supernatural.lab.asset;

import dev.supernatural.lab.model.Model;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Per-component metadata: visibility, optional material override and named state motions. */
public record ComponentSettings(boolean visible, String material, Map<String, Model.Motion> states) {
    public ComponentSettings {
        material = material == null ? "" : material;
        states = Collections.unmodifiableMap(new LinkedHashMap<>(states));
    }

    public static final ComponentSettings DEFAULT = new ComponentSettings(true, "", Map.of());
}
