package dev.supernatural.lab.asset;

import dev.supernatural.lab.model.Model;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Axis-aligned preview bounds in blocks (1 block = 16 Blockbench units before metadata scaling). */
public record AssetBounds(float minX, float minY, float minZ, float maxX, float maxY, float maxZ) {
    public static final AssetBounds FALLBACK = new AssetBounds(-0.3f, 0f, -0.3f, 0.3f, 1.95f, 0.3f);

    public float width() {
        return maxX - minX;
    }

    public float height() {
        return maxY - minY;
    }

    public float depth() {
        return maxZ - minZ;
    }

    public float horizontalSize() {
        return Math.max(width(), depth());
    }

    public float radiusXZ() {
        return (float) Math.hypot(Math.max(Math.abs(minX), Math.abs(maxX)), Math.max(Math.abs(minZ), Math.abs(maxZ)));
    }

    public AssetBounds union(AssetBounds other) {
        if (other == null) return this;
        return new AssetBounds(Math.min(minX, other.minX), Math.min(minY, other.minY), Math.min(minZ, other.minZ),
                Math.max(maxX, other.maxX), Math.max(maxY, other.maxY), Math.max(maxZ, other.maxZ));
    }

    public AssetBounds translated(Vector3f delta) {
        if (delta == null) return this;
        return new AssetBounds(minX + delta.x, minY + delta.y, minZ + delta.z,
                maxX + delta.x, maxY + delta.y, maxZ + delta.z);
    }

    /**
     * Translation that moves the bounds so their footprint is centred on the entity origin and
     * their base sits at Y=0. Renderer placement and entity dimensions use the same shift.
     */
    public Vector3f centeringShift() {
        return new Vector3f(-(minX + maxX) / 2f, -minY, -(minZ + maxZ) / 2f);
    }

    public AssetBounds centered() {
        return translated(centeringShift());
    }

    public static AssetBounds dimensions(float width, float height, float depth) {
        return new AssetBounds(-width / 2, 0, -depth / 2, width / 2, height, depth / 2);
    }

    /**
     * Rest-pose model bounds converted to blocks with the asset's scale, unit conversion, rotation and
     * offset. The matrix is also mirrored by the renderer's PoseStack sequence.
     */
    public static AssetBounds of(Model model, Vector3f scale, float unitsPerBlock, Vector3f rotation, Vector3f offset) {
        if (model == null || !model.min.isFinite() || !model.max.isFinite()) return FALLBACK;
        Matrix4f matrix = matrix(scale, unitsPerBlock, rotation, offset);
        float minX = Float.MAX_VALUE, minY = Float.MAX_VALUE, minZ = Float.MAX_VALUE;
        float maxX = -Float.MAX_VALUE, maxY = -Float.MAX_VALUE, maxZ = -Float.MAX_VALUE;
        Vector3f point = new Vector3f();
        for (int corner = 0; corner < 8; corner++) {
            point.set((corner & 1) == 0 ? model.min.x : model.max.x,
                    (corner & 2) == 0 ? model.min.y : model.max.y,
                    (corner & 4) == 0 ? model.min.z : model.max.z);
            matrix.transformPosition(point);
            minX = Math.min(minX, point.x);
            minY = Math.min(minY, point.y);
            minZ = Math.min(minZ, point.z);
            maxX = Math.max(maxX, point.x);
            maxY = Math.max(maxY, point.y);
            maxZ = Math.max(maxZ, point.z);
        }
        if (!(maxX > minX) && !(maxY > minY) && !(maxZ > minZ)) return FALLBACK;
        return new AssetBounds(minX, minY, minZ, maxX, maxY, maxZ);
    }

    public static Matrix4f matrix(Vector3f scale, float unitsPerBlock, Vector3f rotation, Vector3f offset) {
        return new Matrix4f()
                .translation(offset)
                .rotateZ((float) Math.toRadians(rotation.z))
                .rotateY((float) Math.toRadians(rotation.y))
                .rotateX((float) Math.toRadians(rotation.x))
                .scale(scale.x / unitsPerBlock, scale.y / unitsPerBlock, scale.z / unitsPerBlock);
    }
}
