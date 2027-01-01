package dev.supernatural.lab.asset;

import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Pure world placement for one preview entity. The entity origin is the bottom-centre of the
 * centred asset bounds; the renderer shifts geometry by {@link AssetBounds#centeringShift()} and
 * then applies the asset's offset, rotation and scale, so attachments and bounds agree with what
 * is drawn. No Minecraft classes are referenced.
 */
public record AssetPlacement(float x, float y, float z, float yawDegrees,
                             Vector3f scale, float unitsPerBlock,
                             Vector3f rotation, Vector3f offset, Vector3f centeringShift) {
    public static AssetPlacement of(Asset asset, AssetBounds bounds, double x, double y, double z, float yawDegrees) {
        return new AssetPlacement((float) x, (float) y, (float) z, yawDegrees,
                asset.scaleVector(), asset.unitsPerBlock(), new Vector3f(asset.rotation()),
                new Vector3f(asset.offset()), bounds == null ? new Vector3f() : bounds.centeringShift());
    }

    public static AssetPlacement of(Asset asset, AssetBounds bounds, Vector3f position, float yawDegrees) {
        return of(asset, bounds, position.x, position.y, position.z, yawDegrees);
    }

    /** Entity origin and yaw followed by the centring shift and asset placement matrix. */
    public Matrix4f worldMatrix() {
        return new Matrix4f()
                .translation(x, y, z)
                // Blockbench models rest facing north (-Z); match the renderer's entity yaw turn.
                .rotateY((float) Math.toRadians(180f - yawDegrees))
                .translate(centeringShift == null ? 0f : centeringShift.x,
                        centeringShift == null ? 0f : centeringShift.y,
                        centeringShift == null ? 0f : centeringShift.z)
                .mul(AssetBounds.matrix(scale, unitsPerBlock, rotation, offset));
    }
}
