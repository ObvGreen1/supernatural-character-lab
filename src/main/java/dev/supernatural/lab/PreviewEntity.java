package dev.supernatural.lab;

import dev.supernatural.lab.asset.Asset;
import dev.supernatural.lab.asset.Assets;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Static preview: no AI, no physics, never saved to disk. */
public class PreviewEntity extends Entity {
    public static final EntityDataAccessor<String> ASSET = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> VARIANT = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> POSE_NAME = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> ANIMATION = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    /** "component=state" pairs separated by semicolons. */
    public static final EntityDataAccessor<String> STATES = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);

    public PreviewEntity(EntityType<? extends PreviewEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(ASSET, "CHR-001");
        builder.define(VARIANT, "placeholder");
        builder.define(POSE_NAME, "idle");
        builder.define(ANIMATION, "");
        builder.define(STATES, "");
    }

    public String get(EntityDataAccessor<String> key) {
        return getEntityData().get(key);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (ASSET.equals(key) || VARIANT.equals(key)) refreshDimensions();
    }

    @Override
    public EntityDimensions getDimensions(Pose pose) {
        Asset asset = Assets.all().get(get(ASSET));
        if (asset == null) return super.getDimensions(pose);
        var model = Assets.model(asset.id(), get(VARIANT)).model();
        float unit = asset.scale() / 16;
        float width = Math.max(model.max.x - model.min.x, model.max.z - model.min.z) * unit;
        return EntityDimensions.scalable(Math.max(0.1f, width), Math.max(0.1f, model.max.y * unit));
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        return false;
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {}

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {}
}
