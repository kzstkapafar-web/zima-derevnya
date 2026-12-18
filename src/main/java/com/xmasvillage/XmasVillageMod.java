package com.xmasvillage;

import com.mojang.logging.LogUtils;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.fml.common.Mod;
import org.slf4j.Logger;

/** One Christmas village per world, placed once in a snowy biome right after the world is first started. */
@Mod(XmasVillageMod.MOD_ID)
public class XmasVillageMod {
    public static final String MOD_ID = "xmasvillage";
    static final Logger LOG = LogUtils.getLogger();

    public XmasVillageMod() {
        // Forge 61.x (EventBus 7): every event class owns its bus.
        ServerStartedEvent.BUS.addListener(XmasVillageMod::onServerStarted);
        // If your MDK still uses the classic bus, replace the line above with:
        // net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(XmasVillageMod::onServerStarted);
    }

    private static void onServerStarted(ServerStartedEvent event) {
        MinecraftServer server = event.getServer();
        try {
            Installer.install(server);
        } catch (Throwable t) {
            LOG.error("[xmasvillage] could not place the village", t);
        }
    }
}
