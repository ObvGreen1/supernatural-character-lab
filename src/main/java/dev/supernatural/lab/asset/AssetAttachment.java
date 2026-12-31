package dev.supernatural.lab.asset;

import dev.supernatural.lab.model.Model;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.function.Function;

/** A named transform on a component, e.g. hand_right or vehicle_driver. */
public record AssetAttachment(String component, Vector3f position, Vector3f rotation, Vector3f scale) {
    /** Matrix from model space to the attachment point, including any component motion. */
    public Matrix4f transform(Model model, Function<Model.Node, Model.Motion> motion) {
        Matrix4f result = new Matrix4f();
        Model.Node node = model.nodes.get(component);
        if (node != null) result.mul(Model.transform(node, motion, new HashMap<>()));
        result.mul(Model.local(position, rotation, scale));
        return result;
    }

    public Matrix4f restTransform(Model model) {
        return transform(model, node -> null);
    }

    /** Attachment transform in world space for a placed preview entity (position, yaw, scale, offset). */
    public Matrix4f worldTransform(Model model, Function<Model.Node, Model.Motion> motion, AssetPlacement placement) {
        return placement.worldMatrix().mul(transform(model, motion));
    }

    public Matrix4f worldRestTransform(Model model, AssetPlacement placement) {
        return worldTransform(model, node -> null, placement);
    }
}
