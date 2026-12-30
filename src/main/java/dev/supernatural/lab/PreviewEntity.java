package dev.supernatural.lab;

import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** Static preview: no AI, no physics, never saved to disk. */
public class PreviewEntity extends Entity {
    public static final EntityDataAccessor<String> ASSET = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> VARIANT = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);
    public static final EntityDataAccessor<String> POSE_NAME = SynchedEntityData.defineId(PreviewEntity.class, EntityDataSerializers.STRING);

    public PreviewEntity(EntityType<? extends PreviewEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(ASSET, "CHR-001");
        builder.define(VARIANT, "placeholder");
        builder.define(POSE_NAME, "idle");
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
