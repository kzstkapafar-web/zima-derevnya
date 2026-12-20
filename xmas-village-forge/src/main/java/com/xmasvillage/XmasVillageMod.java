package com.xmasvillage;

import com.mojang.logging.LogUtils;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

/**
 * One Christmas village per world: when a world is started for the first time, {@link Installer} finds a snowy biome,
 * blends the terrain into the village footprint, places the structure and moves the world spawn next to it.
 */
@Mod(XmasVillageMod.MOD_ID)
public final class XmasVillageMod {
    public static final String MOD_ID = "xmasvillage";
    static final Logger LOG = LogUtils.getLogger();

    public XmasVillageMod(FMLJavaModLoadingContext context) {
        // Forge 61 / EventBus 7: every event class owns its bus (same style as the official MDK example).
        ServerStartedEvent.BUS.addListener(XmasVillageMod::onServerStarted);
    }

    private static void onServerStarted(ServerStartedEvent event) {
        try {
            Installer.install(event.getServer());
        } catch (Throwable t) {
            LOG.error("[xmasvillage] could not place the village", t);
        }
    }
}
