package com.xmasvillage;

import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;
import com.mojang.logging.LogUtils;

/** Installs the complete village progressively on the logical server thread. */
@Mod(XmasVillageMod.MOD_ID)
public final class XmasVillageMod {
    public static final String MOD_ID = "xmasvillage";
    static final Logger LOG = LogUtils.getLogger();
    private static net.minecraft.server.MinecraftServer failedServer;

    public XmasVillageMod(FMLJavaModLoadingContext context) {
        TickEvent.ServerTickEvent.Post.BUS.addListener(event -> {
            if (failedServer == event.server()) return;
            try {
                Installer.tick(event.server());
            } catch (Throwable t) {
                failedServer = event.server();
                LOG.error("[xmasvillage] village installation failed; completion marker was not written", t);
            }
        });
    }
}
